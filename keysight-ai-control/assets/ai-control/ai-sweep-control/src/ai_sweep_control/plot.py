from __future__ import annotations


def downsample(values: list[float], width: int) -> list[float]:
    if width < 1:
        raise ValueError("width must be at least 1")
    if not values:
        return []
    if len(values) <= width:
        return values
    if width == 1:
        return [values[0]]

    step = (len(values) - 1) / (width - 1)
    return [values[round(index * step)] for index in range(width)]


def ascii_waveform(values: list[float], *, width: int = 80, height: int = 20) -> str:
    if height < 2:
        raise ValueError("height must be at least 2")
    sampled = downsample(values, width)
    if not sampled:
        return "(no waveform data)"

    v_min = min(sampled)
    v_max = max(sampled)
    if v_min == v_max:
        v_min -= 1.0
        v_max += 1.0

    grid = [[" " for _ in sampled] for _ in range(height)]
    for column, value in enumerate(sampled):
        normalized = (value - v_min) / (v_max - v_min)
        row = height - 1 - round(normalized * (height - 1))
        grid[row][column] = "*"

    lines = ["".join(row).rstrip() for row in grid]
    return "\n".join(lines) + f"\nmin={v_min:.6g} V max={v_max:.6g} V"

