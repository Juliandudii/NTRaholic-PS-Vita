# turns the measurements of the present program (stored pixels) into original pixels and adds them to the folder of measurements
import glob,os,zlib,collections
S='/tmp/claude-0/s/686048721286/scratchpad/'
FILES=["globalgamemanagers","globalgamemanagers.assets","resources.assets"]+[f"level{i}" for i in range(8)]+[f"sharedassets{i}.assets" for i in range(8)]
crc={zlib.crc32(n.lower().encode()):i for i,n in enumerate(FILES)}
T={}; H=collections.defaultdict(list)
for l in open(S+'v2/new/born/pictures.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[0]=='T': T[(int(c[1]),int(c[2]))]=(float(c[3]),int(c[7]),int(c[8]))
    elif c[0]=='S': H[(int(c[3]),int(c[4]))].append(float(c[5]))
os.makedirs(S+'v2/measure/close',exist_ok=True); kept=skipped=0
for f in glob.glob(S+'v2/dens5/*.tsv')+glob.glob(S+'v2/dens4/*.tsv'):
    out=[]
    for l in open(f):
        c=l.rstrip('\n').split('\t'); q=int(c[0])
        if q not in crc: continue
        k=(crc[q],int(c[1])); w,h,vw,vh=map(int,c[2:6])
        if k in T:
            s,cw,ch=T[k]; e=(cw or w)*s
            if abs(vw/max(e,1)-1)>.08 and abs(vw-e)>9: skipped+=1; continue        # a blurred backdrop: stored much smaller on purpose
        elif k in H and max(H[k])<=min(H[k])*1.05: s=sum(H[k])/len(H[k])
        else: skipped+=1; continue
        for i in (10,11,12): c[i]='%.4f'%(float(c[i])/s)
        out.append('\t'.join(c)); kept+=1
    open(S+'v2/measure/close/'+os.path.basename(f),'w').write('\n'.join(out)+'\n')
print(kept,'lines kept,',skipped,'skipped')
