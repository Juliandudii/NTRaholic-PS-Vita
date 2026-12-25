#!/usr/bin/env python3
"""Writes converter/pictures.tsv: how large every picture is stored, so that all of them are equally sharp on the console.

    python picture_sizes.py <folder with measurements> <converter/pictures.tsv>

The measurements come from the test program (see BUILDING.md): runs/*.tsv, written while playing with DENS=<file>, tell how
many pixels of a picture lay under one pixel of the screen; close/*.tsv tell the same for whole stories and
menus with everything as the player sees it, also for the views that are closer than usual; scenes/*.tsv (command "denstat") hold it for everything a scene contains, hidden things included;
boxes.tsv (command "boxes") lists the part of its picture that every sprite uses; world/*.tsv (also from "denstat") tell the same
as scenes/*.tsv for everything whose size changes when the player moves the view closer or away, and which object shows it.

Lines of the table: T, file, picture, scales, flags, x, y, width, height   a picture; x y width height: the part to keep, 0: all
                    S, file, sprite, file, picture, scales, x, y, width, height, flags   one sprite cut out of a sheet of several
                    B, file, picture, x, y, width, height   a painted background inside the sheet of a figure: its few see-through
                    spots are filled with its own colour, so that nothing behind it has to be drawn. Rows count from the bottom
A scale is the stored size divided by the original one; what the player can look at from different distances has several, the
largest first. Flags: 1 already multiplied by its alpha, 2 drawn beyond its edges, 4 a flat drawing that is redrawn from its
outlines, 8 a figure (its lines stay stronger in the smaller sizes), 16 n: the picture consists of squares of n x n pixels.
"""
import collections, glob, os, re, sys, zlib

FILES = ["globalgamemanagers", "globalgamemanagers.assets", "resources.assets"] + [f"level{i}" for i in range(8)] + [f"sharedassets{i}.assets" for i in range(8)]
SHARP = 1.2                                   # stored pixels per pixel of the screen
READY = {("resources.assets", 197), ("resources.assets", 696)}      # sheets of animations that are multiplied already
TILED = set()
BACKGROUNDS = [(356, 17, 463, 882, 1568), (1552, 16, 1392, 773, 640), (1689, 54, 4791, 1882, 3347), (1730, 446, 1332, 395, 703),
               (1987, 1166, 1511, 687, 396), (1987, 127, 126, 1246, 745)]      # in resources.assets: picture, x, y, width, height
# Pictures that the port's own pages show larger or smaller than the game did, or that the game shows in two very different sizes; measured on those pages.
OWN = {("resources.assets", k): v for k, v in {
    618: 2.5, 691: 2.5, 1708: 2.5, 2529: 2.5,                  # the rider
    89: .8, 3320: 1.6, 373: .9, 1236: .9,                      # the small phone, the phone's wallpaper, the faces of the planner
    1323: .21, 3341: .21, 441: .21, 651: 1.1, 796: 1.1, 2594: 1.1,      # cards, the hot spring's plate
    1031: .52, 2090: .51, 533: .61, 184: .56, 2354: .5,        # signs for the time of day, a picture of the help book
    1104: 1.2, 1694: 1., 570: 1., 1688: .6}.items()}           # a bench, two soft shadows, the ride's other city
OWN[("sharedassets0.assets", 101)] = .2                        # the name of the game
FAR = {"nightmarket": 9, "home scene_ryunosuke": 18, "balcony": 18, "hot_spring": 18}      # half the height of the farthest view of a place; the first one is measured
CLOSE = 2.2                                   # half the height of a close view in which the figures are still sharp
# What is redrawn from its outlines: the rooms, houses and streets with everything in them, and the people who only stand or sit there.
ROOMS = re.compile(r"^/sprite/out_buildings/(road|night|midnight)\b|^/sprite/izakaya/(environment|sitdown|exit_izakaya)|^/sprite/real_sprite/(home|chiho_home|arrows)/|"
                   r"^/sprite/story_sprite/balcony_for_story/furnitures|^/sprites/furnitures|^/Sprite/background/(pixel_background_(MC|neighbour)|onsen1\+2)/")
PEOPLE = re.compile(r"/ppl/(night|midnight)/normal/(ryunosuke|two_guys|passengers/p[12356]\b)|/izakaya/ppl/(izakaya_ppl\d|client|ryunosuke|shota_sit|chiho_sit)|/idle_ppl/(chiho_in_dress|ryunosuke_idle|balcony_ryunosuke)|"
                    r"/idle_ppl_wait/ryunosuke_idle|/before_start/n1|/idle/corridor_mc/|/idle/corridor_neighbour/(male_couple|female_couple|female_shy|female_side|mohawk|chiho_mohwak|shota_mohawk)|/idle/ryunosuke_room/|/idle/chiho_room/\w+_embarrassed")
AT_HOME = {190, 282, 303, 470, 551, 662, 663, 895, 1014, 1163, 1206, 1364, 1439, 1445, 1677, 1706, 2065, 2279, 2526, 2612, 2668, 2761, 2875, 2950, 2964, 3240}  # the neighbours in their rooms (resources.assets)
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
    views = collections.defaultdict(list)                      # per picture: original pixels under one of the screen, how much farther the view can go, what shows it
    for p in sorted(glob.glob(os.path.join(folder, "world", "*.tsv"))):
        for line in open(p, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if c[0] == "camera":
                first = float(c[2])
            elif int(c[1]) in name:
                views[name[int(c[1])], int(c[2])].append((float(c[4]), float(c[5]), FAR[c[3]] / first, first / CLOSE, c[8]))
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

    def rates(k, w, h, flags, spr=None):
        """The scales in which it is stored, and its flags."""
        top = rate(k, w, h, spr); v = views.get(spr or k)
        if not v:
            return [top], flags
        near = min(e[0] for e in v); usual = SHARP / near; most = max(e[1] * e[2] for e in v); model = all(e[4].startswith("model") for e in v); who = [e[4] for e in v]
        person, room = k not in OWN and (all(PEOPLE.search(n) for n in who) or (spr or k)[0] == "resources.assets" and (spr or k)[1] in AT_HOME), k not in OWN and all(ROOMS.search(n) for n in who)
        if person or room:                                     # redrawn it can be as large as it takes: sharp also when the view is close
            flags |= 12 if person else 4; top = max(top, min(max(SHARP * e[3] / e[0] for e in v) if person else 1.35 * usual, 3., 2048 / max(w, h) if person else 3., ((1.6e6 if person else 6e6) / (w * h)) ** .5))
        out = [top]; step = 1.7 if model else 1.5
        if top > 1.3 * usual:
            out.append(usual)
        while out[-1] * most > 1.6 and len(out) < 6 and max(w, h) * out[-1] / step >= 12 and w * h * (out[-1] / step) ** 2 >= 60:
            out.append(out[-1] / step)
        return out, flags

    rows, scales = [], lambda v: ",".join(f"{r:.4g}" for r in v)
    for k, (w, h, used) in sorted(other.items(), key=lambda e: (FILES.index(e[0][0]), e[0][1])):
        f, b = FILES.index(k[0]), boxes.get(k, []); flags = (k in READY) + 2 * (k in TILED) + 16 * SQUARES.get(k, 0)
        if len(b) > 1:                       # a sheet: nothing but its sprites is ever shown
            for sf, pid, q in b:
                x, y, cw, ch = box(q, w, h); r, fl = rates(k, cw, ch, 0, (sf, pid)); rows.append(("S", FILES.index(sf), pid, f, k[1], scales(r), x, y, cw, ch, fl))
            continue
        x = y = cw = ch = 0
        if len(b) == 1 and not used:
            x, y, cw, ch = box(b[0][2], w, h)
            if cw * ch > .9 * w * h:
                x = y = cw = ch = 0
        r, flags = rates(k, cw or w, ch or h, flags); rows.append(("T", f, k[1], scales(r), flags, x, y, cw, ch))
    with open(out, "w", newline="\n") as o:
        o.write("# numbers only, made by port/assets/picture_sizes.py; see there for the columns\n")
        for r in rows:
            o.write("\t".join(map(str, r)) + "\n")
        for r in BACKGROUNDS:
            o.write("\t".join(map(str, ("B", FILES.index("resources.assets")) + r)) + "\n")
    print(len(rows) + len(BACKGROUNDS), "lines")


if __name__ == "__main__":
    main(*sys.argv[1:3])
