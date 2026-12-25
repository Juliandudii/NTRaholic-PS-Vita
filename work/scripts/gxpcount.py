"""gxpcount.py <files...>: finds compiled shader programs (GXP) in any file and lists their size in instructions"""
import sys,struct,re
def programs(b):
    at=0
    while True:
        at=b.find(b'GXP\0',at)
        if at<0: return
        yield at; at+=4
for f in sys.argv[1:]:
    b=open(f,'rb').read()
    if f.endswith(('.h','.c')): b=bytes(int(x,16) for x in re.findall(rb'0x([0-9a-fA-F]{1,2})\b',b))
    for at in programs(b):
        w=struct.unpack_from('<40I',b,at)
        if w[2]>200000 or w[2]<100: continue
        # layout of the header: magic, version, size, guids, flags, ..., as published by the Vita3K project
        kind='pixel' if w[5]&1 else 'vertex'
        print(f.split('/')[-1][:44],'at',at,'size',w[2],kind,'words',' '.join('%x'%x for x in w[5:32]))
