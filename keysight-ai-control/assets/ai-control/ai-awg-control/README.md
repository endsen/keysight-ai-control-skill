# AWG AI Control

Python project for controlling a Keysight 33500B over LAN and running safe frequency sweeps.

The first version supports:

- dry-run sweeps without hardware
- Keysight 33500B frequency control through SCPI/VISA
- linear and logarithmic frequency lists
- safety checks for frequency, amplitude, and offset
- CSV output

## Quick Start

Run without hardware:

```bash
PYTHONPATH=src python -m awg_ai_control --dry-run --start-hz 1000 --stop-hz 5000 --points 5
```

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Real Instrument Use

Install the package and VISA dependency:

```bash
python -m pip install -e .
```

Install Keysight IO Libraries Suite so VISA can communicate with the instrument.

Copy the example config and edit the AWG address:

```bash
cp config.example.toml config.toml
```

Then run:

```bash
awg-sweep --config config.toml
```

## Safety Model

The program validates sweep parameters before sending SCPI commands. Do not add features that let AI-generated text write directly to the instrument.
