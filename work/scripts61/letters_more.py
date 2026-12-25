"""letters_more.py <font> <recorded letters> <out>: a kind of text (size, style) that shows at least 14 different letters gets all common ones, so that changing texts are ready too"""
import collections, sys
from fontTools.ttLib import TTFont
cmap = TTFont(sys.argv[1]).getBestCmap(); order = {n: i for i, n in enumerate(TTFont(sys.argv[1]).getGlyphOrder())}
common = [chr(c) for c in range(33, 127)] + list("’‘“”…–—é·×¥"); gi = {order[cmap[ord(c)]] for c in common if ord(c) in cmap}
kinds = collections.defaultdict(set); keys = set()
for l in open(sys.argv[2]):
    k = int(l, 16); keys.add(k)
    if k >> 63: kinds[k >> 24].add(k & 0xffffff)
old = len(keys)
for kind, have in kinds.items():
    if kind >> 24 & 0x7fff == 0 and len(have) >= 14: keys |= {kind << 24 | g for g in gi}
with open(sys.argv[3], 'w') as f: f.writelines('%016x\n' % k for k in sorted(keys))
print(old, '->', len(keys), 'keys;', sum(len(v) >= 14 for v in kinds.values()), 'of', len(kinds), 'kinds complete')
