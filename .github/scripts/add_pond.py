"""Composite a simple blue water pond background under koi/koi.gif and koi/koi.png."""

from pathlib import Path
from typing import Tuple
from PIL import Image, ImageDraw


def create_pond_background(size: Tuple[int, int]) -> Image.Image:
    """Create a simple blue water pond with rounded corners."""
    width, height = size
    radius = max(16, min(width, height) // 10)

    # Subtle vertical blue water gradient
    pond = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pond)
    top_rgb = (46, 134, 193)     # calm medium-light pond blue
    bottom_rgb = (23, 86, 138)   # deeper pond blue

    for y in range(height):
        t = y / max(1, height - 1)
        r = int(top_rgb[0] + (bottom_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bottom_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bottom_rgb[2] - top_rgb[2]) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    # Subtle soft water highlight bands
    highlight = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    h_draw = ImageDraw.Draw(highlight)
    h_draw.ellipse(
        [int(width * 0.12), int(height * 0.10), int(width * 0.65), int(height * 0.42)],
        fill=(133, 193, 233, 35),
    )
    h_draw.ellipse(
        [int(width * 0.35), int(height * 0.55), int(width * 0.88), int(height * 0.85)],
        fill=(174, 214, 241, 25),
    )
    pond = Image.alpha_composite(pond, highlight)

    # Rounded-corner mask so outer corners remain transparent
    mask = Image.new("L", (width, height), 0)
    m_draw = ImageDraw.Draw(mask)
    m_draw.rounded_rectangle([0, 0, width - 1, height - 1], radius=radius, fill=255)

    # Thin subtle pond rim
    rim = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    r_draw = ImageDraw.Draw(rim)
    r_draw.rounded_rectangle(
        [1, 1, width - 2, height - 2],
        radius=radius,
        outline=(133, 193, 233, 90),
        width=2,
    )
    pond = Image.alpha_composite(pond, rim)
    pond.putalpha(mask)
    return pond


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
