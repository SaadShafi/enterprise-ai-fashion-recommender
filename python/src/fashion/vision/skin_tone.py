"""Skin tone from pixels: YCbCr skin mask, CIELAB, Individual Typology Angle."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

ITA_GROUPS = (
    (55.0, "very_light"),
    (41.0, "light"),
    (28.0, "intermediate"),
    (10.0, "tan"),
    (-30.0, "brown"),
    (-1e9, "dark"),
)


def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """``rgb`` in 0-255, shape (..., 3) -> CIELAB (D65)."""
    c = np.asarray(rgb, dtype=float) / 255.0
    linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = linear @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    lab = np.stack(
        [116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])],
        axis=-1,
    )
    return np.asarray(lab, dtype=float)


def skin_mask(rgb: np.ndarray) -> np.ndarray:
    """Classic YCbCr skin-colour thresholds (Chai & Ngan)."""
    r, g, b = (rgb[..., i].astype(float) for i in range(3))
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return np.asarray((cb >= 77) & (cb <= 127) & (cr >= 133) & (cr <= 173), dtype=bool)


@dataclass(frozen=True)
class SkinTone:
    ita: float
    group: str
    undertone: str
    lab: tuple[float, float, float]
    skin_pixel_ratio: float


def estimate(pixels: np.ndarray) -> SkinTone:
    """``pixels``: array of RGB values, shape (n, 3) or (h, w, 3)."""
    flat = np.asarray(pixels, dtype=float).reshape(-1, 3)
    if flat.size == 0 or flat.min() < 0 or flat.max() > 255:
        raise ValueError("pixels must be RGB values in 0-255")
    mask = skin_mask(flat)
    if mask.sum() < max(10, 0.05 * len(flat)):
        raise ValueError("not enough skin-coloured pixels found")
    lab = np.median(srgb_to_lab(flat[mask]), axis=0)
    lightness, a, b = (float(v) for v in lab)
    ita = math.degrees(math.atan2(lightness - 50, b))
    group = next(name for limit, name in ITA_GROUPS if ita > limit)
    hue = math.degrees(math.atan2(b, a))
    undertone = "warm" if hue > 60 else "cool" if hue < 45 else "neutral"
    return SkinTone(
        round(ita, 2),
        group,
        undertone,
        (round(lightness, 2), round(a, 2), round(b, 2)),
        round(float(mask.mean()), 3),
    )
