# saveinfo.py <save folder>...: what stands in every save (numbers and the port's own lines), and whether its end is right
import sys,struct,zlib,os,glob
def info(p):
    b=open(p,'rb').read(); end='old kind'
    if b[-20:-12]==b'NTXwhole':
        size,s,keep=struct.unpack('<III',b[-12:]); body=b[:-20]; name=body[size:]; b=body[:size]; ok=(zlib.crc32(body)+keep*0x9E3779B1)&0xffffffff==s; end='whole' if ok else 'BROKEN'
    if b[:8]!=b'NTRV0001': return 'not a save, '+end
    q=8; n,=struct.unpack_from('<I',b,q); q+=4; f={}
    for i in range(n):
        l,=struct.unpack_from('<I',b,q); q+=4; nm=b[q:q+l].decode(); q+=l; k,e=b[q],b[q+1]; q+=2; l,=struct.unpack_from('<I',b,q); q+=4; f[nm]=(k,e,b[q:q+l]); q+=l
    num=lambda k: struct.unpack('<i',f[k][2])[0]
    more=' | '.join(x for x in (f['port'][2].decode().split('\n') if 'port' in f else []) if x and not x.startswith('when') and not x.startswith('played'))
    return 'day %d time %d money %d energy %d progress %d, %s; %s'%(num('days'),num('time'),num('money'),num('stamina'),num('progress'),end,more)
for d in sys.argv[1:]:
    for p in sorted(glob.glob(d+'/ntr*')):
        try: print(os.path.basename(p).replace('.dontdeletethisdata',''),':',info(p))
        except Exception as e: print(os.path.basename(p),'unreadable',type(e).__name__)
