# AI Sweep Control

Coordinate a Keysight 33500B frequency sweep with Keysight MSO9404A waveform capture.

For each AWG frequency point, the program:

1. Sets the AWG frequency.
2. Waits for settling.
3. Captures a waveform from the MSO.
4. Saves one waveform CSV for that frequency.
5. Draws the current waveform in the CLI.
6. Appends a row to the sweep summary CSV.

## Quick Start

Dry-run both instruments:

```bash
PYTHONPATH=src python -m ai_sweep_control --config config.example.toml --awg-dry-run --mso-dry-run
```

Use a real MSO with dry-run AWG:

```bash
PYTHONPATH=src python -m ai_sweep_control --config config.example.toml --awg-dry-run --mso-host 192.168.31.195
```

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Real AWG Use

Edit `config.example.toml`, copy it to `config.toml`, and set:

```toml
[instrument]
awg_resource = "TCPIP0::<AWG-IP>::inst0::INSTR"
mso_host = "192.168.31.195"
awg_dry_run = false
mso_dry_run = false
```

Then run:

```bash
PYTHONPATH=src python -m ai_sweep_control --config config.toml
```
