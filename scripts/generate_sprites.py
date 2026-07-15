#!/usr/bin/env python3
"""Generate pixel-art cat sprite frames for 招财咪."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "ZhaocaiMi" / "Resources" / "Sprites"
SIZE = 64


def px(draw, x, y, color, scale=1):
    draw.rectangle([x, y, x + scale - 1, y + scale - 1], fill=color)


def draw_mimi_idle(frame: int) -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    grey = (120, 130, 145, 255)
    white = (245, 245, 250, 255)
    amber = (210, 150, 60, 255)
    pink = (230, 170, 170, 255)
    dark = (70, 75, 85, 255)
    breath = frame % 4
    y_off = 1 if breath in (1, 2) else 0

    # tail
    for i in range(6):
        px(d, 8 + i, 38 + i // 2 + y_off, grey)
    # body (chubby)
    for x in range(18, 50):
        for y in range(34 + y_off, 50 + y_off):
            if 22 <= x <= 46:
                px(d, x, y, grey if y < 42 + y_off else white)
    # head
    for x in range(28, 54):
        for y in range(18 + y_off, 38 + y_off):
            c = white if (x > 34 and y > 24 + y_off) or (x > 40 and y > 20 + y_off) else grey
            px(d, x, y, c)
    # ears
    px(d, 30, 16 + y_off, grey)
    px(d, 31, 15 + y_off, grey)
    px(d, 48, 16 + y_off, grey)
    px(d, 49, 15 + y_off, grey)
    # eyes
    px(d, 36, 26 + y_off, amber)
    px(d, 37, 26 + y_off, amber)
    px(d, 44, 26 + y_off, amber)
    px(d, 45, 26 + y_off, amber)
    px(d, 36, 27 + y_off, dark)
    px(d, 45, 27 + y_off, dark)
    # nose
    px(d, 40, 30 + y_off, pink)
    px(d, 41, 30 + y_off, pink)
    # paws
    for x in (24, 28, 38, 42):
        px(d, x, 49 + y_off, white)
        px(d, x + 1, 49 + y_off, white)
    return img


def draw_mimi_happy(frame: int) -> Image.Image:
    img = draw_mimi_idle(frame)
    d = ImageDraw.Draw(img)
    amber = (255, 200, 80, 255)
    # raised paw
    for y in range(28, 36):
        px(d, 52, y, (245, 245, 250, 255))
    # happy eyes (closed arcs simulated)
    px(d, 36, 27, amber)
    px(d, 37, 27, amber)
    px(d, 44, 27, amber)
    px(d, 45, 27, amber)
    return img


def draw_mimi_sad(frame: int) -> Image.Image:
    img = draw_mimi_idle(frame)
    d = ImageDraw.Draw(img)
    blue = (100, 130, 180, 255)
    # droopy ears offset
    px(d, 29, 17, (120, 130, 145, 255))
    px(d, 47, 17, (120, 130, 145, 255))
    # sad eyes
    px(d, 36, 28, blue)
    px(d, 45, 28, blue)
    # tear
    if frame % 2 == 0:
        px(d, 38, 31, blue)
    return img


def draw_yiyi_idle(frame: int) -> Image.Image:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    gold = (210, 160, 80, 255)
    dark_tip = (90, 70, 45, 255)
    cream = (250, 240, 220, 255)
    green = (80, 180, 90, 255)
    dark = (40, 60, 40, 255)
    pink = (230, 170, 170, 255)
    breath = frame % 4
    y_off = 1 if breath in (1, 2) else 0

    # slim tail
    for i in range(8):
        px(d, 10 + i, 36 + i // 3 + y_off, gold if i < 5 else dark_tip)
    # slim body
    for x in range(22, 46):
        for y in range(36 + y_off, 50 + y_off):
            c = cream if y > 42 + y_off else (gold if x < 38 else dark_tip)
            px(d, x, y, c)
    # head
    for x in range(32, 52):
        for y in range(20 + y_off, 38 + y_off):
            c = cream if y > 28 + y_off else gold
            px(d, x, y, c)
    # ears
    px(d, 33, 18 + y_off, gold)
    px(d, 49, 18 + y_off, gold)
    # big green eyes
    px(d, 37, 26 + y_off, green)
    px(d, 38, 26 + y_off, green)
    px(d, 44, 26 + y_off, green)
    px(d, 45, 26 + y_off, green)
    px(d, 37, 27 + y_off, dark)
    px(d, 45, 27 + y_off, dark)
    px(d, 38, 25 + y_off, (255, 255, 255, 200))
    # nose
    px(d, 41, 31 + y_off, pink)
    # slim paws
    for x in (26, 40):
        px(d, x, 49 + y_off, cream)
    return img


def draw_yiyi_happy(frame: int) -> Image.Image:
    img = draw_yiyi_idle(frame)
    d = ImageDraw.Draw(img)
    green = (120, 220, 100, 255)
    px(d, 37, 27, green)
    px(d, 38, 27, green)
    px(d, 44, 27, green)
    px(d, 45, 27, green)
    px(d, 52, 30, cream := (250, 240, 220, 255))
    px(d, 52, 31, cream)
    return img


def draw_yiyi_sad(frame: int) -> Image.Image:
    img = draw_yiyi_idle(frame)
    d = ImageDraw.Draw(img)
    blue = (80, 140, 200, 255)
    px(d, 37, 28, blue)
    px(d, 45, 28, blue)
    if frame % 2 == 0:
        px(d, 39, 32, blue)
    return img


def save_set(name: str, drawers: dict):
    folder = ROOT / name
    folder.mkdir(parents=True, exist_ok=True)
    for anim, fn in drawers.items():
        count = 4 if anim == "idle" else 3
        for i in range(count):
            img = fn(i)
            img.save(folder / f"{anim}_{i}.png")


def main():
    # Mimi uses hand-authored / AI front-facing potato frames in Resources/Sprites/Mimi.
    # Do not overwrite them with the procedural side-view placeholders.
    save_set("Yiyi", {
        "idle": draw_yiyi_idle,
        "happy": draw_yiyi_happy,
        "sad": draw_yiyi_sad,
    })
    print(f"Sprites saved to {ROOT} (Yiyi only; Mimi preserved)")


if __name__ == "__main__":
    main()
