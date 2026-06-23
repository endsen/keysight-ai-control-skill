---
name: keysight-ai-control
description: Use when working with the bundled Keysight AI control system for lab automation: controlling Keysight/Agilent 33522B or compatible AWG channels over LAN, reading Keysight MSO9404A oscilloscope waveforms, running single-channel or dual-channel frequency sweeps, generating waveform CSV files, and creating HTML visualization reports from the ai-control Python projects.
---

# Keysight AI Control

Use this skill for Keysight AWG/MSO automation workflows built around the bundled `assets/ai-control` project.

## Project Map

- `assets/ai-control/ai-awg-control`: AWG control package. Supports dry-run, VISA, and raw SCPI socket control.
- `assets/ai-control/ai-mso-control`: MSO waveform and measurement capture package. Python package name is `ai_mso_contral`.
- `assets/ai-control/ai-sweep-control`: Orchestrates AWG sweeps and MSO waveform capture.
- `assets/ai-control/ai-csv-control`: Generates HTML reports from sweep summary CSV and waveform CSV files.

## First Use

Copy the bundled project to a writable working directory before editing or running it. Prefer preserving an existing local project if one already exists.

```bash
cp -a <skill-dir>/assets/ai-control /home/endsen/ai-control
```

If `/home/endsen/ai-control` already exists, use that project as the working copy unless the user asks to refresh it from the skill assets.

## Instrument Addresses

- Treat instrument IP addresses as dynamic.
- Last known AWG address: `192.168.31.197:5025`, identified as Agilent/Keysight `33522B`.
- Last known MSO address: `192.168.31.196:5025`, identified as Keysight `MSO9404A`.
- Ask for current AWG IP and MSO IP before real instrument control unless the user explicitly says to reuse the last known addresses.
- Prefer command-line overrides such as `--awg-host <ip>` and `--mso-host <ip>` for one-off runs.

## Defaults

- Safe default amplitude: `1.0 Vpp`, offset `0.0 V`.
- Typical sweep: `100000` to `200000` Hz, `11` linear points.
- Typical AWG channels: CH1 and CH2.
- Typical MSO channels: CH3 and CH4.

## Workflow

1. Read `references/workflows.md` before running or modifying the system.
2. Use the working copy under `/home/endsen/ai-control` when present; otherwise copy `assets/ai-control` there first.
3. Prefer dry-run first after code changes.
4. For real instrument operations, confirm or receive current AWG/MSO IP addresses, then use escalated command execution because LAN socket access is required.
5. After each real sweep, generate an HTML report with `ai-csv-control`.
6. Report the paths to summary CSV, waveform directory, and HTML report.

## Safety Rules

- Never send arbitrary AI-generated SCPI directly.
- Use existing CLI options or typed Python APIs.
- Keep AWG output voltage within configured safety limits.
- Turn off AWG output explicitly when requested.
- Preserve existing experiment data; write new runs to unique filenames.
- Do not publish local `config.toml`, `data/`, or `output/` directories.

## Validation

Run tests after editing code:

```bash
cd /home/endsen/ai-control/ai-awg-control && env PYTHONPATH=src python3 -m unittest discover -s tests
cd /home/endsen/ai-control/ai-mso-control && env PYTHONPATH=src python3 -m unittest discover -s tests
cd /home/endsen/ai-control/ai-sweep-control && env PYTHONPATH=src python3 -m unittest discover -s tests
cd /home/endsen/ai-control/ai-csv-control && env PYTHONPATH=src python3 -m unittest discover -s tests
```
