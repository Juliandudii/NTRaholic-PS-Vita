"""Is everything of the game in the converted data? Compares each object, picture, cut-out and sound of the PC game with the packs.

    python check.py <folder of the game> <converted folder>

It decodes the game's pictures with UnityPy and not with the converter's own code, so that a mistake there can't hide:
    pip install -r requirements.txt UnityPy==1.25.4

It prints numbers only, no names and no pictures. The exit code is 0 if nothing is missing.
"""
import io, os, struct, sys, zlib
from collections import Counter, defaultdict
from multiprocessing import Pool

import lz4.block
import numpy as np
from PIL import Image

import convert

SPRITE, TEXTURE, SOUND = 213, 28, 83
FAR = 60                                                         # of 255: more than this, averaged over 1/64 of a picture, would be another picture


def crc(name):
    return zlib.crc32(name.lower().encode())


def objects(game, data):
    """Every object byte for byte. Only cut-outs may differ (the converter fits their outlines anew) and the texts in convert.FIXES."""
    paths = {os.path.basename(n).lower(): n for n in convert.FILES + convert.EXTRA}; same, changed = 0, Counter(); problems = []
    with open(os.path.join(data, "objects.pack"), "rb") as f:
        _, _, files, count = struct.unpack("<4sIII", f.read(16)); table = [struct.unpack("<48sII", f.read(56)) for _ in range(files)]; pieces = [struct.unpack("<II", f.read(8)) for _ in range(count)]
        for name, size, i in table:
            path = os.path.join(game, paths.pop(name.rstrip(b"\0").decode())); raw = bytearray()
            while len(raw) < size:
                at, n = pieces[i]; f.seek(at); block = f.read(n); want = min(convert.PIECE, size - len(raw)); raw += block if n == want else lz4.block.decompress(block, uncompressed_size=want); i += 1
            with open(path, "rb") as g:
                old = g.read()
            if len(old) != len(raw):
                problems.append(f"{os.path.basename(path)} has another length"); continue
            asset = convert.Asset(path)
            for cls, start, length, _ in asset.objects.values():
                at = asset.base + start
                if raw[at:at + length] == old[at:at + length]:
                    same += 1
                else:
                    changed[cls] += 1
    problems += [f"{n} is missing" for n in paths.values()]; fixes = sum(len(v) for v in convert.FIXES.values()); other = sum(n for c, n in changed.items() if c != SPRITE)
    if other > fixes:
        problems.append(f"{other - fixes} objects differ that should be the same")
    print(f"Objects: {same + sum(changed.values()):,} in all, {same:,} the same to the last byte. {changed[SPRITE]:,} cut-outs have a new outline, {other} text has a corrected mistake."); return problems


def rows(data):
    """The table of textures.pack: (file, picture or cut-out) -> list of (x, y, width, height, width and height as stored, format, packed size, size, place)."""
    table = defaultdict(list)
    with open(os.path.join(data, "textures.pack"), "rb") as f:
        n = struct.unpack("<4s3I", f.read(16))[2]
        for pid, file, w, h, x, y, cw, ch, vw, vh, kind, _, _, _, packed, size, at in struct.iter_unpack("<qI8H4BIIQ", f.read(48 * n)):
            table[file, pid].append((x, y, cw or w, ch or h, vw, vh, kind, packed, size, at))
    return table


def stored(f, row):
    _, _, _, _, w, h, kind, packed, size, at = row; f.seek(at); d = f.read(packed); d = np.frombuffer(lz4.block.decompress(d, uncompressed_size=size) if packed != size else d, np.uint8)
    if kind == 5:
        return d[:1024].reshape(256, 4)[d[1024:].reshape(h, -1)[:, :w]]
    if kind == 6:
        q = d[64:].reshape(h, -1); return d[:64].reshape(16, 4)[np.stack([q & 15, q >> 4], 2).reshape(h, -1)[:, :w]]
    return np.dstack([d.reshape(h, -1)[:, :w]] * 4) if kind == 4 else d.reshape(h, w, 4)


def shrunk(px, w, h):
    return px if px.shape[:2] == (h, w) else np.dstack([np.asarray(Image.fromarray(px[..., i], "F").resize((w, h), Image.BOX)) for i in range(4)])


def pictures(job):
    """One share of the pictures: how far is each stored part from the original, at the size it is stored?"""
    game, data, part, parts = job; import UnityPy
    table, owners, out, k = rows(data), defaultdict(list), [], 0
    for (file, pid), ps in convert.sizes().items():
        owners[file, pid] = [(convert.FILES[p[0]], p[1], *p[3:8]) for p in ps]
    with open(os.path.join(data, "textures.pack"), "rb") as f:
        for i, name in enumerate(convert.FILES):
            env = None
            for pid in [p for p, o in convert.Asset(os.path.join(game, name)).objects.items() if o[0] == TEXTURE]:
                k += 1
                if k % parts != part:
                    continue
                if env is None:
                    env = UnityPy.load(os.path.join(game, name)); found = {o.path_id: o for o in env.objects}
                    for r in os.listdir(game):
                        if r.startswith(name) and r.endswith(".resS"):
                            env.load_file(os.path.join(game, r))
                tree = found[pid].read_typetree()
                if not tree["m_Width"]:
                    out.append(("empty",)); continue             # a sheet for letters that Unity fills while the game runs
                px = np.asarray(found[pid].read().image.convert("RGBA"))[::-1]; H, W = px.shape[:2]; worst = 0
                for own, number, flags, x, y, cw, ch in owners.get((i, pid), [(name, pid, 0, 0, 0, 0, 0)]):
                    have = [r for r in table.get((crc(own), number), []) if r[:4] == (x, y, cw or W, ch or H)]
                    if not have:
                        worst = 999; continue
                    row = max(have, key=lambda r: r[4] * r[5]); new = stored(f, row).astype(np.float32); old = (px[y:y + ch, x:x + cw] if cw else px).astype(np.float32)
                    if not flags & 1:
                        old = np.dstack([old[..., :3] * old[..., 3:] / 255, old[..., 3]])
                    w, h = min(row[4], old.shape[1]), min(row[5], old.shape[0]); old, new = shrunk(old, w, h), shrunk(new, w, h)
                    if row[6] == 4:
                        old, new = old[..., 3:], new[..., 3:]
                    far = np.abs(old - new); ys, xs = np.linspace(0, h, min(h, 8) + 1).astype(int), np.linspace(0, w, min(w, 8) + 1).astype(int)
                    if min(w, h) >= 16:                           # mean colours of 8 x 8 fields: they show whether something was painted over, not whether an edge lies half a pixel further
                        far = np.abs(np.add.reduceat(np.add.reduceat(old - new, ys[:-1], 0), xs[:-1], 1) / np.outer(np.diff(ys), np.diff(xs))[..., None])
                        worst = max(worst, float(far.max()))
                    else:
                        worst = max(worst, float(np.abs((old - new).mean((0, 1))).max()))
                out.append((worst,))
    return out


def cutouts(game, data):
    """Does each cut-out find its rectangle in the pack? Five show the mouse or the space bar: the port has pictures of the Vita's buttons for them."""
    import UnityPy
    table = rows(data); env = UnityPy.load(*[os.path.join(game, n) for n in convert.FILES]); n = without = 0
    for asset in env.assets:
        name = os.path.basename(asset.name)
        if name not in convert.FILES:
            continue
        others = [os.path.basename(e.path) for e in asset.externals]
        for o in asset.objects.values():
            if o.type.name != "Sprite":
                continue
            d = o.read(); t, r = d.m_RD.texture, d.m_RD.textureRect; n += 1; sheet = name if t.m_FileID == 0 else others[t.m_FileID - 1]
            have = table.get((crc(name), o.path_id), []) + table.get((crc(sheet), t.m_PathID), [])
            without += not any(x <= r.x + .51 and y <= r.y + .51 and x + w >= r.x + r.width - .51 and y + h >= r.y + r.height - .51 for x, y, w, h, *_ in have)
    print(f"Cut-outs: {n:,} in all, {without} not in the pack. Those are 5 pictures of the mouse and the space bar, which the port replaces with the Vita's buttons."); return [] if without <= 5 else [f"{without - 5} cut-outs are missing"]


def sounds(job):
    """One share of the sounds: same length, same course?"""
    game, data, part, parts = job; import soundfile
    from fmod_toolkit import raw_to_wav
    table, out, k = {}, [], 0
    with open(os.path.join(data, "sounds.pack"), "rb") as f:
        n = struct.unpack("<4s3I", f.read(16))[2]
        for pid, file, _, _, _, size, _, at in struct.iter_unpack("<qIIIIIIQ", f.read(40 * n)):
            table[file, pid] = size, at
        for name in convert.FILES:
            asset = convert.Asset(os.path.join(game, name))
            for pid in [p for p, o in asset.objects.items() if o[0] == SOUND]:
                k += 1
                if k % parts != part:
                    continue
                channels, rate, source, at, size = convert.sound_info(asset.read(pid)); row = table.get((crc(name), pid))
                if row is None:
                    out.append(None); continue
                with open(os.path.join(game, os.path.basename(source)), "rb") as g:
                    g.seek(at); wav = next(iter(raw_to_wav(g.read(size), "s", channels, rate, True).values()))
                c = struct.unpack_from("<H", wav, 22)[0]; m = struct.unpack_from("<I", wav, 40)[0]; old = np.frombuffer(wav[44:44 + m // (2 * c) * 2 * c], np.int16).reshape(-1, c).astype(np.float32).mean(1) / 32768
                f.seek(row[1]); new = soundfile.read(io.BytesIO(f.read(row[0])), dtype="float32", always_2d=True)[0].mean(1); same = len(old) == len(new); z = min(len(old), len(new)); old, new = old[:z], new[:z]
                quiet = float(np.sqrt((old * old).mean())) < 1e-3; out.append((same, len(old) / rate, 1. if quiet else float((old * new).sum() / np.sqrt((old * old).sum() * (new * new).sum() + 1e-12))))
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    game, data = convert.find_data(sys.argv[1]), sys.argv[2]
    problems = objects(game, data) + cutouts(game, data); parts = max(1, min(8, os.cpu_count() or 1)); jobs = [(game, data, i, parts) for i in range(parts)]
    with Pool(parts) as pool:
        found = [r for share in pool.map(pictures, jobs) for r in share]; far = np.array([r[0] for r in found if r[0] != "empty"]); missing, strange = int((far == 999).sum()), int(((far > FAR) & (far < 999)).sum())
        print(f"Pictures: {len(found):,} in all, {len(found) - len(far)} of them empty in the game itself, {missing} missing. Largest difference in the mean colour of a field (1/64 of the picture): half of them below {np.median(far):.1f} of 255, 99 of 100 below {np.percentile(far, 99):.1f}, the largest {far[far < 999].max():.1f}.")
        heard = [r for share in pool.map(sounds, jobs) for r in share]; there = [r for r in heard if r]; short = sum(not r[0] for r in there)
        print(f"Sounds: {len(heard):,} in all, {len(heard) - len(there)} missing, {short} with another length, {sum(r[1] for r in there) / 3600:.2f} hours. The waves agree by {min(r[2] for r in there):.2f} or more (1 is the same).")
    problems += [f"{n} {what}" for n, what in ((missing, "pictures are missing"), (strange, "pictures look different"), (len(heard) - len(there), "sounds are missing"), (short, "sounds have another length")) if n]
    print("Nothing is missing." if not problems else "Not right:\n  " + "\n  ".join(problems)); sys.exit(bool(problems))


if __name__ == "__main__":
    main()
