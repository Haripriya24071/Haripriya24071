"""Composite a simple pixel-art blue water pond under koi/koi.gif and koi/koi.png."""

import random
from pathlib import Path
from typing import Tuple
from PIL import Image, ImageDraw


def create_pond_background(size: Tuple[int, int]) -> Image.Image:
    """Create a simple, clean pixel-art blue water pond with rounded corners."""
    width, height = size
    # Work at half resolution (2x2 pixel grid) to match git-koi's scale=2 pixel art
    pw, ph = max(1, width // 2), max(1, height // 2)
    radius = max(8, min(pw, ph) // 12)

    pond = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pond)

    # Calm, rich blue water gradient
    top_rgb = (29, 95, 138)     # #1d5f8a
    bottom_rgb = (20, 68, 102)  # #144466
    for y in range(ph):
        t = y / max(1, ph - 1)
        r = int(top_rgb[0] + (bottom_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bottom_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bottom_rgb[2] - top_rgb[2]) * t)
        draw.line([(0, y), (pw, y)], fill=(r, g, b, 255))

    # Sparse, subtle 1px-tall pixel-art water glints
    rng = random.Random(42)
    for _ in range(18):
        x = rng.randint(radius, pw - radius - 10)
        y = rng.randint(radius, ph - radius)
        length = rng.randint(3, 8)
        alpha = rng.randint(28, 52)
        draw.line([(x, y), (x + length, y)], fill=(169, 214, 229, alpha))

    # Rounded-corner mask
    mask = Image.new("L", (pw, ph), 0)
    m_draw = ImageDraw.Draw(mask)
    m_draw.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, fill=255)
    pond.putalpha(mask)

    return pond.resize((width, height), Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST)


def process_png(path: Path) -> None:
    if not path.exists():
        return
    with Image.open(path) as img:
        fg = img.convert("RGBA")
        bg = create_pond_background(fg.size)
        out = Image.alpha_composite(bg, fg)
        out.save(path, format="PNG")


def process_gif(path: Path) -> None:
    if not path.exists():
        return
    with Image.open(path) as img:
        bg = create_pond_background(img.size)
        frames = []
        durations = []
        loop = img.info.get("loop", 0)

        for frame_idx in range(getattr(img, "n_frames", 1)):
            img.seek(frame_idx)
            durations.append(img.info.get("duration", 100))
            fg = img.convert("RGBA")
            composited = Image.alpha_composite(bg, fg)
            alpha = composited.getchannel("A")
            p_frame = composited.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255)
            mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
            p_frame.paste(255, mask=mask)
            frames.append(p_frame)

        if frames:
            frames[0].save(
                path,
                save_all=True,
                append_images=frames[1:],
                duration=durations,
                loop=loop,
                disposal=2,
                transparency=255,
                optimize=False,
            )


if __name__ == "__main__":
    koi_dir = Path("koi")
    process_gif(koi_dir / "koi.gif")
    process_png(koi_dir / "koi.png")
