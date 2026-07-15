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

# Only the canonical idle body is imported; expressions are derived from it.
SOURCE_FRAMES = {
    "idle_0.png": "jimeng-2026-07-15-7847-potato_____2D_____________-4b599502-18fa-4f5d-a655-1c220f57a2df.png",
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



def derive_mood_expressions(idle0: Image.Image) -> dict[str, Image.Image]:
    """Same body as idle_0; sad = bawling tears, happy = smile."""
    size = idle0.size[0]
    px0 = idle0.load()
    yellow = [(x, y) for y in range(size) for x in range(size) if _is_yellow(px0[x, y])]
    if not yellow:
        return {f"{n}_{i}.png": idle0.copy() for n in ("sad", "happy") for i in range(3)}

    xs = sorted(p[0] for p in yellow)
    mid = xs[len(xs) // 2]
    left = [(x, y) for x, y in yellow if x < mid]
    right = [(x, y) for x, y in yellow if x >= mid]

    def eye_bbox(pts: list[tuple[int, int]]) -> tuple[int, int, int, int]:
        xs_ = [p[0] for p in pts]
        ys_ = [p[1] for p in pts]
        return min(xs_), min(ys_), max(xs_), max(ys_)

    L, R = eye_bbox(left), eye_bbox(right)
    pinks = [
        (x, y)
        for y in range(size)
        for x in range(size)
        if (c := px0[x, y])[3] > 200
        and c[0] > 180
        and 100 < c[1] < 200
        and 100 < c[2] < 200
        and c[0] > c[1]
        and c[0] > c[2]
        and 35 <= y <= 55
        and 40 <= x <= 55
    ]
    nx = sum(p[0] for p in pinks) // len(pinks) if pinks else size // 2
    ny = max(p[1] for p in pinks) if pinks else size // 2

    tear = (70, 160, 235, 255)
    tear_mid = (110, 190, 245, 255)
    tear_hi = (180, 225, 255, 255)
    black = (20, 20, 24, 255)
    pink = (245, 130, 145, 255)
    pink_deep = (230, 90, 110, 255)
    muzzle = (245, 245, 248, 255)
    red_rim = (220, 120, 130, 255)
    pink_mouth = (240, 140, 150, 255)

    def on_cat(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < size and 0 <= y < size:
            p = img.load()
            if p[x, y][3] > 30:
                p[x, y] = color

    def cry_eyes(img: Image.Image, squeeze: float) -> None:
        p = img.load()
        for box in (L, R):
            x0, y0, x1, y1 = box
            h = y1 - y0 + 1
            cover = y0 + max(2, int(h * squeeze))
            for y in range(y0, cover + 1):
                for x in range(x0, x1 + 1):
                    c = p[x, y]
                    if _is_yellow(c) or _is_white_hi(c) or _is_dark(c):
                        ay = max(0, y0 - 2)
                        fur = p[x, ay] if p[x, ay][3] > 200 and not _is_yellow(p[x, ay]) else (150, 150, 158, 255)
                        if not _is_dark(fur):
                            p[x, y] = fur
            for x in range(x0, x1 + 1):
                on_cat(img, x, y1, red_rim)
                on_cat(img, x, min(size - 1, y1 + 1), red_rim)

    def bawling_mouth(img: Image.Image, stage: int) -> None:
        p = img.load()
        for x in range(nx - 6, nx + 7):
            for y in range(ny + 1, ny + 12):
                if 0 <= x < size and 0 <= y < size:
                    c = p[x, y]
                    if _is_dark(c) or (c[3] > 200 and c[0] > 180 and c[1] < 200 and c[2] < 200 and c[0] > c[1]):
                        p[x, y] = muzzle
        w = 3 + stage
        h = 2 + stage
        cy = ny + 4
        for dy in range(0, h + 1):
            for dx in range(-w, w + 1):
                on_cat(img, nx + dx, cy + dy, pink if dy < h else pink_deep)
        for dx in range(-w - 1, w + 2):
            on_cat(img, nx + dx, cy - 1, black)
            on_cat(img, nx + dx, cy + h + 1, black)
        for dy in range(0, h + 1):
            on_cat(img, nx - w - 1, cy + dy, black)
            on_cat(img, nx + w + 1, cy + dy, black)

    def big_tears(img: Image.Image, eye: tuple[int, int, int, int], stage: int) -> None:
        x0, y0, x1, y1 = eye
        if eye == L:
            base_x, flow = x0 + 1, -1
        else:
            base_x, flow = x1 - 1, 1
        start_y = y1 + 1
        if stage == 0:
            streams = [(0, 0, 2, "hi"), (0, 2, 2, "mid"), (flow, 4, 2, "mid"), (flow, 6, 1, "lo")]
        elif stage == 1:
            streams = [
                (0, 0, 2, "hi"), (0, 2, 3, "mid"), (flow, 4, 3, "mid"), (flow, 7, 2, "lo"),
                (flow * 2, 9, 2, "lo"), (flow, 11, 1, "lo"), (flow * -1, 3, 2, "mid"), (flow * -1, 6, 1, "lo"),
            ]
        else:
            streams = [
                (0, 0, 3, "hi"), (0, 2, 3, "mid"), (flow, 4, 3, "mid"), (flow, 7, 3, "lo"),
                (flow * 2, 10, 2, "lo"), (flow * 2, 13, 2, "lo"), (flow, 15, 2, "lo"), (flow * 2, 17, 1, "lo"),
                (flow * -1, 2, 2, "mid"), (flow * -1, 5, 2, "lo"), (flow * -1, 8, 2, "lo"), (0, 12, 2, "lo"),
                (flow * 3, 8, 1, "hi"), (flow * 3, 14, 1, "hi"), (flow * -2, 10, 1, "hi"),
            ]
        colors = {"hi": tear_hi, "mid": tear_mid, "lo": tear}
        for xo, yo, sz, kind in streams:
            cx, cy = base_x + xo, start_y + yo
            col = colors[kind]
            r = max(1, sz // 2)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r + 1:
                        on_cat(img, cx + dx, cy + dy, col)
            on_cat(img, cx, cy + r + 1, col)

    def blush(img: Image.Image) -> None:
        for box, side in ((L, -1), (R, 1)):
            x0, y0, x1, y1 = box
            bx = (x0 if side < 0 else x1) + side * 2
            by = y1 + 2
            for dy in range(0, 3):
                for dx in range(0, 3):
                    on_cat(img, bx + side * dx, by + dy, (255, 170, 180, 255))

    def smile(img: Image.Image, open_mouth: bool) -> None:
        p = img.load()
        my = ny + 3
        for x in range(nx - 4, nx + 5):
            for y in range(ny + 2, ny + 7):
                if 0 <= x < size and 0 <= y < size and _is_dark(p[x, y]):
                    p[x, y] = muzzle
        if open_mouth:
            for x in range(nx - 2, nx + 3):
                on_cat(img, x, my, black)
                on_cat(img, x, my + 1, pink_mouth)
            on_cat(img, nx - 3, my, black)
            on_cat(img, nx + 3, my, black)
            for x in range(nx - 2, nx + 3):
                on_cat(img, x, my + 2, black)
        else:
            for x, y in (
                (nx - 3, my + 1), (nx - 2, my), (nx - 1, my), (nx, my),
                (nx + 1, my), (nx + 2, my), (nx + 3, my + 1),
            ):
                on_cat(img, x, y, black)

    def squint(img: Image.Image, amount: float) -> None:
        p = img.load()
        for box in (L, R):
            x0, y0, x1, y1 = box
            cover = y0 + max(1, int((y1 - y0 + 1) * amount))
            for y in range(y0, cover + 1):
                for x in range(x0, x1 + 1):
                    c = p[x, y]
                    if _is_yellow(c) or _is_white_hi(c) or _is_dark(c):
                        ay = max(0, y0 - 2)
                        fur = p[x, ay] if p[x, ay][3] > 200 and not _is_yellow(p[x, ay]) else (150, 150, 158, 255)
                        if not _is_dark(fur):
                            p[x, y] = fur

    out: dict[str, Image.Image] = {}
    for stage in range(3):
        im = idle0.copy()
        cry_eyes(im, 0.5 + stage * 0.08)
        bawling_mouth(im, stage)
        blush(im)
        big_tears(im, L, stage)
        big_tears(im, R, stage)
        out[f"sad_{stage}.png"] = im

    for i, (open_m, amt) in enumerate(((False, 0.35), (True, 0.45), (True, 0.3))):
        im = idle0.copy()
        smile(im, open_m)
        squint(im, amt)
        out[f"happy_{i}.png"] = im
    return out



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
        derived = {}
        derived.update(derive_idle_expressions(idle0))
        derived.update(derive_mood_expressions(idle0))
        for name, img in derived.items():
            dest = args.out / name
            img.save(dest)
            print(f"OK {name} <- derived from idle_0")
    print(f"done -> {args.out}")


if __name__ == "__main__":
    main()
