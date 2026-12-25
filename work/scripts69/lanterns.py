from PIL import Image; import numpy as np, sys
Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open('/tmp/claude-0/s/686048721286/scratchpad/v2/69/cutm/e_cut.png'))
def near(c,t=6): return (np.abs(a[...,:3].astype(int)-np.array([int(c[i:i+2],16) for i in (0,2,4)])).max(-1)<=t)&(a[...,3]>200)
def blobs(m,least,cell=4):
    # components on a coarse grid by a simple flood
    h,w=m.shape; h-=h%cell; w-=w%cell; g=m[:h,:w].reshape(h//cell,cell,w//cell,cell).sum((1,3))>=cell; seen=np.zeros_like(g); out=[]
    for y,x in zip(*np.nonzero(g)):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=1; pts=[]
        while st:
            p,q=st.pop(); pts.append((p,q))
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    u,v=p+dy,q+dx
                    if 0<=u<g.shape[0] and 0<=v<g.shape[1] and g[u,v] and not seen[u,v]: seen[u,v]=1; st.append((u,v))
        P=np.array(pts)*cell
        if len(P)*cell*cell>=least: out.append(((P[:,1].min()+P[:,1].max()+cell)/2-2548,(P[:,0].min()+P[:,0].max()+cell)/2-1149,int(np.ptp(P[:,1])+cell),int(np.ptp(P[:,0])+cell)))
    return out
L=blobs(near('f6b552',10)|near('fffbe8',10)|near('f8de7f',10),900)
L=[b for b in L if 36<b[2]<80 and 40<b[3]<90 and b[1]>.5*b[0]+1500-0]
print(len(L),'lanterns'); L.sort()
for b in L: print([round(v) for v in b],end=' ')
print(); K=blobs(near('9be6f5',12)|near('5fcde4',12),150,2); K=[b for b in K if b[2]<60 and b[3]<60]; print(len(K),'lamps',[tuple(round(v) for v in b) for b in sorted(K)])
