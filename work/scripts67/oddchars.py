# which characters of the game's texts are in none of the port's usual fonts (numbers and code points only, no texts)
import glob, os, re, sys, collections, unicodedata
from fontTools.ttLib import TTFont
P='/home/user/ntraholic-vita-port/port/fonts/'; T=sys.argv[1]
have={n:set(TTFont(P+n).getBestCmap()) for n in ('PortSans-Regular.ttf','PortSans-Bold.ttf','PortUI-Medium.ttf','PortUI-Bold.ttf','PortCJK-JP.otf','PortCJK-SC.otf','PortCJK-TC.otf','PortCJK-KR.otf')}
usual=have['PortSans-Regular.ttf']&have['PortSans-Bold.ttf']; odd=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(T+'/*')):
    try: t=open(f,encoding='utf-8-sig').read()
    except Exception: continue
    # texts of the stories: "^..." in the compiled story; everything else is taken as a whole
    parts=re.findall(r'"\^((?:[^"\\]|\\.)*)"',t) if '"inkVersion"' in t[:200] else [t]
    for p in parts:
        cjk=sum(1 for c in p if '\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or '\uac00'<=c<='\ud7af')
        if cjk>2: continue                      # another language
        for c in p:
            if ord(c)>126 and ord(c) not in usual: odd[c][os.path.basename(f)[:46]]+=1
for c,n in sorted(odd.items(),key=lambda k:-sum(k[1].values()))[:60]:
    print('U+%04X %-34s %4d in %3d files; in:'%(ord(c),unicodedata.name(c,'?')[:34],sum(n.values()),len(n)),' '.join(k[4:].split('.')[0] for k in have if ord(c) in have[k]) or 'none')
