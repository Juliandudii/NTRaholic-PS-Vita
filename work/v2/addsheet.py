import re
p='/home/user/ntraholic-vita-port/port/art/skin.py'; s=open(p).read()
new = r'''
# ---- the planner: the game's sheet with the cat's ears, wider, for this screen. 896 x 534; the days' columns begin at x 94 and are 110 wide, the parts of the day at y 156 and are 75 high
def sheet(w=896, h=534):
    edge, deep, paper, rose = "#EBC1D0", "#D98FA8", "#FBF6F7", "#D999AE"; x0, y0, cw, ch = 94, 156, 110, 75
    side = "".join(f'<circle cx="{x}" cy="{y}" r="7.500"/>' for x in (16, w - 16) for y in range(134, 462, 26))
    cells = "".join(f'<rect x="{x0 + i * cw + 2}" y="{y0 + k * ch + 2}" width="{cw - 4}" height="{ch - 4}"/>' for i in range(7) for k in range(4))
    def heart(x, y, s, turn, line=0): return f'<path transform="translate({x} {y}) rotate({turn}) scale({s})" d="M0 10C-14 0 -12 -12 -5 -12C-1.500 -12 0 -9 0 -6.500C0 -9 2 -12.500 6 -12C13 -11.500 13 0 0 10Z" ' + (f'fill="none" stroke="{deep}" stroke-width="{line / s}" stroke-linejoin="round"/>' if line else f'fill="{deep}"/>')
    def label(i, s): x = x0 + (i + .5) * cw; k = (i * 7) % 5 - 2; return f'<path transform="translate({x} 122) rotate({k * .5})" d="M-47 -7Q-44 -13 -30 -12L-28 -15Q4 -17 20 -13L31 -14Q42 -12 39 -8L48 -7Q53 -2 45 3L49 8Q44 13 28 11L20 14Q-6 16 -24 12L-40 13Q-51 11 -45 6L-53 3Q-54 -4 -47 -7Z" fill="{rose}"/>' + text(s, x, 130, 23, "#fff", "PortBrush", 'stroke="#A85570" stroke-width="3.600" paint-order="stroke" stroke-linejoin="round" letter-spacing=".6"')
    ray = "".join(f'<path d="M{47 + math.cos(a) * 21.500:.1f} {y0 + ch / 2 + math.sin(a) * 21.500:.1f}L{47 + math.cos(a) * l:.1f} {y0 + ch / 2 + math.sin(a) * l:.1f}"/>' for a, l in ((i * math.pi / 6 + .1, 27 + (i * 5 % 4) * 1.500) for i in range(12)))
    def star(x, y, r, t): return '<path d="M' + "L".join(f"{x + math.sin(t + i * math.pi / 5) * (r if i % 2 == 0 else r * .5):.1f} {y - math.cos(t + i * math.pi / 5) * (r if i % 2 == 0 else r * .5):.1f}" for i in range(10)) + 'Z"/>'
    y1, y2, y3, y4 = (y0 + ch * (k + .5) for k in range(4)); ear = "M6 104Q10 44 46 5Q50 1 56 4Q176 28 246 70L246 130H6Z"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="1" stdDeviation="3" flood-color="#000" flood-opacity=".75"/></filter>
<filter id="c" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".16" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="3.400" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
<g filter="url(#s)" fill="{edge}"><path d="{ear}"/><path transform="translate({w} 0) scale(-1 1)" d="{ear}"/><path d="M6 100Q120 62 {w / 2} 50Q{w - 120} 62 {w - 6} 100V{h - 5}H6Z"/></g>
<path d="M16 124Q{w / 2 - 190} 76 {w / 2} 76Q{w / 2 + 190} 76 {w - 16} 124V464H16Z" fill="{paper}"/><g fill="{edge}">{side}</g>
<g filter="url(#c)">{heart(62, 42, 1.75, -14, 4.6)}{heart(118, 60, .95, 12)}{heart(66, 492, 1.55, 8)}{heart(118, 480, .8, -12)}{heart(836, 488, 1.9, 14, 4.6)}<path d="M828 512Q800 508 792 526" fill="none" stroke="{deep}" stroke-width="4.200" stroke-linecap="round"/></g>
<g filter="url(#c)" fill="none" stroke="{rose}" stroke-width="3.300" stroke-linecap="round" stroke-linejoin="round">{ray}<path d="M47 {y1}Q50 {y1 - 5} 53 {y1}Q54 {y1 + 7} 46 {y1 + 7}Q38 {y1 + 5} 39 {y1 - 3}Q42 {y1 - 12} 52 {y1 - 11}Q62 {y1 - 8} 61 {y1 + 4}Q57 {y1 + 16} 44 {y1 + 15}Q36 {y1 + 13} 33 {y1 + 5}"/>
<path d="M27 {y2 + 13}Q17 {y2 + 11} 20 {y2 + 2}Q23 {y2 - 4} 30 {y2 - 3}Q31 {y2 - 12} 39 {y2 - 11}Q44 {y2 - 20} 52 {y2 - 13}Q61 {y2 - 16} 62 {y2 - 6}Q71 {y2 - 6} 71 {y2 + 1}Q76 {y2 + 8} 69 {y2 + 12}Q48 {y2 + 15} 27 {y2 + 13}Z"/>{star(34, y3 + 5, 12.500, -.15)}{star(60, y3 - 9, 10, .2)}{star(62, y3 + 15, 9.500, .1)}<path d="M52 {y4 - 19}Q30 {y4 - 22} 26 {y4 - 1}Q27 {y4 + 20} 47 {y4 + 20}Q55 {y4 + 20} 61 {y4 + 14}Q43 {y4 + 13} 42 {y4 - 1}Q43 {y4 - 13} 56 {y4 - 13}Q66 {y4 - 10} 67 {y4 + 1}Q69 {y4 - 17} 52 {y4 - 19}Z"/></g>
<g filter="url(#c)">{"".join(label(i, n) for i, n in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")))}</g><g fill="none" stroke="{rose}" stroke-width="2" stroke-dasharray="8 4">{cells}</g></svg>"""


# ---- small things of other windows
HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 60"><circle cx="30" cy="30" r="28" fill="#FC2966"/><path d="M47 6Q58 16 57 32" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".55"/><path d="M34 57.500Q58 53 70 49.500Q90 45.500 128 48Q176 52.500 208 49Q226 47 230 42L246 41.500Q238 51 212 53Q170 56 128 51.500Q92 48.500 74 52Q56 57 34 57.500Z" fill="#FC2966"/></svg>"""
BAR = "M14 3Q3 14 3 26Q3 39 17 49.500H447Q461 39 461 27Q461 14 450 4.500Z"  # the reading bar: a long shape with round ends, not quite straight; 464 x 53
BARBACK = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 476 65"><path d="{BAR}" fill="#484545" stroke="#484545" stroke-width="10" stroke-linejoin="round"/><path d="{BAR}" fill="#fff"/></svg>"""
BARFILL = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 476 65"><defs><clipPath id="b"><path transform="translate(9.500 2) scale(.959 .925)" d="{BAR}"/></clipPath></defs><g clip-path="url(#b)"><path d="M-6 -6H470V60H-6Z" fill="#FF4A00"/>{"".join(f'<path d="M{x + 30} -4H{x + 47}L{x + 17} 56H{x}Z" fill="#FFE6AC"/>' for x in (-22, 30, 86, 152, 206, 264, 320, 382, 434))}</g></svg>"""

'''
assert s.count('\nJOBS = {n:')==1
s=s.replace('\nJOBS = {n:', new+'\nJOBS = {n:')
s=s.replace('sk_phone=(phone(), 336, 532))','sk_phone=(phone(), 336, 532), sk_sheet=(sheet(), 1030, 614), sk_head=(HEAD, 288, 69), sk_bar=(BARBACK, 536, 73), sk_bar_in=(BARFILL, 536, 73))')
open(p,'w').write(s)
