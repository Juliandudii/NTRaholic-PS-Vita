"""pixsum.py <pixels.txt> <how many pictures, counted from the end> <name>: layers of the whole screen per picture (all programs), estimated load of the graphics chip"""
import sys
N=['tex','clip','alpha','straight','pma','copy','overlay','soft','hue','sdf','vig','grade','l2d','l2dm','mask','l2dc','clear','stencil']
# pictures read and instructions per pixel, blending included (upper estimates from the shader texts)
TEX=[1,1,1,1,1,1,2,2,2,2,0,1,1,2,1,1,0,0]; INS=[6,7,5,7,6,3,20,34,18,16,24,18,6,9,8,3,2,1]
FULL=960*544; worst=None; rows=[]
for l in open(sys.argv[1]).read().split("\n")[-int(sys.argv[2])-1:]: # the last ones: while something loads, fewer pictures than ticks are drawn
    v=[int(x) for x in l.split()]
    if len(v)!=23: continue
    p=v[1:19]; layers=sum(p[:16])/FULL; tex=sum(a*b for a,b in zip(p,TEX)); ins=sum(a*b for a,b in zip(p,INS))
    ms=max(tex/1776e3, ins/3552e3)  # 8 pictures reads and 16 instructions per cycle at 222 MHz
    rows.append((ms,layers,tex/1776e3,ins/3552e3,v[19]/1e6,v[20],v[21],v[22],v[0],p))
if rows:
    w=max(rows); a=lambda i: sum(r[i] for r in rows)/len(rows)
    print('%s pictures %d avg layers %.1f ms %.1f | heaviest %d: layers %.1f reads %.1f ms instr %.1f ms, %.1f MB, %d corners, %d draws, %d targets: %s' % (sys.argv[3],len(rows),a(1),a(0),w[8],w[1],w[2],w[3],w[4],w[5],w[6],w[7],' '.join('%s %.1f'%(N[i],q/FULL) for i,q in enumerate(w[9]) if q>FULL*.05)))
