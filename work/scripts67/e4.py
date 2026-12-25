P='/home/user/ntraholic-vita-port/port/art/outdoors.py'
s=open(P).read(); a=s.index('SIGNS = {'); b=s.index('def coin(k=0):')
s=s[:a]+'''SIGNS = {  # what a box needs, in a white bubble
    "drop": (".....k.....\\n....kdk....\\n....kdk....\\n...kdddk...\\n...kdddk...\\n..kdddddk..\\n.kdwddddek.\\n.kdwddddek.\\n.kddddddek.\\n..kddddek..\\n...kkkkk...", dict(k=PEN, d=BLUE[0], e=BLUE[1], w=WHITE[0])),
    "ripe": (".....k.....\\n....kgk....\\n....kgk....\\n.kkkgggkkk.\\nkgggwwggggk\\n.kggwwgggk.\\n..kgggggk..\\n..kgggook..\\n.kggkkkook.\\n.kgk...kok.\\n.kk.....kk.", dict(k=PEN, g=GOLD[1], o=GOLD[2], w=GOLD[0])),
    "weed": ("k.........k\\nlk..k.k..kl\\nllk.lkl.kll\\n.llklklkll.\\n..llklkll..\\nk..lllll..k\\nllk.lml.kll\\n.lllmmmlll.\\n..kmmmmmk..\\n...krrrk...\\n....kkk....", dict(k=PEN, l=rgb("8f974a"), m=rgb("6d7a3a"), r=EARTH[0])),
    "plus": ("...kkkkk...\\n...kgggk...\\n...kgdek...\\nkkkkgdekkkk\\nkgggddggggk\\nkgddddddddk\\nkeeeddeeeek\\nkkkkgdekkkk\\n...kgdek...\\n...keeek...\\n...kkkkk...", dict(k=PEN, g=LEAF[0], d=LEAF[0], e=LEAF[1])),
}


def sign(name):
    s = Sheet(27, 30); m = s.blob([(3, 2, 1), (24, 2, 1), (25, 4), (25, 18), (24, 20, 1), (17.500, 20, 1), (13.500, 27, 1), (9.500, 20, 1), (3, 20, 1), (2, 18), (2, 4)], .3); s.part(m, WHITE[0], (s.rect(0, 18, 30, 12), WHITE[2])); s.fill(s.rect(11, 19, 5, 2), WHITE[2]); s.rows(8, 5, *SIGNS[name]); return s


'''+s[b:]
open(P,'w').write(s)
