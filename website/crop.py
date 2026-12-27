"""Regenerate website/assets from docs/screenshots. Needs Pillow. Run from the repo root."""
from PIL import Image, ImageDraw

SRC, OUT = "docs/screenshots/", "website/assets/"


def cut(src, out, box, radius):
    """Crop a box and give it antialiased rounded corners, dropping the wallpaper."""
    im = Image.open(SRC + src).convert("RGBA").crop(box)
    w, h = im.size
    mask = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius * 4, fill=255)
    im.putalpha(mask.resize((w, h), Image.LANCZOS))
    im.save(OUT + out, quality=92, method=6)
    print(out, im.size)


# Whole panels, without wallpaper or menu bar
cut("light-hp.png", "list-light.webp", (117, 71, 875, 1109), 36)
# Details
cut("dark-article.png", "article-top.webp", (118, 182, 874, 709), 0)
cut("dark-filter.png", "rule-action.webp", (140, 452, 960, 1024), 0)

icon = Image.open(SRC + "RussReader-1024x1024@1x.png").convert("RGBA")
icon.resize((512, 512), Image.LANCZOS).save(OUT + "icon.png", optimize=True)
