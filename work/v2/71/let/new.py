# which kinds of letters in the recorded files aren't in letters.txt yet
import glob,collections
P='/home/user/ntraholic-vita-port/port/art/letters.txt'; FONTS=["text","bold","brush","icon","plain","strong"]; have={}; game={}
for l in open(P):
    if l[0]=='#' or not l.strip(): continue
    if l.startswith('game '): _,f,px,c=l.split(); a,b=f.split('.'); game[int(a),int(b),int(px)]={int(x,16) for x in c.split(',')}; continue
    f,px,fat,c=l.split(); have[FONTS.index(f),int(px),int(fat)]={int(x,16) for x in c.split(',')}
new=collections.defaultdict(lambda:collections.defaultdict(set)); g=collections.defaultdict(set); odd=collections.Counter()
for n in glob.glob('/tmp/claude-0/s/686048721286/scratchpad/v2/71/let/o/*.let'):
    w=n.split('/')[-1][:-4]
    for l in open(n):
        k=int(l,16)
        if k>>63:
            q=(k>>48&0x7fff,k>>44&15,k>>24&0xfffff)
            if k&0xffffff not in game.get(q,()): g[q].add(k&0xffffff)
            continue
        px=(k>>32&0xffffff)/8
        if px!=int(px): odd[(FONTS[k>>60],px)]+=1; continue
        q=(k>>60,int(px),k>>58&3)
        if k&0xffffffff not in have.get(q,()): new[q][k&0xffffffff].add(w)
for q in sorted(new): print(FONTS[q[0]],q[1],q[2],'known' if q in have else 'NEW',len(new[q]),'letters, in',' '.join(sorted({w for s in new[q].values() for w in s})[:6]))
print('game',{k:len(v) for k,v in g.items()}); print('broken sizes',dict(odd))
