#!/usr/bin/env python3
"""Import AI-generated Mimi frames: edge flood-fill transparent BG, fit to 96x96.

Preserves interior white fur (unlike naive near-white chroma key).
Idle 1–3 are derived from idle_0 with eye-only edits (no body scale).
Source frames live under Cursor agent assets by default.
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ASSETS = Path.home() / ".cursor/projects/Users-jj-Documents-GitHub-zhaocai-mi/assets"
OUT = ROOT / "ZhaocaiMi" / "Resources" / "Sprites" / "Mimi"
SIZE = 96

# idle_0 = canonical body; idle_1..3 are derived (expression only, locked silhouette).
SOURCE_FRAMES = {
    "idle_0.png": "jimeng-2026-07-15-7847-potato_____2D_____________-4b599502-18fa-4f5d-a655-1c220f57a2df.png",
    "happy_0.png": "mimi_happy_0.png",
    "happy_1.png": "mimi_happy_1.png",
    "happy_2.png": "mimi_happy_2.png",
    "sad_0.png": "mimi_sad_0.png",
    "sad_1.png": "mimi_sad_1.png",
    "sad_2.png": "mimi_sad_2.png",
}


def is_bg_color(r: int, g: int, b: int, a: int, thresh: int = 240) -> bool:
    if a < 10:
        return True
    return r >= thresh and g >= thresh and b >= thresh


def flood_remove_bg(img: Image.Image, thresh: int = 240) -> Image.Image:
    """Remove background by flood-filling from edges; keep interior white fur."""
    img = img.convert("RGBA")
    w, h = img.size
    px = img.load()
    visited = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    def try_seed(x: int, y: int) -> None:
        r, g, b, a = px[x, y]
        if is_bg_color(r, g, b, a, thresh):
            q.append((x, y))
            visited[y][x] = True

    for x in range(w):
        try_seed(x, 0)
        try_seed(x, h - 1)
    for y in range(h):
        try_seed(0, y)
        try_seed(w - 1, y)

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, a = px[nx, ny]
                if is_bg_color(r, g, b, a, thresh):
                    visited[ny][nx] = True
                    q.append((nx, ny))
    return img


def crop_content(img: Image.Image) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    pad = 2
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad)
    y1 = min(img.height, y1 + pad)
    return img.crop((x0, y0, x1, y1))


def fit_square(img: Image.Image, size: int) -> Image.Image:
    img = crop_content(img)
    w, h = img.size
    scale = min(size / w, size / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = img.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = (size - nw) // 2
    oy = (size - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas


def _is_yellow(c: tuple[int, int, int, int]) -> bool:
    r, g, b, a = c
    return a > 200 and r > 180 and g > 140 and b < 100


def _is_dark(c: tuple[int, int, int, int]) -> bool:
    r, g, b, a = c
    return a > 200 and r < 70 and g < 70 and b < 70


def _is_white_hi(c: tuple[int, int, int, int]) -> bool:
    r, g, b, a = c
    return a > 200 and r > 230 and g > 230 and b > 230


def _is_replace(c: tuple[int, int, int, int]) -> bool:
    """Iris, pupil, highlight, or eye outline — paint over with fur when blinking."""
    return _is_yellow(c) or _is_dark(c) or _is_white_hi(c)


def derive_idle_expressions(idle0: Image.Image) -> dict[str, Image.Image]:
    """Same body as idle_0; only eyes change.

    Blink = solid fur over the whole eye socket. No dark lid / eyeliner.
    """
    size = idle0.size[0]
    px0 = idle0.load()
    yellow = [(x, y) for y in range(size) for x in range(size) if _is_yellow(px0[x, y])]
    if not yellow:
        return {"idle_1.png": idle0.copy(), "idle_2.png": idle0.copy(), "idle_3.png": idle0.copy()}

    xs = sorted(p[0] for p in yellow)
    mid = xs[len(xs) // 2]
    left = [(x, y) for x, y in yellow if x < mid]
    right = [(x, y) for x, y in yellow if x >= mid]

    def padded_bbox(pts: list[tuple[int, int]], pad: int = 2) -> tuple[int, int, int, int]:
        xs_ = [p[0] for p in pts]
        ys_ = [p[1] for p in pts]
        return (
            max(0, min(xs_) - pad),
            max(0, min(ys_) - pad),
            min(size - 1, max(xs_) + pad),
            min(size - 1, max(ys_) + pad),
        )

    L, R = padded_bbox(left), padded_bbox(right)

    def sample_fur(img: Image.Image, x: int, y: int, box: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        p = img.load()
        x0, y0, x1, y1 = box
        for ay in range(y0 - 1, max(-1, y0 - 10), -1):
            if ay < 0:
                break
            c = p[x, ay]
            if c[3] > 200 and not _is_replace(c):
                return c
        for dx in (-4, -5, 4, 5, -3, 3):
            sx = min(size - 1, max(0, x + dx))
            for yy in (y, y0 - 1, (y0 + y1) // 2):
                if yy < 0:
                    continue
                c = p[sx, yy]
                if c[3] > 200 and not _is_replace(c) and not (x0 <= sx <= x1 and y0 <= yy <= y1):
                    return c
        return (245, 245, 248, 255) if abs(x - 48) < 10 else (155, 155, 162, 255)

    def cover(img: Image.Image, box: tuple[int, int, int, int], top_frac: float | None = None) -> None:
        p = img.load()
        x0, y0, x1, y1 = box
        y_end = y1 if top_frac is None else y0 + max(2, int((y1 - y0 + 1) * top_frac))
        for y in range(y0, y_end + 1):
            for x in range(x0, x1 + 1):
                if _is_replace(p[x, y]):
                    p[x, y] = sample_fur(img, x, y, box)

    idle1 = idle0.copy()
    cover(idle1, L, 0.7)
    cover(idle1, R, 0.7)

    # No fully-closed both-eyes frame — open again between half-blink and wink.
    idle2 = idle0.copy()

    idle3 = idle0.copy()
    cover(idle3, L)  # wink: left eye fur-covered only

    return {"idle_1.png": idle1, "idle_2.png": idle2, "idle_3.png": idle3}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=DEFAULT_ASSETS)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--size", type=int, default=SIZE)
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    idle0: Image.Image | None = None
    for name, filename in SOURCE_FRAMES.items():
        src = args.assets / filename
        if not src.exists():
            print(f"MISSING {src}")
            continue
        out = fit_square(flood_remove_bg(Image.open(src)), args.size)
        dest = args.out / name
        out.save(dest)
        print(f"OK {name} <- {src.name}")
        if name == "idle_0.png":
            idle0 = out

    if idle0 is not None:
        for name, img in derive_idle_expressions(idle0).items():
            dest = args.out / name
            img.save(dest)
            print(f"OK {name} <- derived from idle_0 (expression only)")
    print(f"done -> {args.out}")


if __name__ == "__main__":
    main()
