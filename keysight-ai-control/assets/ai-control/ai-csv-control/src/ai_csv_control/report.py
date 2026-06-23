from __future__ import annotations

import html
from pathlib import Path

from .data import Waveform


def generate_html_report(
    waveforms: list[Waveform],
    *,
    title: str,
    shared_scale: bool = False,
    width: int = 900,
    height: int = 260,
) -> str:
    if not waveforms:
        raise ValueError("at least one waveform is required")

    global_min = min(waveform.min_voltage_v for waveform in waveforms)
    global_max = max(waveform.max_voltage_v for waveform in waveforms)

    cards = []
    for frequency_hz, group in grouped_by_frequency(waveforms):
        if shared_scale:
            y_min = global_min
            y_max = global_max
        else:
            y_min = min(waveform.min_voltage_v for waveform in group)
            y_max = max(waveform.max_voltage_v for waveform in group)
        cards.append(render_frequency_group(frequency_hz, group, y_min=y_min, y_max=y_max, width=width, height=height))

    rows = "\n".join(
        "<tr>"
        f"<td>{index}</td>"
        f"<td>{format_frequency(waveform.frequency_hz)}</td>"
        f"<td>{format_channel(waveform)}</td>"
        f"<td>{len(waveform.voltages_v)}</td>"
        f"<td>{waveform.min_voltage_v:.6g}</td>"
        f"<td>{waveform.max_voltage_v:.6g}</td>"
        f"<td>{html.escape(str(waveform.csv_path))}</td>"
        "</tr>"
        for index, waveform in enumerate(waveforms, start=1)
    )

    scale_note = "shared voltage scale" if shared_scale else "per-waveform voltage scale"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f6f7f9;
      color: #1f2933;
    }}
    body {{
      margin: 0;
      padding: 24px;
    }}
    main {{
      max-width: 1180px;
      margin: 0 auto;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      font-weight: 700;
      letter-spacing: 0;
    }}
    .meta {{
      margin: 0 0 20px;
      color: #52616f;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: #ffffff;
      border: 1px solid #d9e1e8;
      margin: 0 0 22px;
      font-size: 13px;
    }}
    th, td {{
      text-align: left;
      border-bottom: 1px solid #e6ebf0;
      padding: 8px 10px;
      vertical-align: top;
    }}
    th {{
      background: #edf2f6;
      font-weight: 650;
    }}
    .waveform {{
      background: #ffffff;
      border: 1px solid #d9e1e8;
      border-radius: 6px;
      padding: 14px;
      margin: 0 0 16px;
    }}
    .waveform h2 {{
      margin: 0 0 8px;
      font-size: 17px;
      letter-spacing: 0;
    }}
    .channel-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
      gap: 12px;
    }}
    .channel-card {{
      min-width: 0;
    }}
    .channel-card h3 {{
      margin: 0 0 6px;
      font-size: 15px;
      letter-spacing: 0;
    }}
    .legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin: 0 0 10px;
      font-size: 13px;
      color: #334e68;
    }}
    .legend-item {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .legend-swatch {{
      width: 18px;
      height: 3px;
      display: inline-block;
    }}
    .stats {{
      margin: 0 0 10px;
      color: #52616f;
      font-size: 13px;
    }}
    svg {{
      width: 100%;
      height: auto;
      display: block;
      background: #fbfcfd;
      border: 1px solid #e2e8ee;
    }}
    .axis {{
      stroke: #8a98a8;
      stroke-width: 1;
    }}
    .grid {{
      stroke: #e2e8ee;
      stroke-width: 1;
    }}
    .trace {{
      fill: none;
      stroke: #1261a6;
      stroke-width: 1.7;
    }}
    .zero {{
      stroke: #c45252;
      stroke-width: 1;
      stroke-dasharray: 4 4;
    }}
  </style>
</head>
<body>
  <main>
    <h1>{html.escape(title)}</h1>
    <p class="meta">{len(waveforms)} waveform(s), {html.escape(scale_note)}.</p>
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>Frequency</th>
          <th>Channel</th>
          <th>Points</th>
          <th>Min V</th>
          <th>Max V</th>
          <th>Source CSV</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>
    {''.join(cards)}
  </main>
</body>
</html>
"""


def render_frequency_group(
    frequency_hz: float,
    waveforms: list[Waveform],
    *,
    y_min: float,
    y_max: float,
    width: int,
    height: int,
) -> str:
    svg = render_multi_svg(waveforms, y_min=y_min, y_max=y_max, width=width, height=height)
    legend = " ".join(
        f'<span class="legend-item"><span class="legend-swatch" style="background:{trace_color(index)}"></span>{html.escape(format_channel(waveform))}</span>'
        for index, waveform in enumerate(waveforms)
    )
    stats = " | ".join(
        f"{format_channel(waveform)} points={len(waveform.voltages_v)} min={waveform.min_voltage_v:.6g} V max={waveform.max_voltage_v:.6g} V"
        for waveform in waveforms
    )
    return f"""
    <section class="waveform">
      <h2>{html.escape(format_frequency(frequency_hz))}</h2>
      <p class="stats">{html.escape(stats)}</p>
      <div class="legend">{legend}</div>
      {svg}
    </section>
"""


def render_waveform_card(waveform: Waveform, *, y_min: float, y_max: float, width: int, height: int) -> str:
    svg = render_svg(waveform.times_s, waveform.voltages_v, y_min=y_min, y_max=y_max, width=width, height=height)
    return f"""
    <section class="channel-card">
      <h3>{html.escape(format_channel(waveform))}</h3>
      <p class="stats">points={len(waveform.voltages_v)} min={waveform.min_voltage_v:.6g} V max={waveform.max_voltage_v:.6g} V</p>
      {svg}
    </section>
"""


def render_svg(times: list[float], voltages: list[float], *, y_min: float, y_max: float, width: int, height: int) -> str:
    return render_multi_svg(
        [Waveform(0.0, None, Path(""), times, voltages, min(voltages), max(voltages))],
        y_min=y_min,
        y_max=y_max,
        width=width,
        height=height,
    )


def render_multi_svg(waveforms: list[Waveform], *, y_min: float, y_max: float, width: int, height: int) -> str:
    pad_left = 56
    pad_right = 16
    pad_top = 16
    pad_bottom = 34
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom
    all_times = [time for waveform in waveforms for time in waveform.times_s]
    if not all_times:
        raise ValueError("waveform has no time data")
    x_min = min(all_times)
    x_max = max(all_times)
    if x_min == x_max:
        x_max = x_min + 1.0
    if y_min == y_max:
        y_min -= 1.0
        y_max += 1.0

    def x(value: float) -> float:
        return pad_left + ((value - x_min) / (x_max - x_min)) * plot_w

    def y(value: float) -> float:
        return pad_top + (1.0 - ((value - y_min) / (y_max - y_min))) * plot_h

    traces = []
    for index, waveform in enumerate(waveforms):
        points = " ".join(
            f"{x(t):.2f},{y(v):.2f}" for t, v in zip(waveform.times_s, waveform.voltages_v)
        )
        traces.append(
            f'<polyline class="trace" style="stroke:{trace_color(index)}" points="{points}" />'
        )
    zero_line = ""
    if y_min <= 0 <= y_max:
        yz = y(0)
        zero_line = f'<line class="zero" x1="{pad_left}" y1="{yz:.2f}" x2="{width - pad_right}" y2="{yz:.2f}" />'

    grid_lines = []
    for index in range(5):
        yy = pad_top + index * plot_h / 4
        grid_lines.append(f'<line class="grid" x1="{pad_left}" y1="{yy:.2f}" x2="{width - pad_right}" y2="{yy:.2f}" />')
    for index in range(5):
        xx = pad_left + index * plot_w / 4
        grid_lines.append(f'<line class="grid" x1="{xx:.2f}" y1="{pad_top}" x2="{xx:.2f}" y2="{height - pad_bottom}" />')

    return f"""<svg viewBox="0 0 {width} {height}" role="img" aria-label="waveform">
      {''.join(grid_lines)}
      {zero_line}
      {''.join(traces)}
      <line class="axis" x1="{pad_left}" y1="{pad_top}" x2="{pad_left}" y2="{height - pad_bottom}" />
      <line class="axis" x1="{pad_left}" y1="{height - pad_bottom}" x2="{width - pad_right}" y2="{height - pad_bottom}" />
      <text x="8" y="{pad_top + 4}" font-size="12">{y_max:.4g} V</text>
      <text x="8" y="{height - pad_bottom}" font-size="12">{y_min:.4g} V</text>
      <text x="{pad_left}" y="{height - 10}" font-size="12">{x_min:.4g} s</text>
      <text x="{width - pad_right - 72}" y="{height - 10}" font-size="12">{x_max:.4g} s</text>
    </svg>"""


def write_report(path: Path, html_text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html_text, encoding="utf-8")


def format_frequency(frequency_hz: float) -> str:
    if abs(frequency_hz) >= 1_000_000:
        return f"{frequency_hz / 1_000_000:.6g} MHz"
    if abs(frequency_hz) >= 1_000:
        return f"{frequency_hz / 1_000:.6g} kHz"
    return f"{frequency_hz:.6g} Hz"


def format_channel(waveform: Waveform) -> str:
    return "CH?" if waveform.mso_channel is None else f"CH{waveform.mso_channel}"


def grouped_by_frequency(waveforms: list[Waveform]) -> list[tuple[float, list[Waveform]]]:
    groups: dict[float, list[Waveform]] = {}
    for waveform in waveforms:
        groups.setdefault(waveform.frequency_hz, []).append(waveform)
    return [
        (frequency, sorted(group, key=lambda waveform: waveform.mso_channel or 0))
        for frequency, group in sorted(groups.items())
    ]


def trace_color(index: int) -> str:
    colors = ["#1261a6", "#c45252", "#2f855a", "#805ad5", "#b7791f", "#2c7a7b"]
    return colors[index % len(colors)]
