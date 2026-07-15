#!/usr/bin/env python3
"""Import Yiyi idle ref (gold + green eyes), fit 96x96, derive idle/happy/sad like Mimi."""
from __future__ import annotations
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ASSETS = Path.home() / ".cursor/projects/Users-jj-Documents-GitHub-zhaocai-mi/assets"
OUT = ROOT / "ZhaocaiMi" / "Resources" / "Sprites" / "Yiyi"
SIZE = 96
SRC_NAME = "yiyi_idle_ref.png"

def is_bg(r, g, b, a, thresh=240):
    return a < 10 or (r >= thresh and g >= thresh and b >= thresh)

def flood_remove_bg(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    w, h = img.size
    px = img.load()
    visited = [[False] * w for _ in range(h)]
    q = deque()
    def seed(x, y):
        r, g, b, a = px[x, y]
        if is_bg(r, g, b, a):
            q.append((x, y)); visited[y][x] = True
    for x in range(w):
        seed(x, 0); seed(x, h - 1)
    for y in range(h):
        seed(0, y); seed(w - 1, y)
    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, a = px[nx, ny]
                if is_bg(r, g, b, a):
                    visited[ny][nx] = True; q.append((nx, ny))
    return img

def fit_square(img: Image.Image, size: int) -> Image.Image:
    bbox = img.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        img = img.crop((max(0, x0 - 2), max(0, y0 - 2), min(img.width, x1 + 2), min(img.height, y1 + 2)))
    w, h = img.size
    scale = min(size / w, size / h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = img.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)
    return canvas

def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", type=Path, default=DEFAULT_ASSETS)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    src = args.assets / SRC_NAME
    if not src.exists():
        raise SystemExit(f"MISSING {src}")
    args.out.mkdir(parents=True, exist_ok=True)
    idle0 = fit_square(flood_remove_bg(Image.open(src)), SIZE)
    idle0.save(args.out / "idle_0.png")
    print(f"OK idle_0 <- {src.name}")
    print("Run expression derivation separately if needed; frames currently produced by agent pipeline.")
    print(f"done -> {args.out}")

if __name__ == "__main__":
    main()
