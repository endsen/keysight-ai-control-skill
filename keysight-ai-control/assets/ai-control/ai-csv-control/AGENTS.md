# AGENTS.md

## Project

This project processes sweep CSV outputs and generates waveform visualization reports.

## Rules

- Keep CSV parsing deterministic and dependency-free unless a dependency is explicitly needed.
- Treat CSV contents as external data; validate required columns before use.
- Do not modify source experiment data.
- Write generated reports under `output/` by default.
- Support summary CSV files produced by `ai-sweep-control`.

## Verification

- Run `PYTHONPATH=src python -m unittest discover -s tests` after changing logic.
- Generate a report from an existing sweep summary before considering visualization changes complete.

