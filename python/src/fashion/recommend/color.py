"""Colour helpers and palette suitability rules."""

from __future__ import annotations

import math

import numpy as np

from fashion.vision.skin_tone import srgb_to_lab

# Hue families that flatter each undertone (seasonal colour analysis, simplified)
FLATTERING: dict[str, set[str]] = {
    "warm": {"red", "orange", "yellow", "olive", "brown", "teal", "cream"},
    "cool": {"blue", "purple", "pink", "emerald", "grey", "navy", "white"},
    "neutral": {"teal", "navy", "red", "emerald", "grey", "cream", "pink", "blue"},
}


def hex_to_lab(hex_color: str) -> np.ndarray:
    value = hex_color.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"invalid hex colour: {hex_color}")
    rgb = np.array([int(value[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)
    return srgb_to_lab(rgb)


def delta_e(lab1: np.ndarray, lab2: np.ndarray) -> float:
    return float(np.linalg.norm(lab1 - lab2))


def suitability(item_family: str, item_hex: str, undertone: str, skin_l: float) -> float:
    """0-1: palette match (0.6) plus lightness contrast with the skin (0.4)."""
    palette = 1.0 if item_family in FLATTERING.get(undertone, set()) else 0.3
    contrast = min(abs(float(hex_to_lab(item_hex)[0]) - skin_l) / 50.0, 1.0)
    return round(0.6 * palette + 0.4 * contrast, 4)


def hue_angle(hex_color: str) -> float:
    lab = hex_to_lab(hex_color)
    return math.degrees(math.atan2(float(lab[2]), float(lab[1]))) % 360
