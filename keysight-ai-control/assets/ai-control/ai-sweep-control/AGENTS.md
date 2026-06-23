# AGENTS.md

## Project

This project coordinates Keysight 33500B AWG frequency sweeps with Keysight MSO9404A waveform capture.

## Rules

- Never send arbitrary SCPI generated directly by AI.
- Validate AWG frequency, amplitude, and offset before writing to the AWG.
- Keep instrument addresses and experiment parameters in config files or CLI arguments.
- Support dry-run mode for the AWG and MSO independently.
- Save one waveform CSV per frequency point and one summary CSV for the full run.
- Keep orchestration logic separate from instrument-specific packages.

## Verification

- Run `PYTHONPATH=src python -m unittest discover -s tests` after changing logic.
- Run a dry-run sweep before considering coordination changes complete.

