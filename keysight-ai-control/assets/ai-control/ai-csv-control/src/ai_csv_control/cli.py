from __future__ import annotations

import argparse
from pathlib import Path

from .data import load_waveforms
from .report import generate_html_report, write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an HTML waveform report from sweep CSV output.")
    parser.add_argument("--summary", type=Path, required=True, help="Sweep summary CSV from ai-sweep-control.")
    parser.add_argument("--output", type=Path, default=Path("output/sweep_report.html"))
    parser.add_argument("--title", default="Sweep Waveform Report")
    parser.add_argument("--shared-scale", action="store_true", help="Use one voltage scale across all waveforms.")
    parser.add_argument("--max-points", type=int, default=1000, help="Maximum plotted points per waveform.")
    parser.add_argument("--width", type=int, default=900)
    parser.add_argument("--height", type=int, default=260)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    waveforms = load_waveforms(args.summary, max_points=args.max_points)
    html = generate_html_report(
        waveforms,
        title=args.title,
        shared_scale=args.shared_scale,
        width=args.width,
        height=args.height,
    )
    write_report(args.output, html)
    print(f"Wrote report for {len(waveforms)} waveform(s): {args.output}")
    return 0

