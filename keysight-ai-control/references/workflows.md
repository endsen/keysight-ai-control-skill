# Keysight AI Control Workflows

## Dynamic IP Handling

Do not hard-code IP assumptions into a run. Use the user's supplied IPs whenever provided.

Use these shell placeholders in examples:

```bash
AWG_IP="192.168.31.197"
MSO_IP="192.168.31.196"
```

If the user does not provide IPs for a real run, ask for:

- AWG IP
- MSO IP

For one-off sweeps, prefer command-line overrides:

```bash
--awg-host "$AWG_IP" --mso-host "$MSO_IP"
```

The last known addresses are only defaults, not guarantees:

- AWG last known: `192.168.31.197`
- MSO last known: `192.168.31.196`

## Full Dual-Channel Sweep

Run AWG CH1/CH2 and capture MSO CH3/CH4:

```bash
AWG_IP="192.168.31.197"
MSO_IP="192.168.31.196"
cd /home/endsen/ai-control/ai-sweep-control
env PYTHONPATH=src python3 -m ai_sweep_control \
  --config config.toml \
  --awg-host "$AWG_IP" \
  --mso-host "$MSO_IP" \
  --awg-channels 1 2 \
  --mso-channels 3 4 \
  --waveform SIN \
  --start-hz 100000 \
  --stop-hz 200000 \
  --points 11 \
  --mode linear \
  --amplitude-vpp 1.0 \
  --offset-v 0.0 \
  --settle-time-s 0.2 \
  --mso-capture-delay-s 0.1 \
  --waveform-points 500 \
  --summary-csv data/dual_full_summary.csv \
  --waveform-dir data/dual_full_waveforms
```

Supported waveform values include `SIN`, `SQU`, `RAMP`, `PULS`, `NOIS`, and `DC`. `RAMP` is configured as a symmetric triangle with `SOURn:FUNC:RAMP:SYMM 50`.

## Generate Overlay Report

Use the CSV project after a sweep. If summary rows contain `mso_channel`, CH3/CH4 are plotted in the same figure per frequency using different colors.

```bash
cd /home/endsen/ai-control/ai-csv-control
env PYTHONPATH=src python3 -m ai_csv_control \
  --summary ../ai-sweep-control/data/dual_full_summary.csv \
  --output output/dual_full_overlay_report.html \
  --shared-scale \
  --max-points 500
```

## Single MSO Read

Read one CH3 waveform and build a one-row summary for visualization:

```bash
MSO_IP="192.168.31.196"
python3 -c 'import csv, sys
from pathlib import Path
sys.path.insert(0,"/home/endsen/ai-control/ai-mso-control/src")
from ai_mso_contral.oscilloscope import SocketOscilloscope
from ai_mso_contral.waveform import WaveformConfig, capture_waveform
base=Path("/home/endsen/ai-control/ai-sweep-control")
waveform_csv=base/"data/mso_current_ch3_waveform.csv"
summary_csv=base/"data/mso_current_ch3_summary.csv"
scope=SocketOscilloscope("'$MSO_IP'",5025)
try:
    rows=capture_waveform(scope, WaveformConfig(channel=3, captures=1, points=500, output_csv=str(waveform_csv)))
finally:
    scope.close()
voltages=[row["voltage_v"] for row in rows]
with summary_csv.open("w", newline="", encoding="utf-8") as handle:
    writer=csv.DictWriter(handle, fieldnames=["index","frequency_hz","mso_channel","waveform_csv","points","min_voltage_v","max_voltage_v"])
    writer.writeheader()
    writer.writerow({"index":1,"frequency_hz":0.0,"mso_channel":3,"waveform_csv":"data/mso_current_ch3_waveform.csv","points":len(rows),"min_voltage_v":min(voltages),"max_voltage_v":max(voltages)})
print(summary_csv)'
```

## Turn AWG CH1 Off

```bash
AWG_IP="192.168.31.197"
python3 -c 'import sys
sys.path.insert(0,"/home/endsen/ai-control/ai-awg-control/src")
from awg_ai_control.instruments import SocketAWG
awg=SocketAWG("'$AWG_IP'",5025)
awg.output_off(channel=1)
awg.close()
print("AWG CH1 output off")'
```

## Common Output Naming

Use descriptive output paths such as:

- `data/ch1_sine_100k_200k_ch3_summary.csv`
- `data/ch1_square_100k_200k_ch3_summary.csv`
- `data/dual_sine_100k_200k_ch3_ch4_summary.csv`
- `output/dual_sine_100k_200k_ch3_ch4_overlay_report.html`
