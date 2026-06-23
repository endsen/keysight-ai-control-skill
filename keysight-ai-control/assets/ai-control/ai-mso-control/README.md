# AI MSO Contral

Python project for reading data from a Keysight MSO9404A oscilloscope over LAN.

The first version supports:

- dry-run reads without hardware
- Keysight MSO9404A connection through SCPI/VISA
- repeated measurement reads
- default reads for `vpp` and `frequency`
- CSV output
- a separated oscilloscope interface for future waveform capture work

## Quick Start

Run without hardware:

```bash
PYTHONPATH=src python -m ai_mso_contral --dry-run --samples 3 --interval-s 0
```

Read one CH3 waveform capture:

```bash
PYTHONPATH=src python -m ai_mso_contral --config config.toml --waveform --channel 3 --waveform-points 2000
```

Continuously capture CH3 waveforms:

```bash
PYTHONPATH=src python -m ai_mso_contral --config config.toml --waveform --channel 3 --captures 10 --capture-interval-s 0.5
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

Copy the example config and edit the oscilloscope address:

```bash
cp config.example.toml config.toml
```

Then run:

```bash
mso-read --config config.toml
```

If VISA is not installed, use the raw SCPI socket backend:

```bash
PYTHONPATH=src python -m ai_mso_contral --scope-host 192.168.31.195 --samples 1
```

## Notes

This project does not let AI-generated text directly send SCPI to the oscilloscope. Add new supported measurement commands as explicit code paths.

Keysight oscilloscopes may return a very large value such as `9.99999E+37` when a measurement is unavailable, for example when the channel has no valid signal or the scope is not triggered.
