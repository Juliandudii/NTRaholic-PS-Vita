"""Cuts the LiveArea pictures out of the sheet art/livearea_sheet.png and saves them the way the console wants them.

    pip install pillow numpy imagequant
    python make_livearea.py

The sheet holds everything in its final size: background 840x500, start gate 280x158, two icons 128x128 (without and with the
logo). Nothing is scaled except the picture shown while the app starts (960x544), which is a cut-out of the background.
The console needs 8-bit PNGs with a palette, not interlaced; anything else ends in an installation error (0x8010113D).
"""
import os
import imagequant
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = Image.open(os.path.join(HERE, "art", "livearea_sheet.png")).convert("RGB")
# name: box on the sheet, most bytes the console is known to accept
PARTS = {"livearea/contents/bg0.png": ((0, 0, 840, 500), 384 << 10), "livearea/contents/startup.png": ((10, 511, 290, 669), 64 << 10), "icon0.png": ((478, 521, 606, 649), 128 << 10)}


def save(im, name, limit):
    out = os.path.join(HERE, "sce_sys", name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for colors in (256, 192, 128, 96):                            # fewer colours pack better
        q = imagequant.quantize_pil_image(im.convert("RGBA"), dithering_level=.8, max_colors=colors, min_quality=0, max_quality=100)
        flat = Image.frombytes("P", q.size, q.tobytes()); pal = q.getpalette("RGB")[:768]
        flat.putpalette(pal + [0] * (768 - len(pal)))
        flat.save(out, optimize=True, bits=8)
        size = os.path.getsize(out)
        if size <= limit:
            print(f"{name}: {im.size[0]}x{im.size[1]}, {size / 1024:.0f} KB, {colors} colours")
            return
    raise SystemExit(f"{name} is too large")


def main():
    for name, (box, limit) in PARTS.items():
        save(SHEET.crop(box), name, limit)
    SHEET.crop((320, 521, 448, 649)).save(os.path.join(HERE, "art", "icon_without_logo.png"))
    # start-up picture: the background without its thin frame, in the shape of the screen
    boot = SHEET.crop((9, 9, 831, 475)).resize((960, 544), Image.LANCZOS)
    boot.save(os.path.join(HERE, "art", "boot.png"))
    save(boot, "pic0.png", 256 << 10)


if __name__ == "__main__":
    main()
