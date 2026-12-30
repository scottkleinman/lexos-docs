# Version Selector Implementation

## The `dev` Docs

The Zensical deployment workflow automatically builds and deploys documentation to the `dev` folder in the lexos `gh-pages` branch. The version selector is implemented by the deployed version metadata rather than by a running Zensical server.

The custom `src/scripts/docs_version_manager.py` script manages deployed folders, aliases, the default redirect, and the top-level `versions.json` file.

## Earlier Releases

Earlier releases are static websites served from the lexos `gh-pages` branch. The deployment script adds each release to `versions.json` and creates requested alias paths. The version selector reads this metadata and can therefore include newly deployed versions without rebuilding or modifying earlier release folders.

Existing static release folders should not be rebuilt merely to add a version to the selector. Update the deployed `versions.json` and redirect paths through `docs_version_manager.py` instead.
