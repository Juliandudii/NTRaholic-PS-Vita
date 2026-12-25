"""chart8.py <out.html>: the heaviest picture for the graphics chip in stories and places, before and after"""
import sys, glob, os; sys.path.insert(0, '/tmp/claude-0/s/686048721286/scratchpad/scripts61')
from evid import chip, cols
S = '/tmp/claude-0/s/686048721286/scratchpad/v2/62/'
top_ = lambda f: max(chip(v[1:20])[1] for v in map(cols, open(S + f + '.px')) if v)
OLD = {'hot_spring_story4_7': 31.56, 'lilith_reward_2': 23.43, 'hot_spring_story6_7': 23.03, 'lilith_fun_3_2': 22.19, 'hot_spring_story3_7': 20.34, 'lilith_fun_1_2': 18.27, 'story6_2': 17.67, 'story3_2': 17.59, 'story9_2': 17.19}
NAME = {'hot_spring_story4_7': 'Hot spring, story 4', 'lilith_reward_2': 'Lilith, story 1', 'hot_spring_story6_7': 'Hot spring, story 6', 'lilith_fun_3_2': 'Lilith, story 2', 'hot_spring_story3_7': 'Hot spring, story 3', 'lilith_fun_1_2': 'Lilith, story 3', 'story6_2': 'Story 6', 'story3_2': 'Story 3', 'story9_2': 'Story 9'}
rows = [(NAME[k], v, top_('all_still/story_' + k)) for k, v in OLD.items()] + [('Save page at home', top_('all_rest/t_sv_card'), top_('still_rest/t_sv_card'))]; rows.sort(key=lambda r: -r[1])
W, X0, X1, top, step = 1592, 250, 1500, 40, 58; H = top + step * len(rows) + 44; k = (X1 - X0) / 33; o = []
for v in range(0, 34, 3): x = X0 + v * k; o.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="tick" x="%.1f" y="%d" text-anchor="middle">%d%s</text>' % (x, x, top - 6, H - 40, x, H - 14, v, ' ms' if v in (0, 33) else ''))
def bar(y, v, c):
    x = X0 + v * k; L = X0 + 1000 / 60 * k; tx = L + 9 if x + 5 < L < x + 58 else x + 9; return '<path fill="var(--%s)" d="M%.1f %d H%.1f Q%.1f %d %.1f %d V%d Q%.1f %d %.1f %d H%.1f Z"/><text class="val" x="%.1f" y="%d">%.1f</text>' % (c, X0, y, x - 4, x, y, x, y + 4, y + 16, x, y + 20, x - 4, y + 20, X0, tx, y + 17, v)
x = X0 + 1000 / 60 * k; lim = '<line class="lim" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="lab" x="%.1f" y="%d">Limit for 60 a second: 16.7 ms</text>' % (x, x, 6, H - 40, x + 10, 22)
for i, (label, a, b) in enumerate(rows): y = top + i * step; o.append('<text class="name" x="0" y="%d">%s</text>' % (y + 29, label) + bar(y, a, 's2') + bar(y + 22, b, 's1'))
o.append(lim); css = open('/tmp/claude-0/s/686048721286/scratchpad/v2/61/chart/m6.html').read().split('</style>')[0]
open(sys.argv[1], 'w').write(css + '''</style>
<h1>No picture over the limit any more</h1>
<p>The heaviest picture for the graphics chip in the ten most demanding spots. All 117 stories, 48 chats and 273 test runs were counted picture by picture, with the highest costs published from a real console. It is a count, not a measurement on a Vita.</p>
<div class="key"><span><i style="background:var(--s2)"></i>Before</span><span><i style="background:var(--s1)"></i>Now</span></div>
<svg width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>''' % (W, H, W, H, ''.join(o)))
print('\n'.join('%-22s %.1f -> %.1f' % r for r in rows))
