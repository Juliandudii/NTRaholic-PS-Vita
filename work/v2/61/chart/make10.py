# chart for the milestone message: the longest single pictures found, before and now; bars on one scale, before = orange, now = blue
import sys
rows=[('Taking a photo',393.6,9.7),('Automatic save',319.6,8.4),('Tap to walk',143.0,8.9),('A figure appears (hot spring)',138.6,9.9),('Moving the camera in the street',21.6,5.1),('Opening the save page',17.6,3.7),('Getting a new figure ready',16.5,9.2)]
L,R,T0=420,1500,46; W=R-L; mx=400.0; rh=62; H=T0+rh*len(rows)+56; x=lambda v:L+W*v/mx; o=[]
for t in (0,100,200,300,400): o.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="tick" x="%.1f" y="%d" text-anchor="middle">%d ms</text>'%(x(t),x(t),T0-12,H-50,x(t),H-24,t))
def bar(v,y,c): w=max(3,x(v)-L); r=min(4,w/2); return '<path fill="var(--%s)" d="M%.1f %.1fh%.1fa%.1f %.1f 0 0 1 %.1f %.1fv%.1fa%.1f %.1f 0 0 1 -%.1f %.1fh-%.1fz"/>'%(c,L,y,w-r,r,r,r,r,18-2*r,r,r,r,r,w-r)
for i,(n,a,b) in enumerate(rows):
    y=T0+i*rh; o.append('<text class="name" x="%d" y="%.1f" text-anchor="end">%s</text>'%(L-16,y+27,n)); o.append(bar(a,y,'s2')); o.append(bar(b,y+20,'s1')); o.append('<text class="val" x="%.1f" y="%.1f">%s</text>'%(x(a)+10,y+16,('%.0f'%a if a>=100 else '%.1f'%a)+' ms')); o.append('<text class="val" x="%.1f" y="%.1f">%.1f ms</text>'%(x(16.67)+10,y+36,b))
o.append('<line class="lim" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="lab" x="%.1f" y="%d">16.7 ms: the limit for 60 pictures a second</text>'%(x(16.67),x(16.67),T0-26,H-50,x(16.67)+10,T0-18))
css=open(sys.argv[1]).read().split('</style>')[0]+'</style>'
open(sys.argv[2],'w').write(css+'''
<h1>Seven kinds of short stops are gone</h1>
<p>Time for the slowest single picture of each action on my model of the Vita's processor. Random play and a run through all stories had found them.</p>
<div class="key"><span><i style="background:var(--s2)"></i>Before</span><span><i style="background:var(--s1)"></i>Now</span></div>
<svg width="1592" height="%d" viewBox="0 0 1592 %d">%s</svg>
'''%(H,H,''.join(o)))
