import sys,os,struct
G=sys.argv[1]
for f in sorted(os.listdir(G)):
    p=os.path.join(G,f)
    if f.startswith('level') or f.endswith('.assets') or f=='globalgamemanagers':
        if f.endswith('.resS'): continue
        b=open(p,'rb').read(64); ms,fs,ver,do=struct.unpack('>IIII',b[:16])
        if ver>=22:
            en=b[16]; ms2,fs2,do2=struct.unpack('>IQQ',b[20:40]); print(f"{f:28s} version={ver} endian={en} meta={ms2} file={fs2} dataoff={do2}")
        else: print(f,ver)
