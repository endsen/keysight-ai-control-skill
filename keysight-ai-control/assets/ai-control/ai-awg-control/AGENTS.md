# AGENTS.md

## Project

This project controls lab instruments over LAN using Python.

## Rules

- Never send arbitrary SCPI generated directly by AI.
- Validate frequency and voltage before writing to instruments.
- Keep instrument addresses and experiment parameters in config files or CLI arguments.
- Support dry-run mode so development can proceed without connected hardware.
- Save sweep results as CSV.
- Keep hardware-specific code isolated from sweep logic.

## Verification

- Run `PYTHONPATH=src python -m unittest discover -s tests` after changing logic.
- Run a dry-run sweep before considering hardware-control changes complete.
