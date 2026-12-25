#!/usr/bin/env python3
"""Writes converter/pictures.tsv: how large every picture is stored, so that all of them are equally sharp on the console.

    python picture_sizes.py <folder with measurements> <converter/pictures.tsv>

The measurements come from the test program (see BUILDING.md): runs/*.tsv, written while playing with DENS=<file>, tell how
many pixels of a picture lay under one pixel of the screen; close/*.tsv tell the same for whole stories and
menus with everything as the player sees it, also for the views that are closer than usual; scenes/*.tsv (command "denstat") hold it for everything a scene contains, hidden things included;
boxes.tsv (command "boxes") lists the part of its picture that every sprite uses.

Lines of the table: T, file, picture, scale, flags, x, y, width, height   a picture; x y width height: the part to keep, 0: all
                    S, file, sprite, file, picture, scale, x, y, width, height   one sprite cut out of a sheet of several
The scale is the stored size divided by the original one. Flags: 1 already multiplied by its alpha, 2 drawn beyond its edges,
16 n: the picture consists of squares of n x n pixels.
"""
import collections, glob, os, sys, zlib

FILES = ["globalgamemanagers", "globalgamemanagers.assets", "resources.assets"] + [f"level{i}" for i in range(8)] + [f"sharedassets{i}.assets" for i in range(8)]
SHARP = 1.2                                   # stored pixels per pixel of the screen
READY = {("resources.assets", 197), ("resources.assets", 696)}      # sheets of animations that are multiplied already
TILED = set()
# Pictures that the port's own pages show larger or smaller than the game did, or that the game shows in two very different sizes; measured on those pages.
OWN = {("resources.assets", k): v for k, v in {
    618: 2.5, 691: 2.5, 1708: 2.5, 2529: 2.5,                  # the rider
    89: .8, 3320: 1.6, 373: .9, 1236: .9,                      # the small phone, the phone's wallpaper, the faces of the planner
    1323: .21, 3341: .21, 441: .21, 651: 1.1, 796: 1.1, 2594: 1.1,      # cards, the hot spring's plate
    1031: .52, 2090: .51, 533: .61, 184: .56, 2354: .5,        # signs for the time of day, a picture of the help book
    1104: 1.2, 1694: 1., 570: 1., 1688: .6}.items()}           # a bench, two soft shadows, the ride's other city
OWN[("sharedassets0.assets", 101)] = .2                        # the name of the game
SQUARES = {("resources.assets", 1688): 4, ("resources.assets", 2807): 4}      # drawn in squares of so many pixels, each two of the console's: the city of the ride


def main(folder, out):
    name = {zlib.crc32(n.lower().encode()): n for n in FILES}
    size, seen = {}, collections.defaultdict(lambda: [0, 0., 1e9])
    for p in glob.glob(os.path.join(folder, "runs", "*.tsv")):
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            if int(c[0]) not in name:                          # one of the port's own pictures
                continue
            k = (name[int(c[0])], int(c[1])); size[k] = (int(c[2]), int(c[3])); frames = int(c[14])
            if float(c[9]) > 30:
                e = seen[k]; e[0] += frames; e[1] += frames * float(c[10]); e[2] = min(e[2], float(c[11]))
    near, often = {}, collections.defaultdict(list)            # the closest view that lasts for a while; all views and how long they last
    for p in sorted(glob.glob(os.path.join(folder, "close", "*.tsv"))):
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            if int(c[0]) in name and int(c[14]) >= 20 and float(c[9]) > 400:
                k = (name[int(c[0])], int(c[1])); near[k] = min(near.get(k, 1e9), float(c[10])); often[k].append((float(c[10]), int(c[14])))
    usual = {}
    for k, v in often.items():
        v.sort(); half = sum(n for _, n in v) / 2
        for d, n in v:
            half -= n
            if half <= 0:
                usual[k] = d; break
    still, sprite = {}, {}
    for p in glob.glob(os.path.join(folder, "scenes", "*.tsv")):
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            if c[0] == "sprite":
                k = (c[1], int(c[2])); sprite[k] = min(sprite.get(k, 1e9), float(c[4]))
            elif int(c[0]) in name:
                k = (name[int(c[0])], int(c[1])); still[k] = min(still.get(k, 1e9), float(c[3]))
    boxes = collections.defaultdict(list)
    for line in open(os.path.join(folder, "boxes.tsv")):
        c = line.rstrip("\n").split("\t"); k = (c[2], int(c[3])); size[k] = (int(c[4]), int(c[5])); boxes[k].append((c[0], int(c[1]), [float(v) for v in c[6:10]]))
    other = {(name[int(a)], int(b)): (int(w), int(h), bool(int(u))) for a, b, w, h, u in (l.split() for l in open(os.path.join(folder, "pictures.txt")))}

    def pixels(k, spr=None):
        """Original pixels under one pixel of the screen: the largest view that is usual."""
        v = []
        if spr in sprite:
            v.append(sprite[spr])
        elif k in still:
            v.append(still[k])
        if k in seen and seen[k][0]:
            n, s, lo = seen[k]; v.append(max(lo, .7 * s / n))
        if not v:
            return None
        return max(min(v), .5 * max(v))

    def rate(k, w, h, spr=None):
        if k in OWN:
            return OWN[k]
        p = pixels(k, spr)
        if p is None:
            s = 1. if max(w, h) <= 128 else .5
            return min(s, 1024 / max(w, h))
        s = SHARP / p
        if spr is None and k in near:          # never softer there than the original allows; small ones may even grow, as long as they don't flicker in their usual view
            s = max(s, min(1.1 / near[k], 1.) if w * h > 1e6 else min(SHARP / near[k], 1.9 / usual[k], 2.))
        if .88 < s < 1.18:
            s = 1.
        s = min(s, 2.5, 4096 / max(w, h))
        if 1 < s < 1.35 and w * h * s * s > 5e6:
            s = 1.                             # nothing to gain for that much memory
        most = (9.5e6 / (w * h)) ** .5         # not more than 9.5 million pixels, except for what the game's picture really holds
        s = max(min(s, most), min(s, 1., 1 / p))
        if 1 < s < 1.18:
            s = 1.
        return max(s, min(1., 8 / max(w, h)))

    def box(b, w, h):                          # a few pixels more, so that soft edges have room
        x0, y0, x1, y1 = max(0, int(b[0]) - 4), max(0, int(b[1]) - 4), min(w, int(b[2] + .999) + 4), min(h, int(b[3] + .999) + 4)
        return x0, y0, x1 - x0, y1 - y0

    rows = []
    for k, (w, h, used) in sorted(other.items(), key=lambda e: (FILES.index(e[0][0]), e[0][1])):
        f, b = FILES.index(k[0]), boxes.get(k, []); flags = (k in READY) + 2 * (k in TILED) + 16 * SQUARES.get(k, 0)
        if len(b) > 1:                       # a sheet: nothing but its sprites is ever shown
            for sf, pid, q in b:
                x, y, cw, ch = box(q, w, h); rows.append(("S", FILES.index(sf), pid, f, k[1], round(rate(k, cw, ch, (sf, pid)), 4), x, y, cw, ch))
            continue
        x = y = cw = ch = 0
        if len(b) == 1 and not used:
            x, y, cw, ch = box(b[0][2], w, h)
            if cw * ch > .9 * w * h:
                x = y = cw = ch = 0
        rows.append(("T", f, k[1], round(rate(k, cw or w, ch or h), 4), flags, x, y, cw, ch))
    with open(out, "w", newline="\n") as o:
        o.write("# numbers only, made by port/assets/picture_sizes.py; see there for the columns\n")
        for r in rows:
            o.write("\t".join(str(v) if not isinstance(v, float) else f"{v:g}" for v in r) + "\n")
    print(len(rows), "lines")


if __name__ == "__main__":
    main(*sys.argv[1:3])
