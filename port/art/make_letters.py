"""Draws the letters of the menus beforehand: port/tailor/letters.bin.

usage: make_letters.py <the Linux test program> <converted data> [files with recorded letters...]

letters.txt says which letters the menus use, one line for each font, size and edge. With recorded files (made by the test program
with LETTERS=<file>) the list is extended first. Kinds that show changing texts get all common letters. The drawing itself is done
by the port's own code (letters_make in engine/vui.cpp), so the result is exactly what the console would draw.

The texts that the game itself shows (engine/text.cpp) are in the list as "game <font>.<style> <sixteenths of a pixel>" with the
numbers of the letters inside the font file.
"""
import os
import subprocess
import sys
import tempfile

import lz4.block

HERE = os.path.dirname(os.path.abspath(__file__)); LIST = os.path.join(HERE, "letters.txt")
FONTS = ["text", "bold", "brush", "icon", "plain", "strong"]                # plain and strong: the letters of the game's own windows
COMMON = [chr(c) for c in range(33, 127)] + list("’‘“”…–—é·×")
ALPHA = [chr(c) for c in range(65, 91)] + [chr(c) for c in range(97, 123)]
NUMBERS = list("0123456789.,:$%+-/")


def main():
    program, data, recorded = sys.argv[1], sys.argv[2], sys.argv[3:]; kinds, game = {}, {}
    if os.path.exists(LIST):
        for line in open(LIST, encoding="utf-8"):
            if line.strip() and line[0] != "#":
                if line.startswith("game "):
                    _, font, px, codes = line.split(); face, style = font.split("."); game[int(face), int(style), int(px)] = {int(c, 16) for c in codes.split(",")}
                    continue
                f, px, fat, codes = line.split(); kinds[FONTS.index(f), int(px), int(fat)] = {int(c, 16) for c in codes.split(",")}
    for name in recorded:
        for line in open(name):
            k = int(line, 16); px = (k >> 32 & 0xffffff) / 8
            if k >> 63:
                if k >> 24 & 0xfffff < 100 * 16:
                    game.setdefault((k >> 48 & 0x7fff, k >> 44 & 15, k >> 24 & 0xfffff), set()).add(k & 0xffffff)
                continue
            if px == int(px):
                kinds.setdefault((k >> 60, int(px), k >> 58 & 3), set()).add(k & 0xffffffff)
    with open(LIST, "w", encoding="utf-8") as f:
        f.write("# letters the menus use: font, size, edge (0: none), letters as hexadecimal numbers; extended by make_letters.py\n")
        for (font, px, fat), codes in sorted(kinds.items()):
            f.write(f"{FONTS[font]} {px} {fat} {','.join('%x' % c for c in sorted(codes))}\n")
        for (face, style, px), codes in sorted(game.items()):
            f.write(f"game {face}.{style} {px} {','.join('%x' % c for c in sorted(codes))}\n")
    icons = {c for (font, px, fat), codes in kinds.items() if font == 3 for c in codes}; keys = set()
    for (font, px, fat), codes in kinds.items():
        if font == 3:
            want = icons if px <= 28 and not fat else codes
        elif font == 2:
            want = codes | {ord(c) for c in ALPHA}
        else:
            want = codes | {ord(c) for c in (COMMON if len(codes) >= 14 else NUMBERS)}
        for c in want:
            for phase in range(4 if font != 3 and px < 40 else 1):
                keys.add(font << 60 | (phase | fat << 2) << 56 | px * 8 << 32 | c)
    keys |= {1 << 63 | face << 48 | style << 44 | px << 24 | c for (face, style, px), codes in game.items() for c in codes}
    with tempfile.TemporaryDirectory() as d:
        with open(d + "/keys", "w") as f:
            f.writelines("%016x\n" % k for k in sorted(keys))
        env = dict(os.environ, LETTERS_MAKE=d + "/keys"); os.mkdir(d + "/save")
        subprocess.run([os.path.abspath(program), os.path.abspath(data), "--script", d + "/out", "--save", d + "/save", "--shots", d], cwd=os.path.dirname(HERE), env=env, check=True, stderr=subprocess.DEVNULL)
        table, pixels = open(d + "/out.table", "rb").read(), open(d + "/out.pixels", "rb").read()
    z = lz4.block.compress(pixels, mode="high_compression", compression=12, store_size=False); n = len(table) // 24
    with open(os.path.join(HERE, "..", "tailor", "letters.bin"), "wb") as f:
        f.write(b"NTXL" + (1).to_bytes(4, "little") + n.to_bytes(4, "little") + len(pixels).to_bytes(4, "little") + table + z)
    print(f"{len(keys)} letters wanted, {n} drawn, {len(pixels) / 1e6:.2f} MB of pixels, letters.bin has {(16 + len(table) + len(z)) / 1e6:.2f} MB")


main()
