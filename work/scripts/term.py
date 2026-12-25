"""term.py <game data folder> <key> ...: the English cell of rows of the game's text tables, found in the raw scene file"""
import sys, struct, re, os
G, keys = sys.argv[1], sys.argv[2:]
for name in ('level0', 'resources.assets'):
    b = open(os.path.join(G, name), 'rb').read()
    for k in keys:
        kb = k.encode(); pat = struct.pack('<I', len(kb)) + kb
        i = b.find(pat)
        while i >= 0:
            p = i + 4 + len(kb); p += -p % 4 if False else (4 - (p - 0) % 4) % 4
            out = []
            # skip type (int) and description (string) if present, then the languages
            q = p
            for _ in range(12):
                n = struct.unpack_from('<I', b, q)[0]
                if 0 < n < 4000:
                    s = b[q + 4:q + 4 + n]
                    try: t = s.decode('utf8')
                    except UnicodeDecodeError: t = None
                    if t and t.isprintable() or (t and '\n' in t): out.append(t); q += 4 + n; q += (4 - q % 4) % 4; continue
                q += 4
            if out: print(name, k, '=', repr(out[0])[:200])
            i = b.find(pat, i + 1)
