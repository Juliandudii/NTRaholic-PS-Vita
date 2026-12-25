"""texcsv.py <textures.pack> <pictures.tsv> <old textures.csv> <new textures.csv>: what became of every picture of the PC game (the last columns of data/textures.csv)"""
import sys, struct, csv, zlib, collections
pack, tsv, old, new = sys.argv[1:5]
FILES = ["globalgamemanagers", "globalgamemanagers.assets", "resources.assets"] + ["level%d" % i for i in range(8)] + ["sharedassets%d.assets" % i for i in range(8)]
f = open(pack, 'rb'); n = struct.unpack_from('<I', f.read(16), 8)[0]; E = struct.Struct('<qIHHHHHHHHBBBBIIQ'); t = f.read(48 * n)
pics = collections.defaultdict(list)
for i in range(n):
    e = E.unpack_from(t, i * 48); pics[(e[1], e[0])].append(e)
crc = {zlib.crc32(x.encode()): x for x in FILES}
parts = collections.defaultdict(list)                                   # (file, picture) -> sprites that are stored on their own
for l in open(tsv, encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if c[0] == 'S': parts[(FILES[int(c[3])], int(c[4]))].append((zlib.crc32(FILES[int(c[1])].encode()), int(c[2])))
KIND = {0: 'RGBA8', 4: 'alpha', 5: '256 colours', 6: '16 colours'}
rows = list(csv.DictReader(open(old, encoding='utf-8'))); keep = [k for k in rows[0] if not k.startswith('port_')]
used = set(); out = csv.writer(open(new, 'w', encoding='utf-8', newline=''), lineterminator='\n'); out.writerow(keep + ['port_format', 'port_pictures', 'port_width', 'port_height', 'port_sizes', 'port_bytes', 'port_packed_bytes'])
none = 0; cut = 0; tot = [0, 0]
for r in rows:
    k = (zlib.crc32(r['file'].encode()), int(r['path_id'])); own = [k] if k in pics else []; own += [p for p in dict.fromkeys(parts.get((r['file'], int(r['path_id'])), [])) if p in pics and p != k]
    es = [e for p in own for e in pics[p]]; used.update(own)
    if not es: none += 1; out.writerow([r[c] for c in keep] + ['', 0, '', '', 0, 0, 0]); continue
    b = max(es, key=lambda e: e[8] * e[9]); cut += len(own) > 1 or own[0] != k
    raw, pk = sum(e[15] for e in es), sum(e[14] for e in es); tot[0] += raw; tot[1] += pk
    out.writerow([r[c] for c in keep] + ['/'.join(sorted({KIND[e[10]] for e in es})), len(own), b[8], b[9], max(len(pics[p]) for p in own), raw, pk])
left = [p for p in pics if p not in used]
print(len(rows), 'pictures of the game,', none, 'not stored,', cut, 'cut into their sprites; bytes', tot, '; in the pack but not of this list:', len(left), collections.Counter(crc.get(p[0], hex(p[0])) for p in left))
print('largest stored side', max(max(e[8], e[9]) for v in pics.values() for e in v))
