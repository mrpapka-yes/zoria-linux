#!/usr/bin/env python3
"""Генерує обої, логотип і кольорову схему Zoria. Потрібен Pillow (лише для обоїв)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SHARE = ROOT / "overlay" / "usr" / "share"
W, H = 3840, 2160


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(stops):
    column = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                column.putpixel((0, y), lerp(c0, c1, (t - p0) / (p1 - p0)))
                break
    return column.resize((W, H))


def ridge(rng, base, amp):
    """Лінія гір: midpoint displacement."""
    pts = [base + rng.uniform(-amp, amp) for _ in range(5)]
    rough = amp * 0.6
    for _ in range(8):
        nxt = []
        for a, b in zip(pts, pts[1:]):
            nxt += [a, (a + b) / 2 + rng.uniform(-rough, rough)]
        nxt.append(pts[-1])
        pts, rough = nxt, rough * 0.52
    step = W / (len(pts) - 1)
    return [(i * step, y) for i, y in enumerate(pts)]


def wallpaper():
    rng = random.Random(24)
    img = gradient([
        (0.00, (10, 12, 34)), (0.32, (32, 35, 82)), (0.52, (92, 66, 126)),
        (0.66, (196, 104, 128)), (0.76, (250, 166, 118)), (1.00, (255, 206, 146)),
    ]).convert("RGBA")

    stars = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(stars)
    for _ in range(1100):
        x, y = rng.uniform(0, W), rng.triangular(0, H * 0.55, 0)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        alpha = int(rng.uniform(70, 220) * (1 - y / (H * 0.6)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 236, 255, max(alpha, 0)))
    img.alpha_composite(stars)

    # Ранкова зоря: сяйво + вісім променів
    cx, cy = int(W * 0.70), int(H * 0.25)
    for radius, alpha, blur in [(190, 50, 90), (80, 90, 40), (30, 170, 14)]:
        glow = Image.new("RGBA", (W, H))
        ImageDraw.Draw(glow).ellipse(
            [cx - radius, cy - radius, cx + radius, cy + radius], fill=(255, 222, 190, alpha))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(blur)))
    rays = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(rays)
    for k in range(8):
        a = k * math.pi / 4
        length = 210 if k % 2 == 0 else 95
        side = 11
        d.polygon([
            (cx + math.cos(a) * length, cy + math.sin(a) * length),
            (cx + math.cos(a + math.pi / 2) * side, cy + math.sin(a + math.pi / 2) * side),
            (cx + math.cos(a - math.pi / 2) * side, cy + math.sin(a - math.pi / 2) * side),
        ], fill=(255, 244, 230, 235))
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(255, 252, 244, 255))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(1.2)))

    layers = [
        (0.66, 150, (150, 92, 136)), (0.72, 170, (108, 70, 118)),
        (0.79, 150, (72, 52, 98)), (0.86, 130, (43, 36, 73)),
        (0.94, 110, (20, 20, 45)),
    ]
    for i, (base, amp, color) in enumerate(layers):
        mist = Image.new("RGBA", (W, H))
        top = int(H * base)
        ImageDraw.Draw(mist).ellipse(
            [-W * 0.2, top - 70, W * 1.2, top + 190], fill=(255, 190, 170, 52 - i * 8))
        img.alpha_composite(mist.filter(ImageFilter.GaussianBlur(80)))
        line = ridge(rng, H * base, amp)
        layer = Image.new("RGBA", (W, H))
        ImageDraw.Draw(layer).polygon(line + [(W, H), (0, H)], fill=color + (255,))
        img.alpha_composite(layer)

    out = SHARE / "wallpapers" / "Zoria" / "contents" / "images" / "3840x2160.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, quality=94, subsampling=0)


def logo():
    points = []
    for k in range(16):
        a = k * math.pi / 8 - math.pi / 2
        r = 30 if k % 4 == 0 else (21 if k % 2 == 0 else 10)
        points.append(f"{32 + r * math.cos(a):.2f},{32 + r * math.sin(a):.2f}")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffd9a8"/><stop offset="1" stop-color="#f0788c"/>'
        '</linearGradient></defs>'
        f'<polygon fill="url(#g)" points="{" ".join(points)}"/></svg>\n'
    )
    out = SHARE / "icons" / "hicolor" / "scalable" / "apps" / "zoria.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)


def colors():
    text, dim = "232,230,245", "160,157,190"
    accent = "240,136,140"

    def group(name, bg, alt, fg=text):
        return "\n".join([
            f"[Colors:{name}]",
            f"BackgroundAlternate={alt}", f"BackgroundNormal={bg}",
            f"DecorationFocus={accent}", "DecorationHover=250,166,118",
            f"ForegroundActive={accent}", f"ForegroundInactive={dim}",
            "ForegroundLink=150,170,255", "ForegroundNegative=242,95,110",
            "ForegroundNeutral=245,185,100", f"ForegroundNormal={fg}",
            "ForegroundPositive=110,210,160", "ForegroundVisited=185,150,235",
        ])

    groups = [
        group("Button", "43,41,66", "54,51,82"),
        group("Complementary", "20,19,35", "28,26,46"),
        group("Header", "26,25,43", "33,31,52"),
        group("Selection", accent, "200,100,120", "26,18,30"),
        group("Tooltip", "33,31,52", "43,41,66"),
        group("View", "22,21,37", "29,27,47"),
        group("Window", "28,27,46", "36,34,57"),
    ]
    wm = "\n".join([
        "[WM]", "activeBackground=26,25,43", f"activeForeground={text}",
        "inactiveBackground=28,27,46", f"inactiveForeground={dim}",
    ])
    body = "\n\n".join(groups + [wm]) + "\n"

    scheme = SHARE / "color-schemes" / "ZoriaDark.colors"
    scheme.parent.mkdir(parents=True, exist_ok=True)
    scheme.write_text("[General]\nColorScheme=ZoriaDark\nName=Zoria Dark\n\n" + body)

    # Plasma читає кольори прямо з kdeglobals, тому дублюємо їх туди
    base = f"""[General]
ColorScheme=ZoriaDark
AccentColor={accent}
font=Inter,10,-1,5,400,0,0,0,0,0
menuFont=Inter,10,-1,5,400,0,0,0,0,0
toolBarFont=Inter,10,-1,5,400,0,0,0,0,0
smallestReadableFont=Inter,8,-1,5,400,0,0,0,0,0
fixed=JetBrainsMono Nerd Font,10,-1,5,400,0,0,0,0,0

[Icons]
Theme=Papirus-Dark

[KDE]
LookAndFeelPackage=org.zoria.desktop
AnimationDurationFactor=0.8
"""
    kg = ROOT / "overlay" / "etc" / "xdg" / "kdeglobals"
    kg.parent.mkdir(parents=True, exist_ok=True)
    kg.write_text(base + "\n" + body)


if __name__ == "__main__":
    wallpaper()
    logo()
    colors()
    print("ok")
