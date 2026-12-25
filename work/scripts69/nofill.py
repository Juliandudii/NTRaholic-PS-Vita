# nofill.py: a copy of the picture pack in which the painted backgrounds keep the see-through spots of the original, to see whether that makes any difference on the screen
import sys,os,struct,zlib,shutil
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import convert
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip(); D=S+'/v2/70/nofill'; os.makedirs(D,exist_ok=True)
for n in ('objects.pack','sounds.pack','files.txt'):
    if not os.path.exists(D+'/'+n): os.symlink(os.path.realpath(S+'/vnew/'+n),D+'/'+n)
shutil.copyfile(S+'/vnew/textures.pack',D+'/textures.pack'); t=convert.sizes(); f=open(D+'/textures.pack','r+b'); head=f.read(16); n=struct.unpack('<3I',head[4:])[1]; tab=bytearray(f.read(48*n)); at={}
for i in range(n): r=struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48]); at.setdefault((r[1],r[0],r[2:10]),[]).append(i)
f.seek(0,2); end=f.tell(); k=0
for (fi,pid) in convert.backgrounds():
    for (name,num,w,h,x,y,cw,ch,vw,vh,kind,sm,wrap,size,z,flags) in convert.convert((G,fi,pid,t.get((fi,pid)),[])):
        hit=[i for i in range(n) for r in [struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48])] if r[1]==zlib.crc32(name.lower().encode()) and r[0]==num and r[8:10]==(vw,vh) and r[4:6]==(x,y)]
        if len(hit)!=1: print('?',pid,num,(vw,vh),len(hit)); continue
        i=hit[0]; r=list(struct.unpack('<qI8H4BIIQ',tab[i*48:i*48+48])); r[10]=kind; r[13]=flags; r[14]=len(z); r[15]=size; r[16]=end; f.seek(end); f.write(z); end+=len(z); tab[i*48:i*48+48]=struct.pack('<qI8H4BIIQ',*r); k+=1
f.seek(16); f.write(tab); f.close(); print(k,'stored sizes replaced')
