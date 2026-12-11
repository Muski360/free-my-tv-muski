"""Generates the app icon, the TV banner and the site's images from tizen/icon.png (Pillow). Usage: python3 tools/make_art.py"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "tizen/icon.png")


def mark(size):
    """Resizes the Bastos TV logo to a square PNG icon."""
    return Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)


def banner(w=640, h=360):
    s = 2
    W, H = w * s, h * s
    img = Image.new("RGBA", (W, H))
    px = img.load()
    top_c, bot_c = (88, 36, 187), (35, 30, 75)
    for y in range(H):
        f = y / (H - 1)
        c = tuple(round(top_c[k] + (bot_c[k] - top_c[k]) * f) for k in range(3)) + (255,)
        for x in range(W):
            px[x, y] = c
    logo_size = int(H * 0.78)
    logo = mark(logo_size)
    mask = Image.new("L", (logo_size, logo_size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, logo_size - 1, logo_size - 1), radius=int(logo_size * 0.14), fill=255)
    logo.putalpha(mask)
    shadow = Image.new("RGBA", (logo_size + 40, logo_size + 40), (0, 0, 0, 0))
    smask = Image.new("L", (logo_size + 40, logo_size + 40), 0)
    ImageDraw.Draw(smask).rounded_rectangle((20, 20, 20 + logo_size - 1, 20 + logo_size - 1), radius=int(logo_size * 0.14), fill=110)
    shadow.putalpha(smask.filter(ImageFilter.GaussianBlur(12)))
    lx, ly = (W - logo_size) // 2, (H - logo_size) // 2
    img.alpha_composite(shadow, (lx - 20, ly - 14))
    img.alpha_composite(logo, (lx, ly))
    return img.resize((w, h), Image.LANCZOS).convert("RGB")


if __name__ == "__main__":
    res = os.path.join(ROOT, "app/res/drawable-nodpi")
    os.makedirs(res, exist_ok=True)
    mark(192).save(os.path.join(res, "icon.png"), "PNG", optimize=True)
    banner().save(os.path.join(res, "banner.png"), "PNG", optimize=True)
    site = os.path.join(ROOT, "docs/assets")
    os.makedirs(site, exist_ok=True)
    mark(512).save(os.path.join(site, "icon-512.png"), "PNG", optimize=True)
    mark(180).save(os.path.join(site, "apple-touch-icon.png"), "PNG", optimize=True)
    mark(64).save(os.path.join(site, "favicon-64.png"), "PNG", optimize=True)
    print("ok")
