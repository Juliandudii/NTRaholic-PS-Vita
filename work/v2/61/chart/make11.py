# chart for the milestone message: the longest single pictures found, before and now; bars on one scale, before = orange, now = blue
import sys
rows=[('Figures collide in the battle',113.8,4.6),('Tidying up memory at home',70.4,42.0),('Opening a window in the street',45.4,10.1),('Opening a window at the hot spring',36.3,8.1),('Opening a window on the title',25.6,13.2),('Opening a window at home',18.6,13.2)]
L,R,T0=460,1480,46; W=R-L; mx=120.0; rh=68; H=T0+rh*len(rows)+56; x=lambda v:L+W*v/mx; o=[]
for t in (0,20,40,60,80,100,120): o.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="tick" x="%.1f" y="%d" text-anchor="middle">%d ms</text>'%(x(t),x(t),T0-12,H-50,x(t),H-24,t))
def bar(v,y,c): w=max(3,x(v)-L); r=min(4,w/2); return '<path fill="var(--%s)" d="M%.1f %.1fh%.1fa%.1f %.1f 0 0 1 %.1f %.1fv%.1fa%.1f %.1f 0 0 1 -%.1f %.1fh-%.1fz"/>'%(c,L,y,w-r,r,r,r,r,18-2*r,r,r,r,r,w-r)
for i,(n,a,b) in enumerate(rows):
    y=T0+i*rh; o.append('<text class="name" x="%d" y="%.1f" text-anchor="end">%s</text>'%(L-16,y+29,n)); o.append(bar(a,y,'s2')); o.append(bar(b,y+24,'s1')); o.append('<text class="val" x="%.1f" y="%.1f">%s</text>'%(x(a)+10,y+16,('%.0f'%a if a>=100 else '%.1f'%a)+' ms')); o.append('<text class="val" x="%.1f" y="%.1f">%.1f ms</text>'%(max(x(16.67),x(b))+10,y+41,b))
o.append('<line class="lim" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="lab" x="%.1f" y="%d">16.7 ms: the limit for 60 pictures a second</text>'%(x(16.67),x(16.67),T0-26,H-50,x(16.67)+10,T0-18))
css=open(sys.argv[1]).read().split('</style>')[0]+'</style>'
open(sys.argv[2],'w').write(css+'''
<h1>Five more kinds of stops are gone, the sixth is rare now</h1>
<p>Time for the slowest single picture on my model of the Vita's processor. Tidying up memory still takes 42 ms, but only after about 95 minutes in one place without a change of scene or an open menu. It was every 25 minutes before.</p>
<div class="key"><span><i style="background:var(--s2)"></i>Before</span><span><i style="background:var(--s1)"></i>Now</span></div>
<svg width="1592" height="%d" viewBox="0 0 1592 %d">%s</svg>
'''%(H,H,''.join(o)))
