import sys,re
S='/tmp/claude-0/s/686048721286/scratchpad/'; head=re.search(r'(<!doctype.*?</style>)',open(S+'v2/61/chart/m6.html').read(),re.S)[1]
rows=[('Hot spring story, reading','average while a text is on the screen',31.4,11.6),('Hot spring story, next figure','the one picture in which it appears',37.2,17.6),('Lilith story, new figure','the one picture in which it appears',23.7,11.7),('Reward story, new figure','the one picture in which it appears',17.1,11.4),('Story 9, reading','average while a text is on the screen',15.8,5.6),('Story 4, reading','average while a text is on the screen',14.5,7.1)]
if len(sys.argv)>2: rows=[(a,'',c,d) for a,b,c,d in rows]
X0,X1,M=400,1480,40; x=lambda v:X0+(X1-X0)*v/M; H=96; top=34; bot=top+H*len(rows)
def bar(y,v,c): e=x(v); return '<path fill="var(--%s)" d="M%.1f %d H%.1f Q%.1f %d %.1f %d V%d Q%.1f %d %.1f %d H%.1f Z"/>'%(c,X0,y,e-4,e,y,e,y+4,y+20,e,y+24,e-4,y+24,X0)
o=[head,'<h1>The heaviest moments of the stories are 1.5 to 2.8 times faster</h1>','<p>Work of the processor for one picture, timed on my model of the Vita’s processor. “Before” is this afternoon, after the graphics-chip work. Calls of Sony’s graphics library add 1.2 to 2.3 ms.</p>','<div class="key"><span><i style="background:var(--s2)"></i>Before</span><span><i style="background:var(--s1)"></i>Now</span></div>','<svg width="1592" height="%d" viewBox="0 0 1592 %d">'%(bot+34,bot+34)]
for v in range(0,M+1,10): o.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="tick" x="%.1f" y="%d" text-anchor="middle">%d ms</text>'%(x(v),x(v),top,bot,x(v),bot+24,v))
late=[]
for i,(n,s,a,b) in enumerate(rows):
    y=top+i*H+18; o.append('<text class="name" x="0" y="%d">%s</text><text class="tick" x="0" y="%d">%s</text>'%(y+22,n,y+48,s)); o.append(bar(y,a,'s2')+bar(y+28,b,'s1'))
    for v,yy in ((a,y+19),(b,y+47)): late.append('<text class="val" x="%.1f" y="%d" paint-order="stroke" stroke="#1b0a18" stroke-width="6">%.1f</text>'%(x(v)+10,yy,v))
L=1000/60; o.append('<line class="lim" x1="%.1f" x2="%.1f" y1="26" y2="%d"/><text class="lab" x="%.1f" y="20">One refresh of the screen: 16.7 ms</text>'%(x(L),x(L),bot,x(L)+8)+''.join(late)+'</svg>')
o.append('<p style="margin-top:10px">The 17.6 ms picture still arrives in time: the console always has one finished picture in reserve.</p>')
open(sys.argv[1],'w').write(''.join(o))
