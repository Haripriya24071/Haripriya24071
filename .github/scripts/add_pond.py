"""Composite a sunlit turquoise lily-pad pond under koi/koi.gif and koi/koi.png."""

import math
import random
from pathlib import Path
from typing import Tuple
from PIL import Image, ImageDraw


def _draw_lily_pad(
    canvas: Image.Image,
    cx: int,
    cy: int,
    radius: int,
    notch_angle: float,
    with_lotus: bool = False,
) -> None:
    """Draw a pixel-art lily pad with drop shadow, notch, veins, and optional lotus."""
    # Shadow underneath in water
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    sx, sy = cx + max(2, radius // 8), cy + max(3, radius // 6)
    start_deg = math.degrees(notch_angle) + 18
    end_deg = math.degrees(notch_angle) + 342
    s_draw.pieslice(
        [sx - radius, sy - radius, sx + radius, sy + radius],
        start=start_deg,
        end=end_deg,
        fill=(10, 48, 42, 105),
    )
    canvas.alpha_composite(shadow)

    # Main lily pad
    pad = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(pad)
    p_draw.pieslice(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        start=start_deg,
        end=end_deg,
        fill=(31, 82, 45, 255),
        outline=(21, 58, 32, 255),
    )

    # Subtle radial veins
    for i in range(7):
        ang = math.radians(start_deg + (end_deg - start_deg) * (i + 0.5) / 7.0)
        vx = cx + int(math.cos(ang) * radius * 0.82)
        vy = cy + int(math.sin(ang) * radius * 0.82)
        p_draw.line([(cx, cy), (vx, vy)], fill=(45, 112, 62, 180), width=1)

    canvas.alpha_composite(pad)

    if with_lotus:
        # Layered pink/white lotus flower near center of pad
        lx, ly = cx - radius // 10, cy + radius // 12
        petals = max(4, radius // 4)
        for i in range(8):
            ang = i * (math.pi / 4.0)
            px = lx + int(math.cos(ang) * petals * 0.75)
            py = ly + int(math.sin(ang) * petals * 0.75)
            r_p = max(2, petals // 2)
            p_draw_l = ImageDraw.Draw(canvas)
            p_draw_l.ellipse([px - r_p, py - r_p, px + r_p, py + r_p], fill=(244, 143, 177, 255))
        for i in range(6):
            ang = i * (math.pi / 3.0) + 0.3
            px = lx + int(math.cos(ang) * petals * 0.45)
            py = ly + int(math.sin(ang) * petals * 0.45)
            r_p = max(2, petals // 3)
            p_draw_l = ImageDraw.Draw(canvas)
            p_draw_l.ellipse([px - r_p, py - r_p, px + r_p, py + r_p], fill=(252, 228, 236, 255))
        p_draw_l = ImageDraw.Draw(canvas)
        c_r = max(2, petals // 4)
        p_draw_l.ellipse([lx - c_r, ly - c_r, lx + c_r, ly + c_r], fill=(255, 213, 79, 255))


def create_pond_background(size: Tuple[int, int]) -> Image.Image:
    """Create a sunlit turquoise lily-pad pond matching git-koi's pixel scale."""
    width, height = size
    pw, ph = max(1, width // 2), max(1, height // 2)
    radius = max(8, min(pw, ph) // 12)

    rng = random.Random(24071)

    # Seed points for subtle Voronoi water caustics (scaled by aspect ratio)
    num_seeds = max(28, int(28 * (pw / max(1, ph))))
    seeds = [(rng.randint(0, pw - 1), rng.randint(0, ph - 1)) for _ in range(num_seeds)]

    pond = Image.new("RGBA", (pw, ph), (0, 0, 0, 255))
    pixels = pond.load()

    for y in range(ph):
        ny = y / max(1, ph - 1)
        for x in range(pw):
            nx = x / max(1, pw - 1)
            # Sunlit diagonal patch from top-center/left
            sun = max(0.0, 1.0 - math.hypot((nx - 0.45) * 1.1, (ny - 0.35) * 1.3))
            sun = sun ** 1.4

            # Base turquoise-aqua water
            r = int(52 + 66 * sun)
            g = int(196 + 52 * sun)
            b = int(162 + 48 * sun)

            # Water caustic lines from 2nd-nearest minus nearest seed distance
            d1 = 1e9
            d2 = 1e9
            for sx, sy in seeds:
                d = (x - sx) * (x - sx) + (y - sy) * (y - sy)
                if d < d1:
                    d2 = d1
                    d1 = d
                elif d < d2:
                    d2 = d
            edge = math.sqrt(d2) - math.sqrt(d1)
            if edge < 2.2:
                caustic = (2.2 - edge) / 2.2
                boost = int(38 * caustic * (0.5 + 0.5 * sun))
                r = min(255, r + boost)
                g = min(255, g + boost)
                b = min(255, b + boost)

            pixels[x, y] = (r, g, b, 255)

    # Lily pads near edges/corners, leaving center open for the koi
    _draw_lily_pad(pond, int(pw * 0.08), int(ph * 0.14), int(min(pw, ph) * 0.15), 0.7, with_lotus=True)
    _draw_lily_pad(pond, int(pw * 0.10), int(ph * 0.80), int(min(pw, ph) * 0.19), 1.1, with_lotus=True)
    _draw_lily_pad(pond, int(pw * 0.92), int(ph * 0.24), int(min(pw, ph) * 0.17), 2.4, with_lotus=False)
    _draw_lily_pad(pond, int(pw * 0.90), int(ph * 0.86), int(min(pw, ph) * 0.16), 3.7, with_lotus=False)

    # Tiny floating duckweed clusters near the edges
    d_draw = ImageDraw.Draw(pond)
    clusters = [
        (int(pw * 0.06), int(ph * 0.45)),
        (int(pw * 0.92), int(ph * 0.52)),
        (int(pw * 0.34), int(ph * 0.92)),
    ]
    leaf_colors = [(76, 175, 80, 230), (129, 199, 132, 230), (46, 125, 50, 230)]
    for cx, cy in clusters:
        for _ in range(18):
            lx = cx + rng.randint(-14, 14)
            ly = cy + rng.randint(-14, 14)
            lr = rng.randint(1, 2)
            col = rng.choice(leaf_colors)
            d_draw.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], fill=col)

    resample = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
    return pond.resize((width, height), resample)


POND_SIZE = (768, 288)


def _draw_koi_ripples(canvas: Image.Image, cx: float, cy: float, t: float) -> Image.Image:
    """Draw subtle, expanding water ripple rings around the koi so it feels immersed."""
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    px = int(canvas.width * cx)
    py = int(canvas.height * cy)

    # Two staggered, gently expanding elliptical water rings
    for offset in (0.0, 0.5):
        age = (t + offset) % 1.0
        rx = int(38 + age * 55)
        ry = int(16 + age * 24)
        alpha = int(75 * (1.0 - age) ** 1.4)
        if alpha > 4:
            draw.ellipse(
                [px - rx, py - ry, px + rx, py + ry],
                outline=(210, 255, 245, alpha),
                width=2,
            )
    return Image.alpha_composite(canvas, overlay)


def _composite_koi_on_pond(
    bg: Image.Image,
    fg: Image.Image,
    cx: float = 0.5,
    cy: float = 0.5,
    angle_deg: float = 0.0,
    t: float = 0.0,
    with_ripples: bool = True,
) -> Image.Image:
    """Scale, smoothly orient, add water ripples, and place the koi inside the pond."""
    target_h = int(bg.height * 0.56)
    resample = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
    rot_resample = Image.Resampling.BICUBIC if hasattr(Image, "Resampling") else Image.BICUBIC
    fg_scaled = fg.resize((target_h, target_h), resample)
    if abs(angle_deg) > 0.3:
        fg_scaled = fg_scaled.rotate(angle_deg, resample=rot_resample, expand=True)
    canvas = _draw_koi_ripples(bg, cx, cy, t) if with_ripples else bg.copy()
    paste_x = int(bg.width * cx - fg_scaled.width / 2)
    paste_y = int(bg.height * cy - fg_scaled.height / 2)
    canvas.paste(fg_scaled, (paste_x, paste_y), fg_scaled)
    return canvas


# Closed Catmull-Rom waypoints exploring near all lily pads and across the pond
_POND_WAYPOINTS = [
    (0.22, 0.26),  # near top-left lotus/lily pad
    (0.48, 0.20),  # upper sunlit water
    (0.78, 0.28),  # near top-right lily pad
    (0.82, 0.68),  # near bottom-right lily pad
    (0.58, 0.78),  # lower pond
    (0.38, 0.48),  # weaving through center
    (0.20, 0.74),  # near bottom-left lotus/lily pad
    (0.16, 0.46),  # left edge back toward top-left
]


def _swim_pose(t: float) -> Tuple[float, float, float]:
    """Smooth closed Catmull-Rom tour visiting near the leaves and all around the pond."""
    pts = _POND_WAYPOINTS
    n = len(pts)
    s = (t % 1.0) * n
    i = int(s) % n
    u = s - int(s)

    p0 = pts[(i - 1) % n]
    p1 = pts[i]
    p2 = pts[(i + 1) % n]
    p3 = pts[(i + 2) % n]

    u2 = u * u
    u3 = u2 * u

    cx = 0.5 * (
        (2.0 * p1[0])
        + (-p0[0] + p2[0]) * u
        + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * u2
        + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * u3
    )
    cy = 0.5 * (
        (2.0 * p1[1])
        + (-p0[1] + p2[1]) * u
        + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * u2
        + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * u3
    )

    dx = 0.5 * (
        (-p0[0] + p2[0])
        + 2.0 * (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * u
        + 3.0 * (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * u2
    ) * POND_SIZE[0]
    dy = 0.5 * (
        (-p0[1] + p2[1])
        + 2.0 * (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * u
        + 3.0 * (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * u2
    ) * POND_SIZE[1]

    angle_deg = -math.degrees(math.atan2(dy, dx))
    return cx, cy, angle_deg


def process_png(path: Path) -> None:
    if not path.exists():
        return
    with Image.open(path) as img:
        fg = img.convert("RGBA")
        bg = create_pond_background(POND_SIZE)
        out = _composite_koi_on_pond(bg, fg, with_ripples=False)
        out.save(path, format="PNG")


def process_gif(path: Path) -> None:
    if not path.exists():
        return
    with Image.open(path) as img:
        bg = create_pond_background(POND_SIZE)
        n_frames = getattr(img, "n_frames", 1)
        # Keep up to 60 frames at ~95ms so the pond tour is smooth and still lightweight
        step = 2 if n_frames > 90 else 1
        selected = list(range(0, n_frames, step))
        total = len(selected)

        rgba_frames = []
        durations = []
        loop = img.info.get("loop", 0)

        for idx, frame_idx in enumerate(selected):
            img.seek(frame_idx)
            dur = max(85, img.info.get("duration", 70) * step)
            durations.append(dur)
            fg = img.convert("RGBA")
            t = idx / max(1, total)
            cx, cy, angle_deg = _swim_pose(t)
            composited = _composite_koi_on_pond(bg, fg, cx=cx, cy=cy, angle_deg=angle_deg, t=t)
            rgba_frames.append(composited.convert("RGB"))

        if rgba_frames:
            # Shared global palette + optimize=True keeps file size small (~1-2 MB)
            dither_none = Image.Dither.NONE if hasattr(Image, "Dither") else Image.NONE
            palette_enum = Image.Palette.ADAPTIVE if hasattr(Image, "Palette") else Image.ADAPTIVE
            master_palette = rgba_frames[0].convert("P", palette=palette_enum, colors=256)
            p_frames = [
                f.quantize(palette=master_palette, dither=dither_none)
                for f in rgba_frames
            ]
            p_frames[0].save(
                path,
                save_all=True,
                append_images=p_frames[1:],
                duration=durations,
                loop=loop,
                disposal=2,
                optimize=True,
            )


if __name__ == "__main__":
    koi_dir = Path("koi")
    process_gif(koi_dir / "koi.gif")
    process_png(koi_dir / "koi.png")
