# AGENTS.md

## Project

This project reads data from a Keysight MSO9404A oscilloscope over LAN using Python.

## Rules

- Never send arbitrary SCPI generated directly by AI.
- Keep instrument addresses and acquisition parameters in config files or CLI arguments.
- Support dry-run mode so development can proceed without connected hardware.
- Keep hardware-specific code isolated from data capture and CSV logic.
- Save acquired measurements or waveform metadata as CSV.
- Treat oscilloscope readings as external data and validate parsing before use.

## Verification

- Run `PYTHONPATH=src python -m unittest discover -s tests` after changing logic.
- Run a dry-run measurement read before considering instrument changes complete.

