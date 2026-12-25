# old and new program against reference pictures with very fine masks (numbers only)
import sys,re,os,numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/v2/60/'; L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(int)
for n in sys.argv[1:]:
    for l in open(S+'mref/%s.txt'%n):
        m=re.match(r'\d+ shot (\S+)',l)
        if not m: continue
        d=S+'hd/' if os.path.exists(S+'hd/old/%s.png'%m[1]) else S; r=L(S+'mref/new/%s.png'%m[1]); o=[np.abs(L(d+w+'/%s.png'%m[1])-r).max(axis=2) for w in ('old','new')]
        if max(q.max() for q in o)>8: print('%-10s old: largest %3d, over 8: %4d, sum %6d | new: largest %3d, over 8: %4d, sum %6d'%(m[1],o[0].max(),(o[0]>8).sum(),o[0].sum(),o[1].max(),(o[1]>8).sum(),o[1].sum()))
