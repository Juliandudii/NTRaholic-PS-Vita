"""Which pictures a scene, a story or a replay shows, in order: tailor/order.bin for engine/tex.cpp. And which pictures belong to the beginning of the pack: ../converter/first.tsv.

make_order.py <folder with the lists> <converted textures.pack>
The lists (*.ord; story_* and replay_* are runs of one story as a whole) come from the test program with ORDER=<file> (port/host): a line per picture that turned up ("<number in the pack> <frame>"),
one for every scene, story and replay that began ("place <number of the name> <name>") or ended ("over"), and one for every text of a story ("line <its checksum>").
Several runs of a story with other answers are put together. Only numbers of pictures are stored.
The console keeps the first part of the pack in its main memory, as much as fits. There lies first what the runs showed soonest after a place or a story began."""
import collections, glob, os, struct, sys, zlib

FILES = ["globalgamemanagers", "globalgamemanagers.assets", "resources.assets", *(f"level{i}" for i in range(8)), *(f"sharedassets{i}.assets" for i in range(8)), "walker"]
HERE = os.path.dirname(os.path.abspath(__file__))
OWN = 0xF000
AGAIN = 40e6                                                    # a picture is listed again when that many bytes of others came after it
AFTER = 120                                                     # so many frames after a story's end belong to its list too: what stands in the room then has to be ready


def main(lists, pack):
    with open(pack, "rb") as f:
        _, _, n, _ = struct.unpack("<4sIII", f.read(16)); table = [struct.unpack("<qIHHHHHHHHBBBBIIQ", f.read(48)) for _ in range(n)]
    size = dict(enumerate(e[15] for e in table)); check = 0
    with open(os.path.join(HERE, "..", "tailor", "port.pack"), "rb") as f:  # the port's own pictures have numbers from OWN on; the test program counts them behind the game's, without the ones for consoles that confirm with the circle
        _, _, k, _ = struct.unpack("<4sIII", f.read(16)); own = [struct.unpack("<qIHHHHHHHHBBBBIIQ", f.read(48)) for _ in range(k)]
    here_ = [OWN + i for i, e in enumerate(own) if e[13] in (0, 1)]; size.update((OWN + i, e[15]) for i, e in enumerate(own))
    for e in table:
        check = (check * 31 + (e[0] & 0xffffffff) + e[1]) & 0xffffffff
    runs, scenes, names = collections.defaultdict(list), collections.defaultdict(collections.Counter), {}; soon = {}; visits, at_once, since = collections.Counter(), collections.defaultdict(set), None
    for path in sorted(glob.glob(os.path.join(lists, "*.ord"))):
        whole = os.path.basename(path).startswith(("story_", "replay_"))  # runs of one story from its beginning to its end; the others only tell about the places
        here, place, scene, before, new = None, None, "", 0, set()           # before: packed bytes that this place or story has already shown
        ended = until = None                                    # the story that has just ended, and the frame up to which it still counts
        for line in open(path, encoding="utf-8"):
            if line.startswith("place"):
                _, key, name = line.rstrip("\n").split(" ", 2); names[key] = name; here = (key, [], set()); before, new = 0, set()
                if name.startswith("scene "):
                    here[2].add(-1); scene = name[6:]; place = here; visits[key] += 1
                elif name == "phone":                           # it lies over a place. What it shows at once has to be ready before it is taken out
                    here[2].add(-1); since = None
                elif whole:
                    runs[name].append((scene, here[1]))
            elif line.startswith("over"):                       # the story has ended, the place goes on
                if whole and here and -1 not in here[2]:
                    ended, until = here, None
                here = place
            elif line.startswith("line"):
                if here and -1 not in here[2]:
                    here[1].append(line.split()[1])
            elif here:
                i, frame = map(int, line.split())
                if i >= n:
                    i = here_[i - n]
                elif i not in new:
                    new.add(i); soon[i] = min(soon.get(i, 1 << 40), before // (4 if here and names[here[0]] in ("scene 0", "scene 2") else 1)); before += table[i][14]
                if ended:
                    until = until or frame + AFTER
                    if frame <= until:
                        ended[1].append(i)
                if -1 not in here[2]:
                    here[1].append(i)
                elif i not in here[2]:
                    here[2].add(i); scenes[here[0]][i] += 1
                    if names[here[0]] == "phone" and place:
                        since = frame if since is None else since
                        if frame <= since + 40:
                            at_once[place[0]].add(i)
    places = {}

    def once(run):
        out, at, done, texts = [], {}, 0, []                    # the pictures, and for every text which of them come with it and later
        for i in run:
            if isinstance(i, str):
                texts.append((int(i, 16) & 0xffff, len(out)))
            elif i not in at or done - at[i] > AGAIN:
                out.append(i); at[i] = done; done += size[i]
        return out, texts

    def together(runs_):                                        # other answers show other texts and pictures: they go to the place where they turned up between the known ones
        marked = []                                             # every run as [(its n-th showing of this text, pictures)]
        for r in runs_:
            parts, count = [((None, 0), [])], collections.Counter()
            for i in r:
                if isinstance(i, str):
                    count[i] += 1; parts.append(((i, count[i]), []))
                else:
                    parts[-1][1].append(i)
            marked.append(parts)
        first = max(marked, key=lambda parts: len({i for _, p in parts for i in p})); order = [k for k, _ in first]; shows = {k: list(p) for k, p in first}
        for parts in marked:
            at = 0
            for k, p in parts:
                if k in shows:
                    try:
                        at = order.index(k, at) + 1
                    except ValueError:
                        pass
                    shows[k] += [i for i in p if i not in shows[k]]
                else:
                    order.insert(at, k); shows[k] = list(p); at += 1
        return [x for k in order for x in ([k[0]] if k[0] else []) + shows[k]]

    def pictures(run):
        return len({i for i in run if not isinstance(i, str)})
    for name, all_ in runs.items():                             # a story can look different in another scene: "<name>@<scene>"
        by = collections.defaultdict(list)
        for scene, r in all_:
            by[scene].append(r)
        variants = {scene: together(r) for scene, r in by.items()}; usual = max(variants.values(), key=pictures)
        lists_ = [(name, usual)] + [(f"{name}@{s}", r) for s, r in variants.items() if sum(size[i] for i in set(r) - set(usual) if not isinstance(i, str)) > 5e5]
        for n_, r in lists_:
            key = "%08x" % zlib.crc32(n_.encode()); names[key] = n_; places[key] = once(r)
    for key, c in scenes.items():
        for i in at_once[key]:
            c[i] = max(c[i], visits[key] / 2)
        places[key] = [i for i, k in c.most_common()], []
    flat, texts, head = [], [], b""
    for key in sorted(places):
        p, t = places[key]; head += struct.pack("<IIIII", int(key, 16), len(flat), len(p), len(texts), len(t)); flat += p; texts += [c << 16 | i for c, i in t]
    with open(os.path.join(HERE, "..", "tailor", "order.bin"), "wb") as f:
        f.write(struct.pack("<4sIIIIII", b"NTXN", 3, n, check, len(places), len(flat), len(texts)) + head + struct.pack("<%dH" % len(flat), *flat) + struct.pack("<%dI" % len(texts), *texts))
    file = {zlib.crc32(f.encode()): f for f in FILES}; order = sorted(soon, key=lambda i: (soon[i], i)); ids = {(table[i][0], table[i][1]) for i in soon}
    order += sorted((i for i, e in enumerate(table) if i not in soon and (e[0], e[1]) in ids), key=lambda i: table[i][14])  # their other sizes: for other views, and the small ones as stand-ins
    with open(os.path.join(HERE, "..", "..", "converter", "first.tsv"), "w", encoding="utf-8") as f:
        f.write("# Pictures that test runs of the whole game showed (data file, number, size: 0 the largest), the ones that are needed soonest after a place or a story began first, their other sizes last: textures.pack begins with them. Made by port/art/make_order.py.\n")
        f.writelines("%s\t%d\t%d\n" % (file[table[i][1]], table[i][0], table[i][13] & 15) for i in order)
    print(f"{len(order)} pictures were seen, or are other sizes of them, {sum(table[i][14] for i in order) / 1e6:.1f} MB packed")
    big = sorted(((sum(size[i] for i in v[0]) / 1e6, len(v[0]), names[k]) for k, v in places.items()), reverse=True)
    print(f"{len(places)} places, {len(flat)} entries, {len(texts)} texts; the largest: " + ", ".join(f"{t} {m:.0f} MB in {k}" for m, k, t in big[:12]))


if __name__ == "__main__":
    main(*sys.argv[1:3])
