#!/usr/bin/env python3
"""Makes the PS Vita data folder of the NTRaholic port from your own copy of the PC game.

    pip install -r requirements.txt
    python convert.py "<folder of the game>"

On Windows you can also drop the game's folder on convert.bat, which does both steps.
Copy the resulting folder "ntraholic" to ux0:data/ on the console. The PC game is only read, never changed.
What it does: brings all pictures to the size the console shows them at (pictures.tsv) and to 256 colours each in
textures.pack, turns all sounds into Ogg Vorbis in sounds.pack, and packs the scene and asset files into objects.pack.
"""
import argparse, glob, hashlib, io, math, os, shutil, struct, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor, as_completed

import lz4.block
import numpy as np
import texture2ddecoder as t2d

import outlines
import pictures as pic
import walker

FILES = ["globalgamemanagers", "globalgamemanagers.assets", "resources.assets"] + [f"level{i}" for i in range(8)] + [f"sharedassets{i}.assets" for i in range(8)]
EXTRA = ["Resources/unity default resources", "Resources/unity_builtin_extra"]
# start of the SHA-256 of each data file of the game version whose program code is in the port
VERSION = dict(zip(FILES, """e877ea96b3544a8d fa2f0d945c538b80 10d7b1fe3c4e0e51 bc585d476af48b17 6fae5b23bf27b846 2f095841922555cc
    b2d0884a8df234f7 98f9ad4b4a245afd 450eecdb60ef9a50 364afa992df22591 3e370745806bf0f4 f4fc51592cec7ee1
    2c2661baa9ed4b33 9eaf47d564d0479c 0cd36707d7cfa963 0ac8d86b5b1b60fb 6be107bd34c0c145 582670d156a2608a
    f323a57695e41853""".split()))


# ---- Unity serialized files (format 22, Unity 2020.3)
class Asset:
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            head = f.read(48)
            if struct.unpack(">I", head[8:12])[0] != 22:
                sys.exit(f"{path}: this is not the game build the port was made for")
            meta, _, self.base = struct.unpack(">Iqq", head[20:40])
            self.meta = f.read(meta)
        p = self.meta.index(0) + 1 + 4 + 1
        n, = struct.unpack_from("<i", self.meta, p); p += 4
        self.types = []
        for _ in range(n):
            cls, _, script = struct.unpack_from("<iBh", self.meta, p); p += 7 + (16 if cls == 114 else 0) + 16
            self.types.append(cls)
        n, = struct.unpack_from("<i", self.meta, p); p += 4
        self.objects = {}
        for _ in range(n):
            p = (p + 48 + 3) // 4 * 4 - 48
            pid, start, size, t = struct.unpack_from("<qqIi", self.meta, p)
            self.objects[pid] = (self.types[t], start, size, 48 + p + 8)
            p += 24
        n, = struct.unpack_from("<i", self.meta, p); p += 4
        for _ in range(n):                                      # scripts
            p = (p + 4 + 48 + 3) // 4 * 4 - 48 + 8
        n, = struct.unpack_from("<i", self.meta, p); p += 4
        self.others = []                                        # other files whose objects are used here
        for _ in range(n):
            p = self.meta.index(0, p) + 1 + 20; e = self.meta.index(0, p); self.others.append(os.path.basename(self.meta[p:e].decode())); p = e + 1

    def read(self, pid, most=1 << 40):
        _, start, size, _ = self.objects[pid]
        with open(self.path, "rb") as f:
            f.seek(self.base + start)
            return f.read(min(size, most))


def text(d, p):
    n, = struct.unpack_from("<I", d, p)
    return d[p + 4:p + 4 + n], (p + 4 + n + 3) // 4 * 4


def texture_info(d):
    """Width, height, format, filter, (inline data) or (offset, size, file)."""
    _, p = text(d, 0)
    p += 4 + 4                                              # fallback format, two flags
    w, h, _, _, fmt, mips = struct.unpack_from("<iiIiii", d, p); p += 24
    p += 4 + 4 + 4 + 4                                      # four flags, streaming priority, image count, dimension
    filt, _, _, wu, wv, _ = struct.unpack_from("<iifiii", d, p); p += 24
    p += 4 + 4                                              # lightmap format, colour space
    n, = struct.unpack_from("<I", d, p); p += 4 + (n + 3) // 4 * 4     # platform blob
    n, = struct.unpack_from("<I", d, p); p += 4
    inline = d[p:p + n]; p += (n + 3) // 4 * 4
    off, size = struct.unpack_from("<QI", d, p); p += 12
    src, _ = text(d, p)
    return w, h, fmt, filt, wu, inline, off, size, src.decode()


# ---- pictures
def decode(raw, fmt, w, h):
    if fmt == 4:
        return np.frombuffer(raw[:w * h * 4], np.uint8).reshape(h, w, 4)
    if fmt == 3:
        return np.dstack([np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3), np.full((h, w), 255, np.uint8)])
    if fmt == 5:
        return np.frombuffer(raw[:w * h * 4], np.uint8).reshape(h, w, 4)[:, :, [1, 2, 3, 0]]
    f, block = {10: (t2d.decode_bc1, 8), 12: (t2d.decode_bc3, 16), 25: (t2d.decode_bc7, 16)}[fmt]
    px = np.frombuffer(f(bytes(raw[:max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * block]), w, h), np.uint8).reshape(h, w, 4)
    return px[:, :, [2, 1, 0, 3]]


def pixels(data, name, pid):
    """One picture of the game: width, height, wrap mode, alpha-only bytes or rows (from the bottom) of RGBA."""
    a = ASSETS.get(name) or ASSETS.setdefault(name, Asset(os.path.join(data, name)))
    w, h, fmt, _, wrap, inline, off, size, src = texture_info(a.read(pid))
    if not w or not h:
        return 0, 0, 0, None
    if src:
        with open(os.path.join(data, os.path.basename(src)), "rb") as f:
            f.seek(off); inline = f.read(size)
    return w, h, wrap, bytes(inline[:w * h]) if fmt == 1 else decode(inline, fmt, w, h)


LINE = .8, 1.2                                                  # the least width of dark lines in rooms and in figures, which should stand out


def convert(job):
    """Stores one picture, or the parts of a sheet; see port/assets/picture_sizes.py for the table with the sizes."""
    data, file, pid, parts, backgrounds = job
    if file < 0:
        return views(data)
    name = FILES[file]; w, h, wrap, px = pixels(data, name, pid); done = []
    if px is None:
        return done
    for x, y, cw, ch in backgrounds:
        px = px.copy(); px[y:y + ch, x:x + cw] = pic.fill(px[y:y + ch, x:x + cw])
    if isinstance(px, bytes):                                 # letters and other alpha-only pictures stay as they are
        return [(name, pid, w, h, 0, 0, 0, 0, w, h, pic.A8, 1, wrap, len(px), pack(px), 0)]
    whole = None
    for owner, number, rates, flags, x, y, cw, ch in parts or [(file, pid, [min(1 if max(w, h) <= 128 else .5, 1024 / max(w, h))], 0, 0, 0, 0, 0)]:
        part = px[y:y + ch, x:x + cw] if cw else px; plain = (lambda p: p) if flags & 1 else pic.premultiply
        around = plain(pic.surroundings(px, x, y, cw or w, ch or h)) if flags & 4 else None
        for level, (kind, vw, vh, out) in enumerate(pic.versions(plain(part), rates, flags >> 4 & 15, around, LINE[flags >> 3 & 1])):
            done.append((FILES[owner], number, w, h, x, y, cw, ch, vw, vh, kind, 1, wrap if flags & 2 else 1, len(out), pack(out), pic.solid(kind, out) << 7 | level))
    return done


ALIKE = (2, 1085), (2, 3151)                                    # pictures of the figure in the same rooms: the two views are stored in the same sizes


def views(data):
    """The two views of the player's figure which the game does not have; the numbers name the game's own pictures of the figure."""
    def of(pid):
        return pixels(data, "resources.assets", pid)[3][::-1]
    done, table = [], sizes()
    for number, px in enumerate((walker.front(of(1061), 412), walker.turned(of(3151), of(1085))), 1):
        h, w = px.shape[:2]; px = pic.premultiply(px[::-1])
        for level, (kind, vw, vh, out) in enumerate(pic.versions(px, table[ALIKE[number - 1]][0][2], around=pic.surroundings(px, 0, 0, w, h), line=LINE[1])):
            done.append(("walker", number, w, h, 0, 0, 0, 0, vw, vh, kind, 1, 1, len(out), pack(out), level))
    return done


def pack(out):
    return lz4.block.compress(out, mode="high_compression", compression=10, store_size=False)


# ---- The data files stay as they are, except for the outlines of the sprites (outlines.py) and this text correction: one line of
# a replay places a memory of the two (adult) spouses in another period than the story it repeats, "in university"; the replay now
# uses the story's own line, in all languages. Both changes keep the length, so nothing else in the files moves.
FIXES = {"resources.assets": [(b'"^replay_3_54","\\n"', b'"^story3_170" ,"\\n"')]}
PIECE = 16384                                                   # small, because most objects are read one by one
# objects.pack begins with the files the console needs first
FIRST = ["globalgamemanagers", "globalgamemanagers.assets", "level0", "sharedassets0.assets", "unity default resources", "unity_builtin_extra", "level2", "sharedassets2.assets", "resources.assets"]


def rates(pack):
    """Stored pixels per pixel of the game's picture, for all pictures of textures.pack; of several sizes the smallest."""
    if pack not in RATES:
        with open(pack, "rb") as f:
            n = struct.unpack("<4sIII", f.read(16))[2]; table = f.read(48 * n)
        RATES[pack] = {}
        for e in struct.iter_unpack("<qIHHHHHHHHBBBBIIQ", table):
            if e[6]:
                k = e[1], e[0]; RATES[pack][k] = min(RATES[pack].get(k, 99), e[8] / e[6])
    return RATES[pack]


RATES = {}


def new_outlines(job):
    """The changed parts of some sprites of a data file."""
    path, pids, pack = job; a = ASSETS.get(path) or ASSETS.setdefault(path, Asset(path)); known = rates(pack); done = []
    crc = lambda name: zlib.crc32(name.lower().encode())
    for pid in pids:
        def rate_of(texture):                                   # a sprite of a larger sheet can have a picture of its own
            f, number = texture; return known.get((crc(os.path.basename(path)), pid), known.get((crc(a.others[f - 1] if f else os.path.basename(path)), number)))
        r = outlines.moved(a.read(pid), rate_of)
        if r:
            done.append((a.base + a.objects[pid][1] + r[0], r[1]))
    return done


def pack_pieces(raw):
    done = []
    for i in range(0, len(raw), PIECE):
        d = raw[i:i + PIECE]; z = pack(d); done.append(z if len(z) < len(d) else d)
    return done


def objects(data, out, jobs):
    """All data files in one, in pieces that are packed one by one: the console keeps the whole pack in memory."""
    paths = {os.path.basename(n): os.path.join(data, n) for n in FILES + EXTRA}; files, pieces, body, t0 = [], [], [], time.time()
    with ProcessPoolExecutor(jobs) as pool:
        for k, name in enumerate(FIRST + [n for n in paths if n not in FIRST], 1):
            with open(paths[name], "rb") as f:
                raw = bytearray(f.read())
            for old, new in FIXES.get(name, []):
                at = raw.find(old)
                if at < 0 or raw.find(old, at + 1) >= 0 or len(old) != len(new):
                    sys.exit(f"{name}: the text to correct was not found; this seems to be another version of the game.")
                raw[at:at + len(old)] = new
            pids = [pid for pid, o in Asset(paths[name]).objects.items() if o[0] == 213]
            for done in pool.map(new_outlines, [(paths[name], pids[i:i + 32], os.path.join(out, "textures.pack")) for i in range(0, len(pids), 32)]):
                for at, b in done:
                    raw[at:at + len(b)] = b
            files.append((name.lower().encode(), len(raw), len(pieces)))
            for z in pool.map(pack_pieces, [bytes(raw[i:i + 128 * PIECE]) for i in range(0, len(raw), 128 * PIECE)]):
                pieces += [len(b) for b in z]; body += z
            print(f"\robjects {k}/{len(paths)}, {sum(pieces) / 1e6:.0f} MB, {time.time() - t0:.0f} s", end="", flush=True)
    print()
    at = 16 + 56 * len(files) + 8 * len(pieces)
    with open(os.path.join(out, "objects.pack"), "wb") as f:
        f.write(struct.pack("<4sIII", b"NTXO", 1, len(files), len(pieces)) + b"".join(struct.pack("<48sII", *x) for x in files))
        for n in pieces:
            f.write(struct.pack("<II", at, n)); at += n
        f.writelines(body)


# ---- sounds
def sound_info(d):
    """Channels, rate, offset, size and file of an AudioClip."""
    _, p = text(d, 0)
    _, ch, rate, _, _ = struct.unpack_from("<iiiif", d, p); p += 20
    p += 4 + 4 + 4                                          # two flags, sound number, three flags (padded)
    src, p = text(d, p)
    off, size = struct.unpack_from("<QQ", d, p)
    return ch, rate, src.decode(), off, size


def convert_sound(job):
    import soundfile
    from fmod_toolkit import raw_to_wav
    data, name, pid = job
    a = ASSETS.get(name) or ASSETS.setdefault(name, Asset(os.path.join(data, name)))
    ch, rate, src, off, size = sound_info(a.read(pid))
    if not src or not size:
        return None
    with open(os.path.join(data, os.path.basename(src)), "rb") as f:
        f.seek(off); raw = f.read(size)
    wav = next(iter(raw_to_wav(raw, "s", ch, rate, True).values()))
    ch, rate = struct.unpack_from("<HI", wav, 22)
    n, = struct.unpack_from("<I", wav, 40)
    pcm = np.frombuffer(wav[44:44 + n // (2 * ch) * 2 * ch], np.int16).reshape(-1, ch).astype(np.float32) / 32768
    if ch > 2:
        pcm, ch = pcm[:, :2], 2
    if ch == 2 and np.array_equal(pcm[:, 0], pcm[:, 1]):
        pcm, ch = pcm[:, :1], 1
    out = io.BytesIO()
    with soundfile.SoundFile(out, "w", samplerate=rate, channels=ch, format="OGG", subtype="VORBIS", compression_level=.7) as f:
        for i in range(0, len(pcm), 65536):                 # in pieces: the encoder can't take long blocks at once
            f.write(pcm[i:i + 65536])
    return name, pid, rate, len(pcm), ch, out.getvalue()


def sounds(data, out, jobs):
    todo = []
    for name in FILES:
        a = Asset(os.path.join(data, name))
        todo += [(data, name, pid) for pid, o in a.objects.items() if o[0] == 83]
    table, at, t0, body = [], 0, time.time(), os.path.join(out, "sounds.tmp")
    with open(body, "wb") as f, ProcessPoolExecutor(jobs) as pool:
        for i, r in enumerate(pool.map(convert_sound, todo, chunksize=2), 1):
            if r:
                name, pid, rate, n, ch, ogg = r
                table.append((zlib.crc32(name.lower().encode()), pid, rate, n, ch, len(ogg), at)); f.write(ogg); at += len(ogg)
            if i % 50 == 0 or i == len(todo):
                print(f"\rsounds {i}/{len(todo)}, {at / 1e6:.0f} MB, {time.time() - t0:.0f} s", end="", flush=True)
    print()
    table.sort()
    with open(os.path.join(out, "sounds.pack"), "wb") as f:
        start = 16 + 40 * len(table)
        f.write(struct.pack("<4sIII", b"NTXS", 1, len(table), start))
        for crc, pid, rate, n, ch, size, o in table:
            f.write(struct.pack("<qIIIIIIQ", pid, crc, rate, n, ch, size, 0, start + o))
        with open(body, "rb") as b:
            shutil.copyfileobj(b, f, 1 << 22)
    os.remove(body)


ASSETS = {}


def sizes():
    """The table of the picture sizes: picture -> list of (file, number, scales, flags, x, y, width, height) to store."""
    table = {}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures.tsv")) as f:
        for line in f:
            c = line.split()
            if c[0] == "T":
                table[int(c[1]), int(c[2])] = [(int(c[1]), int(c[2]), [float(v) for v in c[3].split(",")], int(c[4]), *map(int, c[5:9]))]
            elif c[0] == "S":
                table.setdefault((int(c[3]), int(c[4])), []).append((int(c[1]), int(c[2]), [float(v) for v in c[5].split(",")], int(c[10]), *map(int, c[6:10])))
    return table


def backgrounds():
    """The painted backgrounds in the sheets of the figures that have see-through spots: picture -> list of (x, y, width, height)."""
    table = {}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures.tsv")) as f:
        for line in f:
            if line[0] == "B":
                file, pid, *box = map(int, line.split()[1:]); table.setdefault((file, pid), []).append(box)
    return table


SMALL = 50000                                                   # pictures up to this packed size


def importance():
    """The order of the pictures in the pack. The console keeps as much from the beginning of the pack in its memory as fits: first what the test runs showed (first.tsv), then the other small pictures, then the rest."""
    first = {}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "first.tsv"), encoding="utf-8") as f:
        for line in f:
            if line[0] != "#":
                name, pid, level = line.split("\t"); first[zlib.crc32(name.lower().encode()), int(pid), int(level)] = len(first)
    return lambda row: (first.get((row[0], row[1], row[2] & 15), len(first)), row[14] > SMALL)


def textures(data, out, jobs):
    table, back, todo = sizes(), backgrounds(), [((1 << 40), (data, -1, 0, None, []))]
    for file, name in enumerate(FILES):
        a = Asset(os.path.join(data, name))
        for pid, o in a.objects.items():
            if o[0] == 28:
                d = a.read(pid, 400); w, h = struct.unpack_from("<ii", d, text(d, 0)[1] + 8); parts = table.get((file, pid))
                work = sum((cw * ch or w * h) * sum(r * r for r in rates) for _, _, rates, _, _, _, cw, ch in parts or [])
                todo.append((work, (data, file, pid, parts, back.get((file, pid), []))))
    todo.sort(key=lambda j: -j[0])                              # the longest first, so that nothing is left waiting for one at the end
    rows, at, t0, body = [], 0, time.time(), os.path.join(out, "textures.tmp")
    with open(body, "wb") as f, ProcessPoolExecutor(jobs) as pool:
        for i, job in enumerate(as_completed([pool.submit(convert, j) for _, j in todo]), 1):
            for name, pid, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, n, z, solid in job.result():
                rows.append((zlib.crc32(name.lower().encode()), pid, solid, w, h, x, y, cw, ch, vw, vh, kind, smooth, wrap, len(z), n, at)); f.write(z); at += len(z)
            if i % 10 == 0 or i == len(todo):
                print(f"\rpictures {i}/{len(todo)}, {at / 1e6:.0f} MB, {time.time() - t0:.0f} s", end="", flush=True)
    print()
    rows.sort(key=lambda r: (r[0], r[1], r[2] & 15)); rank = importance(); order = sorted(range(len(rows)), key=lambda i: (rank(rows[i]), i)); at = 0; old = [r[16] for r in rows]
    for i in order:
        rows[i] = rows[i][:16] + (at,); at += rows[i][14]

    def blocks(b):
        for i in order:
            b.seek(old[i]); yield b.read(rows[i][14])
    with open(body, "rb") as b:
        pic.write_pack(os.path.join(out, "textures.pack"), rows, blocks(b))
    os.remove(body)


def find_data(path):
    """The game's Ntraholic_Data folder: path itself, or somewhere in or next to it."""
    for pattern in (".", "*_Data", "*/*_Data", "*/*/*_Data"):
        for d in sorted(glob.glob(os.path.join(glob.escape(path.rstrip('"')), pattern))):
            if os.path.exists(os.path.join(d, "globalgamemanagers")) and os.path.exists(os.path.join(d, "level7")):
                return os.path.normpath(d)
    sys.exit(f"The game's data was not found in: {path}\nPlease give the folder that holds Ntraholic.exe and Ntraholic_Data.")


def check_version(data, force):
    other = []
    for name in FILES:
        with open(os.path.join(data, name), "rb") as f:
            h = hashlib.sha256()
            while b := f.read(1 << 22):
                h.update(b)
        if not h.hexdigest().startswith(VERSION[name]):
            other.append(name)
    if other:
        print("This is another version of the game than the one the port was made for. Different:", ", ".join(other))
        if not force:
            sys.exit("Its data would not fit the program on the console. BUILDING.md explains how to build the port for your version;\nafter that, start the converter with --force.")


def write_list(out):
    """files.txt: size and name of every file, so that the app can tell when some didn't make it to the memory card."""
    with open(os.path.join(out, "files.txt"), "w", newline="\n") as f:
        for n in ("objects.pack", "textures.pack", "sounds.pack"):
            if os.path.exists(os.path.join(out, n)):
                f.write(f"{os.path.getsize(os.path.join(out, n))} {n}\n")


def main():
    cpus = os.cpu_count() or 2
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game", help="folder of the PC game"); ap.add_argument("out", nargs="?", default="ntraholic", help='new folder for the converted data (default: "ntraholic")')
    ap.add_argument("--jobs", type=int, default=max(1, min(8, cpus)), help="how many files to work on at the same time")
    ap.add_argument("--force", action="store_true", help="convert another version of the game, too")
    ap.add_argument("--skip-textures", action="store_true"); ap.add_argument("--skip-sound", action="store_true")
    o = ap.parse_args()
    data = find_data(o.game); print("game data:", data)
    check_version(data, o.force)
    os.makedirs(o.out, exist_ok=True)
    if not o.skip_textures:
        textures(data, o.out, o.jobs)
    objects(data, o.out, o.jobs)
    if not o.skip_sound:
        sounds(data, o.out, o.jobs)
    write_list(o.out)
    if any(os.path.exists(os.path.join(o.out, os.path.basename(n))) for n in FILES + EXTRA):
        print("This folder still has files from an earlier version of the converter (level..., ....assets, unity..., globalgamemanagers...).\nThe port doesn't need them any more; everything is in the three .pack files.")
    print("Done. Copy this folder to ux0:data/ on the console:", os.path.abspath(o.out))


if __name__ == "__main__":
    main()
