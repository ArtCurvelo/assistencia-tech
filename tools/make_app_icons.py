"""Gera os ícones PNG do app instalável a partir da geometria de ``assets/logo.svg``.

Mudança add-installable-app. Sem dependências além do numpy: rasteriza as
formas do logo (fundo arredondado em degradê, dentes da engrenagem, anel e
raio) com superamostragem e grava PNG com ``zlib``.

Uso: ``python -m tools.make_app_icons``
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

import numpy as np

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "icons"
DARK = np.array([0x03, 0x10, 0x08], dtype=float)
PAGE = np.array([0x03, 0x0B, 0x16], dtype=float)
LIGHT = np.array([0x5D, 0xFF, 0x78], dtype=float)
GREEN = np.array([0x20, 0xC9, 0x40], dtype=float)
BOLT = [(35, 17.5), (23.5, 34), (31, 34), (28.5, 46.5), (40.5, 29.5), (33, 29.5), (36.5, 17.5)]
SS = 4  # superamostragem


def _inside_polygon(x: np.ndarray, y: np.ndarray, poly) -> np.ndarray:
    inside = np.zeros(x.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        cross = (y1 > y) != (y2 > y)
        xi = (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1
        inside ^= cross & (x < xi)
    return inside


def _logo_layers(x: np.ndarray, y: np.ndarray):
    """Coordenadas no sistema do SVG (0..64). Retorna (máscara do fundo, máscara escura)."""
    # Fundo: retângulo 64x64 com cantos de raio 16.
    cx = np.clip(x, 16, 48)
    cy = np.clip(y, 16, 48)
    background = ((x - cx) ** 2 + (y - cy) ** 2 <= 16 ** 2) & (x >= 0) & (x <= 64) & (y >= 0) & (y <= 64)
    r = np.hypot(x - 32, y - 32)
    # Dentes: anel r=21, traço 6, tracejado 8.25/8.24 ao longo da circunferência, girado -11°.
    angle = (np.degrees(np.arctan2(y - 32, x - 32)) + 11) % 360
    arc = np.radians(angle) * 21
    teeth = (np.abs(r - 21) <= 3) & ((arc % 16.49) < 8.25)
    ring = np.abs(r - 17.5) <= 2.25
    bolt = _inside_polygon(x, y, BOLT)
    return background, teeth | ring | bolt


def render(size: int, padding: float = 0.0, page_background: bool = False) -> np.ndarray:
    n = size * SS
    idx = (np.arange(n) + 0.5) / SS
    px, py = np.meshgrid(idx, idx)
    inner = size - 2 * padding
    x = (px - padding) * 64 / inner
    y = (py - padding) * 64 / inner
    background, dark = _logo_layers(x, y)
    t = np.clip((x + y) / 128, 0, 1)[..., None]
    rgb = LIGHT * (1 - t) + GREEN * t
    rgb = np.where(dark[..., None], DARK, rgb)
    alpha = background.astype(float)
    if page_background:
        rgb = np.where(background[..., None], rgb, PAGE)
        alpha = np.ones_like(alpha)
    rgba = np.concatenate([rgb * alpha[..., None], alpha[..., None] * 255], axis=-1)
    # Média dos blocos de superamostragem (alfa pré-multiplicado).
    rgba = rgba.reshape(size, SS, size, SS, 4).mean(axis=(1, 3))
    a = rgba[..., 3:4]
    rgb_out = np.where(a > 0, rgba[..., :3] / np.maximum(a / 255, 1e-9), 0)
    return np.concatenate([rgb_out, a], axis=-1).clip(0, 255).astype(np.uint8)


def write_png(path: Path, pixels: np.ndarray) -> None:
    h, w, _ = pixels.shape
    raw = b"".join(b"\x00" + pixels[row].tobytes() for row in range(h))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    write_png(ASSETS / "icon-192.png", render(192))
    write_png(ASSETS / "icon-512.png", render(512))
    # "maskable": o Android recorta em círculo; o logo fica dentro da zona segura (80%).
    write_png(ASSETS / "icon-maskable-512.png", render(512, padding=72, page_background=True))
    write_png(ASSETS / "apple-touch-icon.png", render(180, padding=14, page_background=True))
    for f in sorted(ASSETS.glob("*.png")):
        print(f.name, f.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
