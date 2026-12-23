#!/usr/bin/env python3
"""Deploy and manage versioned docs on a gh-pages branch without Mike."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def run(
    cmd: list[str],
    cwd: Path,
    check: bool = True,
    capture_output: bool = False,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        check=check,
        text=True,
        capture_output=capture_output,
    )


def path_from_config(repo_root: Path, config_file: str, key: str, default: str) -> Path:
    config_path = (repo_root / config_file).resolve()
    from zensical.config import parse_config

    config = parse_config(str(config_path))
    rel_path = config.get(key, default)
    if not isinstance(rel_path, str) or not rel_path:
        raise ValueError(f"{key} must be a non-empty string in {config_file}")
    path = (config_path.parent / rel_path).resolve()
    if not path.is_relative_to(repo_root.resolve()):
        raise ValueError(f"{key} resolved outside repository root: {path}")
    return path


def ensure_nojekyll(pages_root: Path) -> None:
    (pages_root / ".nojekyll").touch(exist_ok=True)


def load_versions(pages_root: Path) -> list[dict[str, Any]]:
    versions_path = pages_root / "versions.json"
    if not versions_path.exists():
        return []
    with versions_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("versions.json must contain a list")
    return data


def save_versions(pages_root: Path, versions: list[dict[str, Any]]) -> None:
    versions_path = pages_root / "versions.json"
    with versions_path.open("w", encoding="utf-8") as f:
        json.dump(versions, f, indent=2)
        f.write("\n")


def ensure_version_entry(
    versions: list[dict[str, Any]],
    version: str,
    *,
    title: str | None = None,
) -> dict[str, Any]:
    for entry in versions:
        if entry.get("version") == version:
            if title:
                entry["title"] = title
            entry.setdefault("aliases", [])
            return entry
    entry = {"version": version, "title": title or version, "aliases": []}
    versions.insert(0, entry)
    return entry


def normalize_versions(versions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized = []
    for entry in versions:
        version = entry.get("version")
        title = entry.get("title", version)
        aliases = entry.get("aliases", [])
        if not isinstance(version, str) or not version:
            continue
        if not isinstance(title, str) or not title:
            title = version
        if not isinstance(aliases, list):
            aliases = []
        aliases = [a for a in aliases if isinstance(a, str) and a]
        normalized.append({"version": version, "title": title, "aliases": aliases})
    return normalized


def remove_path(path: Path) -> None:
    if not path.exists() and not path.is_symlink():
        return
    if path.is_symlink() or path.is_file():
        path.unlink()
    else:
        shutil.rmtree(path)


def set_alias_path(pages_root: Path, alias: str, version: str) -> None:
    alias_path = pages_root / alias
    remove_path(alias_path)
    os.symlink(version, alias_path)


def set_default_redirect(pages_root: Path, target: str) -> None:
    redirect = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Redirecting</title>
  <noscript>
    <meta http-equiv="refresh" content="1; url={target}/" />
  </noscript>
  <script>
    window.location.replace(
      "{target}/" + window.location.search + window.location.hash
    );
  </script>
</head>
<body>
  Redirecting to <a href="{target}/">{target}/</a>...
</body>
</html>
"""
    (pages_root / "index.html").write_text(redirect, encoding="utf-8")


def target_exists(pages_root: Path, target: str) -> bool:
    return (pages_root / target).exists() or (pages_root / target).is_symlink()


def prepare_pages_worktree(repo_root: Path, remote: str, branch: str) -> tuple[Path, Path]:
    temp_root = Path(tempfile.mkdtemp(prefix="pages-worktree-"))
    worktree_path = temp_root / "gh-pages"

    local_ref = f"refs/heads/{branch}"
    remote_ref = f"refs/remotes/{remote}/{branch}"

    has_local = (
        run(
            ["git", "show-ref", "--verify", "--quiet", local_ref],
            cwd=repo_root,
            check=False,
        ).returncode
        == 0
    )
    has_remote = run(
        ["git", "show-ref", "--verify", "--quiet", remote_ref],
        cwd=repo_root,
        check=False,
    ).returncode == 0

    if has_local:
        run(["git", "worktree", "add", "--detach", str(worktree_path), local_ref], cwd=repo_root)
    elif has_remote:
        run(
            ["git", "worktree", "add", "--detach", str(worktree_path), remote_ref],
            cwd=repo_root,
        )
    else:
        run(["git", "worktree", "add", "--detach", str(worktree_path), "HEAD"], cwd=repo_root)
        # Empty first commit for orphan-like initialization.
        for item in worktree_path.iterdir():
            if item.name == ".git":
                continue
            remove_path(item)

    return temp_root, worktree_path


def cleanup_pages_worktree(repo_root: Path, temp_root: Path, worktree_path: Path) -> None:
    run(["git", "worktree", "remove", "--force", str(worktree_path)], cwd=repo_root, check=False)
    shutil.rmtree(temp_root, ignore_errors=True)


def git_commit_if_changed(
    pages_root: Path,
    message: str,
    *,
    push: bool,
    remote: str,
    branch: str,
) -> bool:
    run(["git", "add", "-A"], cwd=pages_root)
    status = run(
        ["git", "status", "--porcelain"], cwd=pages_root, capture_output=True
    ).stdout.strip()
    if not status:
        return False
    run(["git", "commit", "-m", message], cwd=pages_root)
    if push:
        run(["git", "push", remote, f"HEAD:{branch}"], cwd=pages_root)
    return True


def cmd_deploy(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    config_path = args.config_file
    site_dir = path_from_config(repo_root, config_path, "site_dir", "site")

    build_cmd = [
        sys.executable,
        "-m",
        "zensical",
        "build",
        "--clean",
        "--config-file",
        str(repo_root / config_path),
    ]
    run(build_cmd, cwd=repo_root)

    temp_root, pages_root = prepare_pages_worktree(repo_root, args.remote, args.branch)
    try:
        ensure_nojekyll(pages_root)
        target_dir = pages_root / args.version
        remove_path(target_dir)
        shutil.copytree(site_dir, target_dir)

        versions = normalize_versions(load_versions(pages_root))
        ensure_version_entry(versions, args.version, title=args.title)

        if args.aliases:
            for entry in versions:
                entry["aliases"] = [a for a in entry["aliases"] if a not in args.aliases]
            entry = ensure_version_entry(versions, args.version, title=args.title)
            for alias in args.aliases:
                if alias not in entry["aliases"]:
                    entry["aliases"].append(alias)
                set_alias_path(pages_root, alias, args.version)

        save_versions(pages_root, versions)
        changed = git_commit_if_changed(
            pages_root,
            message=f"docs: deploy {args.version}",
            push=args.push,
            remote=args.remote,
            branch=args.branch,
        )
        print(f"deploy changed={changed}")
        return 0
    finally:
        cleanup_pages_worktree(repo_root, temp_root, pages_root)


def cmd_alias(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    temp_root, pages_root = prepare_pages_worktree(repo_root, args.remote, args.branch)
    try:
        version_path = pages_root / args.version
        if not version_path.exists():
            raise FileNotFoundError(f"Version path does not exist: {version_path}")
        ensure_nojekyll(pages_root)
        versions = normalize_versions(load_versions(pages_root))
        for entry in versions:
            entry["aliases"] = [a for a in entry["aliases"] if a != args.alias]
        entry = ensure_version_entry(versions, args.version)
        if args.alias not in entry["aliases"]:
            entry["aliases"].append(args.alias)
        set_alias_path(pages_root, args.alias, args.version)
        save_versions(pages_root, versions)
        changed = git_commit_if_changed(
            pages_root,
            message=f"docs: alias {args.alias} -> {args.version}",
            push=args.push,
            remote=args.remote,
            branch=args.branch,
        )
        print(f"alias changed={changed}")
        return 0
    finally:
        cleanup_pages_worktree(repo_root, temp_root, pages_root)


def cmd_set_default(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    temp_root, pages_root = prepare_pages_worktree(repo_root, args.remote, args.branch)
    try:
        if not target_exists(pages_root, args.target):
            raise FileNotFoundError(f"Default target does not exist: {args.target}")
        set_default_redirect(pages_root, args.target)
        changed = git_commit_if_changed(
            pages_root,
            message=f"docs: set default {args.target}",
            push=args.push,
            remote=args.remote,
            branch=args.branch,
        )
        print(f"set-default changed={changed}")
        return 0
    finally:
        cleanup_pages_worktree(repo_root, temp_root, pages_root)


def cmd_has_default(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    temp_root, pages_root = prepare_pages_worktree(repo_root, args.remote, args.branch)
    try:
        default_file = pages_root / "index.html"
        if not default_file.exists():
            return 1
        content = default_file.read_text(encoding="utf-8")
        return 0 if "window.location.replace(" in content else 1
    finally:
        cleanup_pages_worktree(repo_root, temp_root, pages_root)


def cmd_list(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    temp_root, pages_root = prepare_pages_worktree(repo_root, args.remote, args.branch)
    try:
        versions = normalize_versions(load_versions(pages_root))
        print(json.dumps(versions, indent=2))
        return 0
    finally:
        cleanup_pages_worktree(repo_root, temp_root, pages_root)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", default=".", help="Repository root path")
    parser.add_argument("--remote", default="pages", help="Remote name for gh-pages")
    parser.add_argument("--branch", default="gh-pages", help="Pages branch name")

    sub = parser.add_subparsers(dest="command", required=True)

    deploy = sub.add_parser("deploy", help="Build and deploy a version")
    deploy.add_argument("--config-file", required=True, help="Path to zensical config file")
    deploy.add_argument("--version", required=True, help="Version label to deploy")
    deploy.add_argument("--title", default=None, help="Display title for versions.json")
    deploy.add_argument("--alias", dest="aliases", action="append", default=[], help="Alias to update to this version")
    deploy.add_argument("--push", action="store_true", help="Push commit to remote branch")
    deploy.set_defaults(func=cmd_deploy)

    alias = sub.add_parser("alias", help="Set alias to target version")
    alias.add_argument("--version", required=True, help="Target version")
    alias.add_argument("--alias", required=True, help="Alias name")
    alias.add_argument("--push", action="store_true", help="Push commit to remote branch")
    alias.set_defaults(func=cmd_alias)

    set_default = sub.add_parser("set-default", help="Set root default redirect")
    set_default.add_argument("--target", required=True, help="Default target path (alias or version)")
    set_default.add_argument("--push", action="store_true", help="Push commit to remote branch")
    set_default.set_defaults(func=cmd_set_default)

    has_default = sub.add_parser("has-default", help="Check if default redirect exists")
    has_default.set_defaults(func=cmd_has_default)

    list_cmd = sub.add_parser("list", help="Print versions.json")
    list_cmd.set_defaults(func=cmd_list)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
