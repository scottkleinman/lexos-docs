# LLM Topic Labeling

`llm_labeler` provides utilities for assigning concise labels to MALLET topic clusters using OpenAI-compatible, Gemini, and Claude endpoints.

!!! note
    This page is temporarily static so versioned docs backfill can build reliably across `source_ref` values while the `llm_labeler` module footprint is changing.
    Full API autodoc directives will be restored after source and docs are aligned.

## Temporary compatibility summary

- The module currently supports provider-based topic label generation for MALLET topic keys.
- The public API includes configuration, a topic labeler client, and batch labeling utilities.
- This temporary page intentionally omits `mkdocstrings` directives to avoid cross-branch symbol drift during migration.

## Migration note

After versioned deployment parity is complete, this page should be switched back to full API autodoc for the finalized `llm_labeler` structure.
