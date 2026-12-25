"""chart10.py <folder with pictures> <out.html>: real screens of the port, each with the time its heaviest picture takes on both chips; a full bar is one refresh of the screen"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
import evid, re
D, out = sys.argv[1:3]; S = '/tmp/claude-0/s/686048721286/scratchpad/'; css = re.search(r'(<!doctype.*?)</style>', open(S + 'v2/61/chart/m6.html').read(), re.S)[1]
P = [('title', 'Title', 'title'), ('settings', 'Settings', 'settings'), ('home', 'Room', 'room'), ('stocks', 'Phone, Stocks app', 'stocks'), ('street', 'Night street', 'street'), ('balcony', 'Balcony', 'balcony'), ('ride', 'Delivery ride', 'ride'), ('story0', 'First story', 'story')]
R = {n: evid.row(n, '.z') for n, _, _ in P}; T = 1000 / 60; most = max(max(r['fullmax'], r['slowmax']) for r in R.values())
bar = lambda c, v, l: '<div class="r"><span>%s</span><b>%.1f ms</b></div><div class="t"><i style="width:%.2f%%;background:var(--%s)"></i></div>' % (l, v, 100 * v / T, c)
cards = ''.join('<div class="c"><div class="im"><img src="file://%s/c_%s.png"></div><div class="n">%s</div>%s%s</div>' % (D, img, label, bar('s1', R[n]['fullmax'], 'Processor'), bar('s2', R[n]['slowmax'], 'Graphics chip')) for n, label, img in P)
open(out, 'w').write(css + '''.g{display:grid;grid-template-columns:repeat(4,1fr);gap:26px 22px;margin:8px 24px 0}.im{height:213px;overflow:hidden;border-radius:4px}.im img{width:100%%;display:block}.n{font-size:24px;margin:10px 0 4px}.r{display:flex;justify-content:space-between;font-size:18px;color:var(--ink2);margin-top:6px}.r b{color:var(--ink)}.t{height:12px;background:var(--grid);border-radius:4px;overflow:hidden;margin-top:3px}.t i{display:block;height:12px;border-radius:0 4px 4px 0}</style>
<h1>%s</h1><p>The heaviest picture in each place. A full bar is 16.7 ms, one refresh of the screen. The times come from my model of the Vita’s processor and my count for its graphics chip, with the highest costs published from a real console.</p><div class="g">%s</div>''' % (sys.argv[3] if len(sys.argv) > 3 else 'Every place leaves both chips time to spare', cards))
for n, l, _ in P: print('%-14s processor %.1f (own %.1f)  chip %.1f' % (l, R[n]['fullmax'], R[n]['cpumax'], R[n]['slowmax']))
print('heaviest %.1f' % most)
