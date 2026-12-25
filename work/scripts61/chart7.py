"""chart7.py <out.html>: heaviest picture of every place for both chips against the limit of a 60 Hz screen"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import evid
PLACES = [('phone', 'Phone'), ('story0', 'Story'), ('home', 'Home'), ('walk', 'Walking at home'), ('night', 'Home, evening'), ('midnight', 'Home, midnight'), ('spring', 'Hot spring'), ('switch', 'Going out'), ('street', 'Night street'), ('settings', 'Settings'), ('title', 'Title'), ('battle', 'Battle'), ('ride', 'Delivery ride'), ('chat', 'Chat'), ('balcony', 'Balcony')]
rows = [(label, evid.row(n, '.x')) for n, label in PLACES]; rows.sort(key=lambda r: -max(r[1]['slowmax'], r[1]['fullmax']))
W, X0, X1, top, step = 1592, 250, 1500, 40, 58; H = top + step * len(rows) + 44; k = (X1 - X0) / 18
o = []
for v in range(0, 19, 3): x = X0 + v * k; o.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="tick" x="%.1f" y="%d" text-anchor="middle">%d%s</text>' % (x, x, top - 6, H - 40, x, H - 14, v, ' ms' if v in (0, 18) else ''))
def bar(y, v, c):
    x = X0 + v * k; return '<path fill="var(--%s)" d="M%.1f %d H%.1f Q%.1f %d %.1f %d V%d Q%.1f %d %.1f %d H%.1f Z"/><text class="val" x="%.1f" y="%d">%.1f</text>' % (c, X0, y, x - 4, x, y, x, y + 4, y + 16, x, y + 20, x - 4, y + 20, X0, x + 9, y + 17, v)
for i, (label, r) in enumerate(rows):
    y = top + i * step; o.append('<text class="name" x="0" y="%d">%s</text>' % (y + 29, label) + bar(y, r['fullmax'], 's1') + bar(y + 22, r['slowmax'], 's2'))
x = X0 + 1000 / 60 * k; o.append('<line class="lim" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="lab" x="%.1f" y="%d" text-anchor="end">Limit for 60 a second: 16.7 ms</text>' % (x, x, 6, H - 40, x - 10, 22))
css = open('/tmp/claude-0/s/686048721286/scratchpad/v2/61/chart/m6.html').read().split('</style>')[0]
open(sys.argv[1], 'w').write(css + '''</style>
<h1>Every place leaves both chips time to spare</h1>
<p>The heaviest picture in each place. The two chips work side by side, so each of them has 16.7 ms. Processor times come from a cautious model of the Vita&#39;s Cortex-A9. Everything that has to do with drawing is priced with the highest costs published from a real console.</p>
<div class="key"><span><i style="background:var(--s1)"></i>Processor</span><span><i style="background:var(--s2)"></i>Graphics chip</span></div>
<svg width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>''' % (W, H, W, H, ''.join(o)))
print(len(rows), 'places, highest', max(max(r['slowmax'], r['fullmax']) for _, r in rows))
