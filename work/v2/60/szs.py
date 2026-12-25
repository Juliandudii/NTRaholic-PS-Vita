import sys, os, struct, collections, lz4.block
D='/tmp/claude-0/s/686048721286/scratchpad/vdata/'
tot=0; ctot=0
for f in ['resources.assets','level2','level0','level7','sharedassets0.assets','sharedassets2.assets','unity default resources','sharedassets7.assets']:
    b=open(D+f,'rb').read(); c=0
    for i in range(0,len(b),65536): c+=len(lz4.block.compress(b[i:i+65536],mode='high_compression',compression=9,store_size=False))
    print('%-28s %9d -> %9d'%(f,len(b),c)); tot+=len(b); ctot+=c
print(tot,ctot)
