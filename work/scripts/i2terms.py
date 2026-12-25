import sys, UnityPy
G = sys.argv[1]
for f in sys.argv[2].split(','):
    e = UnityPy.load(G + '/' + f)
    for o in e.objects:
        if o.type.name != 'MonoBehaviour': continue
        raw = o.get_raw_data()
        if b'LocTable' in raw[:80] or b'I2Languages' in raw[:80]:
            for k in (b'help_book/7', b'menu/26', b'story0_397'):
                i = raw.find(k)
                if i > 0: print(f, o.path_id, len(raw), raw[28:44], raw[i - 8:i + 130]); break
            else: print(f, o.path_id, len(raw), raw[28:44], raw[:200])
