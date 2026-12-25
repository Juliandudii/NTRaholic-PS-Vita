# for every piece of the way: where obstacles and parcels are, on the ride's screen (y up, 0 = middle, ground -3.72, sky 5.1)
import json
o=json.load(open('/tmp/claude-0/s/686048721286/scratchpad/v2/69/ride.json'))
for k in sorted(o):
    if '/maps/' not in k: continue
    rows=o[k]; ry=rows[0][5]; rx=rows[0][4]; dy=-0.965-ry
    obs=[]; par=[]; end=None; off=[False]*20
    dead=None
    for r in rows:
        d,name,tag,act,x,y,s,cols=r
        if dead is not None and d>dead: continue
        dead=None
        if not act: dead=d; continue
        X=x-rx; Y=y+dy
        if name.startswith('medals'): par.append((round(X,1),round(Y,1)))
        if name=='end_pos': end=round(X,2)
        for c in cols:
            if not isinstance(c,dict) or 'kind' not in c or c['trig']: continue
            if name in('sky','land') or abs(s)<.1: continue
            if 'size' in c:
                w,h=abs(c['size'][0]),abs(c['size'][1]); cx=X+c['off'][0]*s; cy=Y+c['off'][1]*(abs(s) if c['size'][1]>0 else -abs(s)); obs.append((round(cx-w/2,2),round(cx+w/2,2),round(cy-h/2,2),round(cy+h/2,2),name))
            elif 'lo' in c: obs.append((round(X+min(c['lo'][0],c['hi'][0]),2),round(X+max(c['lo'][0],c['hi'][0]),2),round(Y+min(c['lo'][1],c['hi'][1]),2),round(Y+max(c['lo'][1],c['hi'][1]),2),name))
    print('##',k.split('/')[-1],'end',end,'parcels',sorted(par))
    for q in sorted(obs): print('   x %6.2f..%6.2f  y %6.2f..%6.2f  %s'%q)
