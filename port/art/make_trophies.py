"""Makes the console's own trophies out of the 36 the game has on its phone: the pack TROPHY.TRP that lies in the VPK.
    python make_trophies.py [out folder for the single pictures]
Names, texts, goals and ranks come from the table in engine/life.cpp, the pictures from goods.py, so both cabinets always agree.
A Vita accepts such a pack from homebrew only with the plugin NoTrpDrm; the port works the same without it.

The pack (version 2 of the format, everything big-endian): a head of 64 bytes with the SHA-1 of the whole file, a list with 64 bytes
for each file inside, then the files, each on a multiple of 16. TROPCONF.SFM lists the trophies, TROP.SFM names them, ICON0.PNG is
the picture of the set (320 x 176), TROP000.PNG ... are the trophies (240 x 240). The pictures have 256 colours at most. The
signatures are left empty: only the makers of the console could write them, and the plugin doesn't ask for them."""
import hashlib, os, re, struct, sys, zlib
from xml.sax.saxutils import escape
import numpy as np
from PIL import Image
from sprite import *
from solid import View, bent, calm, flat, without, RIGHT
from tabletop import board, grain, BOARD
from cat import paint
from goods import BADGES, BRONZE, SILVER, one

HERE = os.path.dirname(os.path.abspath(__file__)); ID = "NTRA00001_00"; OUT = os.path.join(HERE, "..", "vita", "sce_sys", "trophy", ID, "TROPHY.TRP")
PLATIN = [rgb(c) for c in ("f4faff", "cddcf0", "93a7cc", "55658e")]; SILVER4, BRONZE4 = [*SILVER[:3], STEEL[3]], [*BRONZE[:3], RED[3]]; RANK = {"B": BRONZE4, "S": SILVER4, "G": GOLD, "P": PLATIN}; WORTH = {"B": 15, "S": 30, "G": 90, "P": 0}


def table():
    s = open(os.path.join(HERE, "..", "engine", "life.cpp"), encoding="utf8").read(); s = s[s.index("static const Trophy TR[] = {"):]; s = s[:s.index("};")]
    return [(i, n, t, "BSG"[int(r)]) for i, n, t, r in re.findall(r'\{"(\w+)", "([^"]+)", "([^"]+)", "\w+", \d+, (\d)\}', s)]


# ---- a cup as it stands in the game's rooms: turned from one piece, two handles, a heart
def lathe(profile, z=0):
    """A round body; profile: (height, radius) from below."""
    h, r = np.array(profile, float).T
    return lambda p: np.maximum((np.hypot(p[..., 0], p[..., 1]) - np.interp(p[..., 2] - z, h, r)) * .6, np.maximum(h[0] - (p[..., 2] - z), (p[..., 2] - z) - h[-1]))


def trophy_cup(s, at, metal, k=1.0, heart=True):
    """Its foot stands around the pixel `at`; k: its size, 1 is 24 cm high."""
    u = lambda *q: [(a * k, b * k) for a, b in q]; way = lambda *q: [(x * k * RIGHT[0], x * k * RIGHT[1], z * k, r * k) for x, z, r in q]
    foot = lathe(u((0, 5.6), (2.6, 5.6), (3.4, 4.7), (4, 4.7))); stem = lathe(u((4, 3.7), (5, 3.2), (6.2, 1.2), (7.2, 1.2), (8, 2), (8.8, 1.2), (9.8, 1.4)))
    bowl = without(lathe(u((9.6, 1.6), (10.6, 3.6), (12.4, 5.2), (15, 6), (19, 6.3), (23.2, 6.7), (24, 7.1))), lathe(u((13, .1), (14, 3.6), (16, 5), (20, 5.5), (24.5, 6.1))))
    grips = [bent(way((q * 6, 21.6, .85), (q * 9.6, 22, .8), (q * 10.6, 19, .75), (q * 8.6, 15, .75), (q * 5.2, 13.2, .8)), 30) for q in (-1, 1)]
    v = View(s.w, s.h, at, [bowl, stem, foot, *grips]); x, y, z = np.moveaxis(v.p, -1, 0); side = (x + y) * .5 ** .5; r = np.hypot(x, y)
    def shine(v, m):
        inner = m & (r < np.interp(z / k, (13, 24), (5.4, 6.5)) * k) & (z > 13 * k) & ((v.n[..., 0] * x + v.n[..., 1] * y) < 0); return [(m, metal[1], metal[2]), (calm(m & (np.abs(side + 3.3 * k) < 1.0 * k) & (z < 22 * k), m, 1), metal[0], metal[1]), (m & (z > 23 * k), metal[0], metal[1]), (inner, metal[2], metal[3])]
    plain = lambda v, m: [(m, metal[1], metal[2])]; wood = lambda v, m: [(m, WOOD[3], WOOD[4]), (m & (z > 3.3 * k), WOOD[2], WOOD[3])]
    paint(s, v, [shine, plain, wood, plain, plain], line=PEN, jump=1.2 * k)
    if heart: a, b = side / (3.0 * k), (z - 17.6 * k) / (3.0 * k); front = v.hit & (v.part == 0) & (x - y > 0) & (r > np.interp(z / k, (13, 15, 19, 24), (4.9, 5.5, 5.8, 6.3)) * k); h = front & ((a * a + b * b - 1) ** 3 - a * a * b ** 3 < 0); s.fill(h, RED[1]); s.fill(h & (a < -.25) & (b > .25), RED[0])


def shade_under(s, at, r):
    x, y = at; s.fill(s.oval(x + r * .9, y + r * .45, r * 2.6, r * 1.3), BOARD[2])


def banner():
    """The set's picture, 160 x 88 units: three cups on the wooden board at the wall of the room."""
    s = board(160, 88, -20, 47, 13, (126,), ((96, 132), (146, 158))); grain(s, ((8, 40, 14), (52, 84, 9), (120, 150, 22), (22, 48, 44), (92, 118, 52), (134, 156, 40)), -20)
    for q, metal, k in ((-1, SILVER4, .62), (0, GOLD, .8), (1, BRONZE4, .54)): d = flat((q * 18.5, 0, 0)); at = (82 + d[0], 61 + d[1]); shade_under(s, at, 6 * k); trophy_cup(s, at, metal, k)
    return s


# ---- the plates: the picture from the phone's cabinet on a plate with an edge of its metal
def plate(motif, metal):
    s = Sheet(120, 120, PEN); all_ = s.rect(0, 0, 120, 120); s.fill(all_, PEN); s.fill(s.rect(1, 1, 118, 118), metal[2]); s.fill(s.rect(1, 1, 117, 117), metal[1]); s.fill(s.rect(1, 1, 117, 1), metal[0]); s.fill(s.rect(1, 1, 1, 117), metal[0])
    s.fill(s.rect(6, 6, 108, 108), PEN); s.fill(s.rect(7, 7, 106, 106), WHITE[1]); s.fill(s.oval(60, 60, 49, 49), WHITE[0])
    for x in (3.5, 116.5):                                                                # a rivet in every corner
        for y in (3.5, 116.5): s.fill(s.oval(x, y, 1.2, 1.2), metal[3])
    p = s.image().convert("RGBA"); m = motif.image().convert("RGBA"); b = m.getbbox(); m = m.crop(b); p.paste(m, ((120 - m.width) // 2, (120 - m.height) // 2), m); return p


def png(p):
    """Every unit two pixels wide; always 8 bits a pixel with a palette, because the console refuses packs with other pictures."""
    a = np.asarray(p.convert("RGB")).repeat(2, 0).repeat(2, 1); inks, at = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True); assert len(inks) <= 256; h, w = a.shape[:2]; rows = at.reshape(h, w).astype(np.uint8)
    part = lambda kind, d: struct.pack(">I", len(d)) + kind + d + struct.pack(">I", zlib.crc32(kind + d))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)) + part(b"PLTE", inks.astype(np.uint8).tobytes()) + part(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in rows), 9)) + part(b"IEND", b"")


def platin():
    s = Sheet(120, 120, PEN); trophy_cup(s, (60, 95), PLATIN, 1.26); return s


def texts(names, all_):
    o = f"<!--Sce-Np-Trophy-Signature: {'4c39b98c01'.ljust(320, '0')}-->\n<trophyconf version=\"1.1\" platform=\"psp2\" policy=\"large\">\n <npcommid>{ID}</npcommid>\n <trophyset-version>01.00</trophyset-version>\n <parental-level license-area=\"default\">0</parental-level>\n"
    if names: o += " <title-name>Ntraholic</title-name>\n <title-detail>The trophies of the PS Vita port. They stay on this console.</title-detail>\n"
    for i, (_, n, t, r) in enumerate(all_):
        a = f' <trophy id="{i:03d}" hidden="no" ttype="{r}" pid="{"-1" if r == "P" else "000"}"'; o += a + (f">\n  <name>{escape(n)}</name>\n  <detail>{escape(t)}</detail>\n </trophy>\n" if names else "/>\n")
    return (o + "</trophyconf>\n").encode("utf8")


def pack(files):
    at = 64 + 64 * len(files); head, body = b"", b""
    for name, d in files: head += struct.pack(">32sQQI12x", name.encode(), at + len(body), len(d), 0); body += d + bytes(-len(d) % 16)
    top = lambda sha: struct.pack(">IIQIII20s16x", 0xDCA24D00, 2, at + len(body), len(files), 64, 0, sha); return top(hashlib.sha1(top(bytes(20)) + head + body).digest()) + head + body


def main():
    won = table(); assert len(won) == 36, len(won); all_ = [("all", "The whole cabinet", "Win all other trophies.", "P"), *won]; sum_ = sum(WORTH[r] for *_, r in all_); assert 950 <= sum_ <= 1050, sum_  # what a full set is worth on this console
    files = [("TROPCONF.SFM", texts(False, all_)), ("TROP.SFM", texts(True, all_)), ("ICON0.PNG", png(banner().image()))]
    for i, (key, _, _, r) in enumerate(all_): files.append((f"TROP{i:03d}.PNG", png(plate(platin() if r == "P" else one(BADGES[key], 2.0), RANK[r]))))
    d = pack(files); os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, "wb").write(d)
    if len(sys.argv) > 1:
        os.makedirs(sys.argv[1], exist_ok=True)
        for name, b in files: open(os.path.join(sys.argv[1], name), "wb").write(b)
    print(f"TROPHY.TRP: {len(files)} files, {len(d) >> 10} KB; {len(won)} trophies worth {sum_} points and platinum")


if __name__ == "__main__": main()
