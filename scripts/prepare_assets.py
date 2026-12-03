#!/usr/bin/env python3
"""Prepare compressed screenshots, icons, Open Graph image, and social ads."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/workspace/star-apps-site")
ASSETS = ROOT / "assets"
SHOTS_OUT = ASSETS / "shots"
ICONS_OUT = ASSETS / "icons"
SOCIAL = ASSETS / "social"
TTF = ROOT / "scripts" / "Fredoka-variable.ttf"

INK = (58, 33, 93, 255)
INK_SOFT = (107, 84, 140, 255)
GRAPE = (123, 97, 255, 255)
GRAPE_DEEP = (91, 69, 198, 255)
MINT = (46, 196, 182, 255)
SUN = (255, 200, 87, 255)
SUN_DEEP = (224, 151, 0, 255)
PINK = (255, 143, 171, 255)
CREAM = (255, 246, 228, 255)
WHITE = (255, 255, 255, 255)
BEZEL = (42, 24, 72, 255)

SPELL_SHOTS = {
    "spell-home": "/workspace/star-spell-shots/levels-chromium/390x844-01-home-level1.png",
    "spell-spell": "/workspace/star-spell-shots/final/390x844-02-play-spell-tap.png",
    "spell-missing": "/workspace/star-spell-shots/final/390x844-02-play-missing.png",
    "spell-pick": "/workspace/star-spell-shots/levels-chromium/390x844-03-L3-pick.png",
    "spell-rhyme": "/workspace/star-spell-shots/levels-chromium/390x844-03-L3-rhyme.png",
    "spell-build": "/workspace/star-spell-shots/levels-chromium/390x844-03-L3-build.png",
    "spell-match": "/workspace/star-spell-shots/levels-chromium/390x844-04-L4-memory-open.png",
    "spell-results": "/workspace/star-spell-shots/levels-chromium/390x844-12-results-level-up.png",
    "spell-homework": "/workspace/star-spell-shots/final/390x844-07-scan.png",
}

MATH_SHOTS = {
    "math-home": "/workspace/star-math-shots/run2/chromium/00-home.png",
    "math-quick": "/workspace/star-math-shots/run2/chromium/L1-quick.png",
    "math-show": "/workspace/star-math-shots/run2/chromium/L3-show.png",
    "math-build": "/workspace/star-math-shots/run2/chromium/L1-build-reveal.png",
    "math-story": "/workspace/star-math-shots/run2/chromium/L1-story.png",
    "math-hop": "/workspace/star-math-shots/run2/chromium/L3-hop.png",
    "math-homework": "/workspace/star-math-shots/run2/chromium/p2-scan.png",
    "math-homework-home": "/workspace/star-math-shots/run2/chromium/p4-home-homework.png",
}


def font(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(TTF), size)
    try:
        f.set_variation_by_axes([100, weight])
    except Exception:
        pass
    return f


def rounded(im: Image.Image, radius: int) -> Image.Image:
    im = im.convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width, im.height), radius=radius, fill=255)
    out = im.copy()
    out.putalpha(mask)
    return out


def phone_mock(
    shot: Image.Image,
    inner_w: int = 340,
    bezel: int = 14,
    radius: int = 52,
    inner_radius: int = 40,
) -> Image.Image:
    shot = shot.convert("RGB")
    inner_h = int(inner_w * shot.height / shot.width)
    shot = shot.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
    shot = rounded(shot, inner_radius)

    w = inner_w + bezel * 2
    h = inner_h + bezel * 2
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=BEZEL)
    body.paste(shot, (bezel, bezel), shot)
    return body


def drop_shadow(im: Image.Image, blur: int = 28, offset: tuple[int, int] = (0, 18), opacity: int = 70) -> Image.Image:
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    # Use the alpha of im as a soft shadow
    alpha = im.split()[-1]
    shade = Image.new("RGBA", im.size, (58, 33, 93, opacity))
    shade.putalpha(alpha.point(lambda p: int(p * opacity / 255)))
    shade = shade.filter(ImageFilter.GaussianBlur(blur))
    canvas_w = im.width + abs(offset[0]) + blur * 2
    canvas_h = im.height + abs(offset[1]) + blur * 2
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sx = blur + (offset[0] if offset[0] > 0 else 0)
    sy = blur + (offset[1] if offset[1] > 0 else 0)
    ix = blur + (-offset[0] if offset[0] < 0 else 0)
    iy = blur + (-offset[1] if offset[1] < 0 else 0)
    canvas.paste(shade, (sx, sy), shade)
    canvas.paste(im, (ix, iy), im)
    return canvas


def gradient_bg(size: tuple[int, int]) -> Image.Image:
    w, h = size
    base = Image.new("RGB", size, (255, 245, 218))
    px = base.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        # cream -> soft lilac
        r = int(255 + (245 - 255) * t)
        g = int(245 + (236 - 245) * t)
        b = int(218 + (255 - 218) * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    def blob(cx, cy, rad, color, alpha):
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(*color[:3], alpha))
        return layer.filter(ImageFilter.GaussianBlur(int(rad * 0.35)))

    for layer in (
        blob(int(w * 0.08), int(h * 0.08), int(min(w, h) * 0.35), SUN, 90),
        blob(int(w * 0.95), int(h * 0.05), int(min(w, h) * 0.32), PINK, 70),
        blob(int(w * 0.92), int(h * 0.95), int(min(w, h) * 0.36), (77, 171, 247, 255), 70),
        blob(int(w * 0.05), int(h * 0.9), int(min(w, h) * 0.3), MINT, 70),
    ):
        overlay = Image.alpha_composite(overlay, layer)
    return Image.alpha_composite(base.convert("RGBA"), overlay)


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill=SUN, outline=SUN_DEEP, width=3):
    # 5-point star
    import math

    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)


def smile_star_icon(size: int, bg) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = int(size * 0.04)
    d.rounded_rectangle((pad, pad, size - pad, size - pad), radius=int(size * 0.22), fill=bg)
    cx = cy = size / 2
    r = size * 0.32
    draw_star(d, cx, cy - size * 0.02, r, fill=SUN, outline=SUN_DEEP, width=max(2, size // 80))
    # face
    eye_y = cy - size * 0.04
    eye_dx = size * 0.07
    eye_r = max(2, size // 28)
    d.ellipse((cx - eye_dx - eye_r, eye_y - eye_r, cx - eye_dx + eye_r, eye_y + eye_r), fill=INK)
    d.ellipse((cx + eye_dx - eye_r, eye_y - eye_r, cx + eye_dx + eye_r, eye_y + eye_r), fill=INK)
    # smile
    mouth_r = size * 0.09
    bbox = (cx - mouth_r, cy + size * 0.01, cx + mouth_r, cy + size * 0.14)
    d.arc(bbox, 20, 160, fill=INK, width=max(2, size // 40))
    return im


def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered_or_left(draw, text, fnt, fill, x, y, max_w, align="left", line_gap=1.12):
    lines = wrap_text(draw, text, fnt, max_w)
    ascent, descent = fnt.getmetrics()
    lh = int((ascent + descent) * line_gap)
    for i, line in enumerate(lines):
        tw = draw.textlength(line, font=fnt)
        px = x if align == "left" else x + (max_w - tw) / 2
        draw.text((px, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh, lines


def paste(base, overlay, xy, center=False):
    x, y = xy
    if center:
        x -= overlay.width // 2
        y -= overlay.height // 2
    base.alpha_composite(overlay, (int(x), int(y)))


def convert_shots():
    SHOTS_OUT.mkdir(parents=True, exist_ok=True)
    all_shots = {**SPELL_SHOTS, **MATH_SHOTS}
    for name, src in all_shots.items():
        im = Image.open(src).convert("RGB")
        # Cap width at 780 (already that); save sharp webp
        w = 780 if im.width > 780 else im.width
        h = int(im.height * (w / im.width))
        if (w, h) != im.size:
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        dest = SHOTS_OUT / f"{name}.webp"
        im.save(dest, "WEBP", quality=84, method=6)
        print(f"  shot {name}: {dest.stat().st_size // 1024}KB {im.size}")


def make_icons():
    ICONS_OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy("/workspace/star-spell/public/icons/icon-192.png", ICONS_OUT / "spell-192.png")
    shutil.copy("/workspace/star-spell/public/icons/icon-512.png", ICONS_OUT / "spell-512.png")
    shutil.copy("/workspace/star-math/public/icons/icon-192.png", ICONS_OUT / "math-192.png")
    shutil.copy("/workspace/star-math/public/icons/icon-512.png", ICONS_OUT / "math-512.png")

    # Combined site favicon / apple icon: gold star on grape
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")):
        smile_star_icon(size, GRAPE).save(ICONS_OUT / name, "PNG")

    # SVG favicon (simple, crisp)
    (ASSETS / "favicon.svg").write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="16" fill="#7b61ff"/>
  <polygon points="32,8 38,24 56,26 42,38 46,56 32,46 18,56 22,38 8,26 26,24" fill="#ffc857" stroke="#e09700" stroke-width="2" stroke-linejoin="round"/>
  <circle cx="27" cy="30" r="2.2" fill="#3a215d"/>
  <circle cx="37" cy="30" r="2.2" fill="#3a215d"/>
  <path d="M26 37c2.2 3.4 9.8 3.4 12 0" fill="none" stroke="#3a215d" stroke-width="2.2" stroke-linecap="round"/>
</svg>
""",
        encoding="utf-8",
    )
    print("  icons ready")


def make_og_and_social():
    SOCIAL.mkdir(parents=True, exist_ok=True)
    spell_home = Image.open(SPELL_SHOTS["spell-home"])
    math_home = Image.open(MATH_SHOTS["math-home"])
    spell_rhyme = Image.open(SPELL_SHOTS["spell-rhyme"])
    math_story = Image.open(MATH_SHOTS["math-story"])
    spell_hw = Image.open(SPELL_SHOTS["spell-homework"])
    math_hw = Image.open(MATH_SHOTS["math-homework"])
    spell_icon = Image.open(ICONS_OUT / "spell-512.png").convert("RGBA")
    math_icon = Image.open(ICONS_OUT / "math-512.png").convert("RGBA")

    def two_phones(left, right, inner_w, rot_l=-8, rot_r=8):
        p1 = drop_shadow(phone_mock(left, inner_w=inner_w).rotate(rot_l, resample=Image.Resampling.BICUBIC, expand=True))
        p2 = drop_shadow(phone_mock(right, inner_w=inner_w).rotate(rot_r, resample=Image.Resampling.BICUBIC, expand=True))
        return p1, p2

    def cluster(p1, p2, overlap=0.28):
        w = p1.width + int(p2.width * (1 - overlap))
        h = max(p1.height, p2.height)
        c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        # left slightly lower
        paste(c, p1, (0, h - p1.height))
        paste(c, p2, (w - p2.width, 0))
        return c

    # ---- Open Graph 1200x630 ----
    og = gradient_bg((1200, 630))
    d = ImageDraw.Draw(og)
    logo = smile_star_icon(64, GRAPE)
    paste(og, logo, (56, 52))
    d.text((132, 64), "Star Spell & Star Math", font=font(30, 650), fill=INK)
    y, _ = draw_centered_or_left(
        d,
        "Games kids want to play. Skills first graders need.",
        font(44, 700),
        INK,
        56,
        150,
        500,
        align="left",
        line_gap=1.08,
    )
    draw_centered_or_left(
        d,
        "Phonics, spelling, and Common Core math — with no ads, and progress that stays on your device.",
        font(22, 500),
        INK_SOFT,
        56,
        y + 18,
        500,
        align="left",
        line_gap=1.28,
    )
    p1, p2 = two_phones(spell_home, math_home, inner_w=210)
    phones = cluster(p1, p2, overlap=0.18)
    max_h = 560
    if phones.height > max_h:
        scale = max_h / phones.height
        phones = phones.resize((int(phones.width * scale), int(phones.height * scale)), Image.Resampling.LANCZOS)
    # Keep phones in the right third; never overlap the 560px text column
    px = max(580, 1200 - phones.width - 16)
    paste(og, phones, (px, (630 - phones.height) // 2 + 8))
    og_path = ASSETS / "og-image.png"
    og.convert("RGB").save(og_path, "PNG", optimize=True)
    og.convert("RGB").save(ASSETS / "og-image.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    print(f"  og {og_path.stat().st_size // 1024}KB")

    # ---- Instagram / Facebook square 1080 ----
    sq = gradient_bg((1080, 1080))
    ds = ImageDraw.Draw(sq)
    logo2 = smile_star_icon(88, GRAPE)
    paste(sq, logo2, (540, 64), center=True)
    y, _ = draw_centered_or_left(
        ds,
        "Star Spell & Star Math",
        font(28, 600),
        GRAPE_DEEP,
        80,
        120,
        920,
        align="center",
    )
    y, _ = draw_centered_or_left(
        ds,
        "Games kids want to play. Skills first graders need.",
        font(56, 700),
        INK,
        80,
        y + 10,
        920,
        align="center",
        line_gap=1.08,
    )
    p1, p2 = two_phones(spell_rhyme, math_story, inner_w=280)
    phones = cluster(p1, p2, overlap=0.2)
    max_h = 620
    if phones.height > max_h:
        scale = max_h / phones.height
        phones = phones.resize((int(phones.width * scale), int(phones.height * scale)), Image.Resampling.LANCZOS)
    # Leave room for a bottom caption
    paste(sq, phones, ((1080 - phones.width) // 2, min(y + 16, 1080 - phones.height - 120)))
    ds.rounded_rectangle((250, 960, 830, 1040), radius=40, fill=GRAPE)
    tw = ds.textlength("Try Level 1 free", font=font(32, 700))
    ds.text(((1080 - tw) / 2, 980), "Try Level 1 free", font=font(32, 700), fill=WHITE)
    sq.convert("RGB").save(SOCIAL / "instagram-square.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    sq.convert("RGB").save(SOCIAL / "facebook-square.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    print("  square ads")

    # ---- Story / Reel 1080x1920 ----
    st = gradient_bg((1080, 1920))
    dst = ImageDraw.Draw(st)
    paste(st, smile_star_icon(120, GRAPE), (540, 140), center=True)
    y, _ = draw_centered_or_left(
        dst,
        "Star Spell & Star Math",
        font(36, 600),
        GRAPE_DEEP,
        80,
        220,
        920,
        align="center",
    )
    y, _ = draw_centered_or_left(
        dst,
        "First-grade games that also teach.",
        font(70, 700),
        INK,
        70,
        y + 20,
        940,
        align="center",
        line_gap=1.05,
    )
    y, _ = draw_centered_or_left(
        dst,
        "Phonics, spelling, and Common Core math. No ads. Progress stays on your phone.",
        font(32, 500),
        INK_SOFT,
        90,
        y + 24,
        900,
        align="center",
        line_gap=1.2,
    )
    p1, p2 = two_phones(spell_home, math_home, inner_w=380)
    phones = cluster(p1, p2, overlap=0.18)
    max_h = 1100
    if phones.height > max_h:
        scale = max_h / phones.height
        phones = phones.resize((int(phones.width * scale), int(phones.height * scale)), Image.Resampling.LANCZOS)
    paste(st, phones, ((1080 - phones.width) // 2, y + 30))
    # bottom badge
    badge_y = 1920 - 220
    dst.rounded_rectangle((190, badge_y, 890, badge_y + 110), radius=55, fill=GRAPE)
    tw = dst.textlength("Try Level 1 free", font=font(40, 700))
    dst.text(((1080 - tw) / 2, badge_y + 32), "Try Level 1 free", font=font(40, 700), fill=WHITE)
    st.convert("RGB").save(SOCIAL / "instagram-story.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    print("  story ad")

    # ---- Landscape Facebook / X 1200x628 (variant with slightly different crop) ----
    # Reuse OG but also a homework-focused landscape
    hw = gradient_bg((1200, 628))
    dhw = ImageDraw.Draw(hw)
    paste(hw, smile_star_icon(68, GRAPE), (72, 58))
    dhw.text((152, 70), "Star Spell  &  Star Math", font=font(32, 650), fill=INK)
    y, _ = draw_centered_or_left(
        dhw,
        "Snap tonight’s homework. Practice it as a game.",
        font(44, 700),
        INK,
        56,
        150,
        500,
        align="left",
        line_gap=1.08,
    )
    draw_centered_or_left(
        dhw,
        "A photo of a spelling list or math worksheet stays on your device, then becomes a practice round.",
        font(22, 500),
        INK_SOFT,
        56,
        y + 16,
        500,
        align="left",
        line_gap=1.28,
    )
    p1, p2 = two_phones(spell_hw, math_hw, inner_w=210)
    phones = cluster(p1, p2, overlap=0.18)
    max_h = 560
    if phones.height > max_h:
        scale = max_h / phones.height
        phones = phones.resize((int(phones.width * scale), int(phones.height * scale)), Image.Resampling.LANCZOS)
    px = max(580, 1200 - phones.width - 16)
    paste(hw, phones, (px, (628 - phones.height) // 2 + 8))
    hw.convert("RGB").save(SOCIAL / "facebook-landscape.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    # also copy OG as social landscape-hero
    shutil.copy(ASSETS / "og-image.jpg", SOCIAL / "landscape-hero.jpg")
    print("  landscape ads")

    # ---- Safety square ----
    sf = gradient_bg((1080, 1080))
    dsf = ImageDraw.Draw(sf)
    paste(sf, smile_star_icon(100, MINT), (540, 90), center=True)
    y, _ = draw_centered_or_left(
        dsf,
        "Built to feel safe for families.",
        font(64, 700),
        INK,
        80,
        180,
        920,
        align="center",
        line_gap=1.08,
    )
    items = [
        "No ads",
        "No kid accounts",
        "Progress stays on the device",
        "Homework photos stay on the phone",
    ]
    box_y = y + 40
    fnt_i = font(34, 600)
    for item in items:
        dsf.rounded_rectangle((90, box_y, 990, box_y + 88), radius=28, fill=WHITE, outline=INK, width=4)
        dsf.ellipse((118, box_y + 22, 170, box_y + 74), fill=MINT)
        dsf.line((130, box_y + 50, 144, box_y + 64, 160, box_y + 36), fill=WHITE, width=5, joint="curve")
        dsf.text((196, box_y + 24), item, font=fnt_i, fill=INK)
        box_y += 108
    dsf.text((540, 1000), "Star Spell & Star Math  ·  Try Level 1 free", font=font(26, 550), fill=INK_SOFT, anchor="mm")
    sf.convert("RGB").save(SOCIAL / "safety-square.jpg", "JPEG", quality=90, optimize=True, subsampling=0)
    print("  safety ad")


def main():
    print("Preparing site assets…")
    convert_shots()
    make_icons()
    make_og_and_social()
    print("Done.")


if __name__ == "__main__":
    main()
