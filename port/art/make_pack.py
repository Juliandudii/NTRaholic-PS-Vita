"""Builds tailor/port.pack, the port's own pictures that go into the VPK (same format as textures.pack).

    pip install pillow numpy lz4 imagequant        and: node with playwright (Chromium) for the smooth drawings
    python make_pack.py

Drawings that stand in for a picture of the game carry that picture's number in resources.assets; the others have a name.
kind 0 is always used, 1 on consoles that confirm with X, 2 on those that confirm with O."""
import multiprocessing, os, subprocess, sys, tempfile, zlib
import lz4.block
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); PORT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(PORT), "converter"))
import pictures
sys.path.insert(0, HERE)
import brush, games, goods, outdoors, pixel, props, skin, tabletop
REPLACE = [  # number, drawing, kind
    (815, "console", 0), (452, "console_l", 0), (2034, "console_r", 0), (687, "pink", 0), (2748, "pink_down", 0),
    (3243, "sign_cross", 1), (3243, "sign_circle", 2), (1029, "px_cross", 1), (1029, "px_circle", 2), (2918, "px_circle", 1), (2918, "px_cross", 2), (825, "px_triangle", 0),
    (3182, "pk_cross", 1), (3182, "pk_circle", 2), (598, "pk_stick", 0), (238, "pk_dpad", 0), (419, "pk_left", 0), (2712, "pk_up", 0), (2478, "pk_down", 0), (1717, "pk_right", 0), (3181, "px_shoulders", 0)]
OWN = [("sign_back", "sign_circle", 1), ("sign_back", "sign_cross", 2), ("help_ok", "help_cross", 1), ("help_ok", "help_circle", 2), ("help_back", "help_circle", 1), ("help_back", "help_cross", 2)] + \
      [(n, n, 0) for n in ("help_stickl", "help_stickr", "help_dpad", "help_shoulders", "help_story", "help_start", "sign_tap", "sign_fast", "boot", "heart", "heart_dim", *skin.JOBS, *(n for n in pixel.JOBS if n[0] == "k"), *pixel.FULL)]
DOTS = {"outdoors": (("", .8395), ("_2", 1.679), ("_3", .8395 * 2 / 3), ("_4", .8395 * 4 / 9), ("_5", .8395 * 8 / 27), ("_6", .8395 * 16 / 81)), "goods": (("", 1.0),), "props": (("", 1.0),), "tabletop": (("", 1.0),), "games": (("", 1.0),)}  # drawings on the grid of the game's sprites, made with sprite.py: in which sizes each of a module's is stored. .8395: as large as the sprites are on the balcony, 1.679: when the view comes twice as close, and four for the views from further away, each two thirds of the one before, like those of the sprites


# outline of the broken heart on the start gate (twice the size of the gate)
OUTLINE = [(21, 138), (23, 119), (31, 104), (44, 95), (60, 91), (76, 95), (92, 106), (99, 98), (115, 90), (135, 91), (153, 99), (165, 115), (169, 135), (163, 156), (150, 176), (130, 196), (110, 213), (94, 223), (78, 213), (58, 196), (39, 178), (27, 158)]


def heart():  # the broken heart of the user's start gate, cut out; and a dim one to fill up while loading
    from PIL import ImageDraw, ImageFilter
    g = Image.open(os.path.join(PORT, "vita", "art", "livearea_sheet.png")).convert("RGB").crop((10, 511, 290, 669)); a = np.asarray(g).astype(np.float32)
    big = Image.new("L", (g.width * 4, g.height * 4)); ImageDraw.Draw(big).polygon([(x * 2, y * 2) for x, y in OUTLINE], fill=255); shape = np.asarray(big.filter(ImageFilter.GaussianBlur(3)).resize(g.size, Image.LANCZOS)).astype(np.float32) / 255
    dark = (a.max(2) < 105) | (shape < .5); out = np.zeros(dark.shape, bool); todo = [(0, 0)]; out[0, 0] = True      # the crack: dark and connected with the outside
    while todo:
        y, x = todo.pop()
        for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= v < out.shape[0] and 0 <= u < out.shape[1] and dark[v, u] and not out[v, u]: out[v, u] = True; todo.append((v, u))
    crack = np.asarray(Image.fromarray((~out).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255
    al = Image.fromarray((np.minimum(shape, crack) * 255).astype(np.uint8)); im = Image.merge("RGBA", (*g.split(), al)).crop((9, 43, 87, 113)); d = np.asarray(im).copy(); grey = d[..., :3].astype(np.float32).mean(2, keepdims=True)
    return {"heart": im, "heart_dim": Image.fromarray(np.dstack([(grey * np.array([.5, .28, .36]) + 6).clip(0, 255).astype(np.uint8), d[..., 3]]))}


def lossless(a):  # a large drawing with a palette of 256 colours, if nobody could tell the difference: a quarter of the memory, and quicker to unpack
    if a.shape[0] * a.shape[1] >= 128 * 128:
        pal, index, _ = pictures.quantise(a); d = np.abs(pal[index].astype(np.int32) - a).max(2); rms, seen = float(np.sqrt((d * d).mean())), float((d > 8).mean())
        if rms <= 1 and seen < .001:
            return pictures.PAL8, pal.tobytes() + index.tobytes()
        print(f"  kept in full colours: {a.shape[1]} x {a.shape[0]}, with a palette {rms:.2f} off on average, {seen:.2%} of its pixels by more than 8")
    return pictures.RGBA8, np.ascontiguousarray(a).tobytes()


def dots(job):
    module, name, scale = job; s = getattr(sys.modules[module], "JOBS")[name](); pins = [(name, *s.at, s.w, s.h)] if hasattr(s, "at") else []; pins += [(name + ".spout", *s.spout, 0, 0)] if hasattr(s, "spout") else []; return np.asarray(s.image() if name.startswith("town") else s.drawn(scale)), pins


def dotted():
    """All of them: the name in the pack and the picture."""
    jobs = [((m, n, k), n + end) for m, sizes in DOTS.items() for n in sys.modules[m].JOBS for end, k in sizes] + [(("goods", n, .68), n + "_s") for n in goods.JOBS if n[:4] == "sky_" and n[-2:] != "_b"]  # and the weather beside the clock
    with multiprocessing.get_context("fork").Pool() as pool: made = pool.map(dots, [j for j, _ in jobs], 4)
    with open(os.path.join(PORT, "engine", "pins.h"), "w") as f:
        f.write("// written by art/make_pack.py: for each drawing that has a place in a scene, its pixel that lies there (x to the right, y down) and its size\nstruct Pin { const char* name; float x, y, w, h; };\nstatic const Pin PINS[] = {\n")
        for name, x, y, w, h in sorted({p for _, pins in made for p in pins}): f.write(f'  {{"{name}", {x:.2f}f, {y:.2f}f, {w}, {h}}},\n')
        f.write("};\n")
    return {name: Image.fromarray(a) for (_, name), (a, _) in zip(jobs, made)}


def main():
    tmp = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "vector.py"), tmp], check=True); subprocess.run([sys.executable, "-I", os.path.join(HERE, "pixel.py"), tmp], check=True); subprocess.run([sys.executable, "-I", os.path.join(HERE, "skin.py"), tmp], check=True)
    subprocess.run(["node", os.path.join(HERE, "render.js"), tmp, os.path.join(PORT, "fonts")], check=True)
    small = dotted(); pics = dict(heart(), boot=Image.open(os.path.join(PORT, "vita", "art", "boot.png")), **small)
    for n in goods.APPS:  # the drawing of an app on its tile; both have the size in which the phone shows them
        t, m = Image.open(os.path.join(tmp, f"app_{n}.png")).convert("RGBA"), small.pop("mo_" + n); pics.pop("mo_" + n); t.alpha_composite(m.convert("RGBA"), (39 - m.width // 2, 37 - m.height // 2)); pics["app_" + n] = t
    table, body, at = [], [], 0
    for file, ident, name, kind in [("resources.assets", n, d, k) for n, d, k in REPLACE] + [("port", zlib.crc32(n.encode()), d, k) for n, d, k in OWN + [(n, n, 0) for n in small]]:
        im = pics.get(name) or Image.open(os.path.join(tmp, name + ".png")); a = pictures.premultiply(np.asarray(im.convert("RGBA"))); h, w = a.shape[:2]
        kind_, raw = lossless(a[::-1]); z = lz4.block.compress(raw, mode="high_compression", compression=12, store_size=False); smooth = name[:3] not in ("px_", "pk_", "kx_", "ks_", "key")
        table.append((zlib.crc32(file.encode()), ident, kind, w, h, 0, 0, 0, 0, w, h, kind_, int(smooth), 1, len(z), len(raw), at)); body.append(z); at += len(z)
    for name, m in brush.strokes().items():                   # the menus' brush strokes: one byte per pixel
        h, w = m.shape; raw = (m[::-1] * 255 + .5).astype(np.uint8).tobytes(); z = lz4.block.compress(raw, mode="high_compression", compression=12, store_size=False)
        table.append((zlib.crc32(b"port"), zlib.crc32(name.encode()), 0, w, h, 0, 0, 0, 0, w, h, pictures.A8, 1, 1, len(z), len(raw), at)); body.append(z); at += len(z)
    os.makedirs(os.path.join(PORT, "tailor"), exist_ok=True); pictures.write_pack(os.path.join(PORT, "tailor", "port.pack"), table, body)
    for n in ("heart", "heart_dim"): pics[n].save(os.path.join(tmp, n + ".png"))
    print(f"port.pack: {len(table)} pictures, {at / 1024:.0f} KB")


if __name__ == "__main__": main()
