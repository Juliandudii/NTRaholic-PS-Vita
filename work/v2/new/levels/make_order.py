"""Which pictures a scene, a story or a replay shows, in order: tailor/order.bin for engine/tex.cpp.

make_order.py <folder with the lists> <converted textures.pack>
The lists come from runs of the test program with ORDER=<file> (port/host): a line per picture that turned up ("<number in the pack> <frame>")
and one for every scene, story and replay that began ("place <number of the name> <name>"). Only numbers of pictures are stored."""
import collections, glob, os, struct, sys, zlib

AGAIN = 40e6                                                    # a picture is listed again when that many bytes of others came after it


def main(lists, pack):
    with open(pack, "rb") as f:
        _, _, n, _ = struct.unpack("<4sIII", f.read(16)); table = [struct.unpack("<qIHHHHHHHHBBBBIIQ", f.read(48)) for _ in range(n)]
    size = [e[15] for e in table]; check = 0
    for e in table:
        check = (check * 31 + (e[0] & 0xffffffff) + e[1]) & 0xffffffff
    runs, scenes, names = collections.defaultdict(list), collections.defaultdict(collections.Counter), {}
    for path in sorted(glob.glob(os.path.join(lists, "*.ord"))):
        here, scene = None, ""
        for line in open(path, encoding="utf-8"):
            if line.startswith("place"):
                _, key, name = line.rstrip("\n").split(" ", 2); names[key] = name; here = (key, [], set())
                if name.startswith("scene "):
                    here[2].add(-1); scene = name[6:]
                else:
                    runs[name].append((scene, here[1]))
            elif here:
                i = int(line.split()[0])
                if i >= n:
                    continue
                if -1 not in here[2]:
                    here[1].append(i)
                elif i not in here[2]:
                    here[2].add(i); scenes[here[0]][i] += 1
    places = {}

    def once(run):
        out, at, done = [], {}, 0
        for i in run:
            if i not in at or done - at[i] > AGAIN:
                out.append(i); at[i] = done; done += size[i]
        return out
    for name, all_ in runs.items():                             # a story can look different in another scene: "<name>@<scene>"
        usual = max((r for _, r in all_), key=lambda r: len(set(r))); variants = {}
        for scene, r in all_:
            if len(set(r)) > len(set(variants.get(scene, []))):
                variants[scene] = r
        lists_ = [(name, usual)] + [(f"{name}@{s}", r) for s, r in variants.items() if sum(size[i] for i in set(r) - set(usual)) > 5e5]
        for n_, r in lists_:
            key = "%08x" % zlib.crc32(n_.encode()); names[key] = n_; places[key] = once(r)
    for key, c in scenes.items():
        places[key] = [i for i, k in c.most_common()]
    flat, head = [], b""
    for key in sorted(places):
        head += struct.pack("<III", int(key, 16), len(flat), len(places[key])); flat += places[key]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tailor", "order.bin"), "wb") as f:
        f.write(struct.pack("<4sIIIII", b"NTXN", 2, n, check, len(places), len(flat)) + head + struct.pack("<%dH" % len(flat), *flat))
    big = sorted(((sum(size[i] for i in v) / 1e6, len(v), names[k]) for k, v in places.items()), reverse=True)
    print(f"{len(places)} places, {len(flat)} entries; the largest: " + ", ".join(f"{t} {m:.0f} MB in {k}" for m, k, t in big[:12]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
