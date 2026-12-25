"""The game's own interface, drawn again with smooth lines for the console's screen: the phone's icons, its body, signs, buttons, the shop's logo.

Everything here is drawn by hand after the look of the original (same colours, same shapes, bevelled tiles with cut corners); no picture of the game is
used. `python skin.py out` writes the SVG files and jobs.txt; render.js turns them into PNGs."""
import math, os, sys

W = "#fff"


def cut(x, y, w, h, c):  # a rectangle with cut corners
    return f"M{x + c} {y}H{x + w - c}L{x + w} {y + c}V{y + h - c}L{x + w - c} {y + h}H{x + c}L{x} {y + h - c}V{y + c}Z"


# ---- the tiles of the phone's apps, in the measures of the original: 64 x 61
def tile(bg, bevel, edge, motif, defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 61"><defs>{defs}<clipPath id="t"><path d="{cut(3, 3, 58, 55, 3)}"/></clipPath></defs>
<path d="{cut(.3, .3, 63.4, 60.4, 5.4)}" fill="#000" opacity=".30"/><path d="{cut(1.7, 1.7, 60.6, 57.6, 4)}" fill="{edge}"/>
<g clip-path="url(#t)"><path d="M0 0H64V61H0Z" fill="{bevel}"/><path d="M6.4 11L9.600 7.800H64V61H6.400Z" fill="{bg}"/>{motif}</g></svg>'''


def text(s, x, y, size, fill, font="PortUI", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" style="font-family:{font};font-weight:700;text-anchor:middle" fill="{fill}" {extra}>{s}</text>'


CALL = f'''<path d="M18.200 13.800L22 14Q26.900 17.200 26.700 21.600Q26.400 26.200 22.600 28.300Q25 36.500 34.200 39.600Q37 35.900 41 36.300Q46.800 39.200 49.900 43.900Q48.600 50.300 44 52.300L38 52.300Q14.600 45.800 11.400 29.300Q9.800 18.700 18.200 13.800Z" fill="{W}"/>
<g fill="none" stroke="{W}" stroke-width="3.500"><path d="M32.600 21.800A10.600 10.600 0 0 1 43 32.300"/><path d="M32.600 12.800A19.600 19.600 0 0 1 52.200 32.300"/></g>'''
CHAT = f'''<path d="M27.400 15.600Q27.600 9.400 33.600 9.400H49.600Q56.400 9.400 56.400 16.400V20.600Q56.400 25.400 52.600 25.600Q50.800 25.400 50.300 23.600Q48.700 17.800 42.400 17.500H27.400Z" fill="{W}"/>
<path d="M17.500 20H42.500Q51 20 51 28.500V36.700Q51 45.200 42.500 45.200H29.800Q24.600 51.600 14.600 52.800Q12 52.600 12.800 50.600Q16.400 48 16.900 45.200Q9 44.600 9 36.700V28.500Q9 20 17.500 20Z" fill="{W}"/>
<g fill="#AD5497"><circle cx="20" cy="32.500" r="3.300"/><circle cx="30" cy="32.500" r="3.300"/><circle cx="40" cy="32.500" r="3.300"/></g>'''
def slab(s, x, y, size, wide, c): return text(s, x, y, size, c, "Slab", f'textLength="{wide}" lengthAdjust="spacingAndGlyphs"')


def glued(s, x, y, size, wide, c): return slab(s, x, y, size, wide, c).replace("></text>", f'>{s}</text>').replace('<text ', f'<text stroke="{c}" stroke-width="1.800" stroke-linejoin="round" ', 1)


E_, D_, A_, Y_ = (16.500, 38, 37, 21), (26, 41.500, 35, 23), (44.500, 28.500, 34, 26), (45, 44.500, 34, 27)
SHOP = f'''<defs><clipPath id="d">{slab("d", *D_, W)}</clipPath><clipPath id="y">{slab("y", *Y_, W)}</clipPath></defs>{glued("E", *E_, "#F54C4C")}{glued("a", *A_, "#CFAA00")}{glued("d", *D_, "#0047BD")}
<g clip-path="url(#d)">{glued("E", *E_, "#4A63FF")}</g>{glued("y", *Y_, "#00A408")}<g clip-path="url(#y)">{glued("d", *D_, "#1D6A12")}</g>'''
GALLERY = '''<circle cx="47.500" cy="16.500" r="9.700" fill="#FF836D"/><path d="M0 44L15.300 28.800Q18 26.800 20.700 28.800L39.500 47.600L48.500 39.400L64 54V61H0Z" fill="#16589D"/><path d="M0 0H6.400V61H0Z" fill="#fff" opacity=".28"/>'''
LIPS = '''<path d="M7.400 31.200Q16 23 23.200 15.200Q28.800 9.600 35.600 10.600Q38.600 11.200 41 13.200Q43.600 10.800 47.400 10.800Q56 13 56.900 23Q58.200 31.500 55.400 39Q51.400 50.600 38.600 52.200Q29 52 20.600 43.600Q13.600 37 7.400 31.200Z" fill="#FF8C9C" stroke="#7D1733" stroke-width="1.500" stroke-linejoin="round"/>
<path d="M10.600 30.600Q18 24 25 16.800Q30.600 12 36 13.200Q39.500 14 41 16Q43.500 13.300 47 13.400Q53.500 15.200 54.600 23.400Q55 27 54.700 30Q50 30.800 47.600 29.200Q44.600 24.400 36.600 24.400Q28.400 24.600 24.600 29.800Q18 31.200 10.600 30.600Z" fill="#FFB8BE"/>
<path d="M13.400 33.200Q19.500 33.500 25 33.200Q28.500 38.400 36.500 38.300Q44.400 38.200 47.700 33.600Q51.500 33.800 54.400 33.200Q54.200 42 48.200 46.600Q41.800 50.800 34 49.600Q26.800 47.600 21.200 41.800Z" fill="#FFA0AC"/>
<path d="M8.600 31.400Q17 32.800 24 31.400Q28.200 25.800 36.500 25.600Q45 25.600 48 31.200Q52.500 32.300 56.600 31.300" fill="none" stroke="#A3233C" stroke-width="1.700"/><path d="M24.800 31.600Q28.800 26.800 36.500 26.700Q44.200 26.700 47.400 31.400Q44.400 36.800 36.500 36.800Q28.400 36.800 24.800 31.600Z" fill="#D3301F" stroke="#8B1624" stroke-width="1.100"/>
<g fill="#fff" stroke="#8B1624" stroke-width=".700" stroke-linejoin="round"><path d="M22.600 31.600L28.600 32L26.700 39.800Z"/><path d="M45.200 32L50 31.500L48.600 38.200Z"/></g>
<g stroke="#fff" stroke-width="1.300" stroke-linecap="round" opacity=".92"><path d="M28 18.800l-.800 2.600M31.400 16.800l-.400 3.800M35 16.600v3M38.400 17.800v2.400M45.600 17l.2 3M48.800 18.200l.500 2.600"/><path d="M30.600 42.200l.6 3.200M34.200 43.200l.4 4.200M38 43.400l.2 3.200M41.600 42.600l-.2 3.200M45 41.200l-.500 2.400"/></g>'''
PLAN = f'''<path d="M13.800 13.600H50.200Q55.400 13.600 55.400 18.800V46.200Q55.400 51.400 50.200 51.400H13.800Q8.600 51.400 8.600 46.200V18.800Q8.600 13.600 13.800 13.600Z" fill="{W}"/><path d="M12.600 26.200H51.400V46.800H12.600Z" fill="#C38710"/>
<g fill="{W}" stroke="#C38710" stroke-width="2"><rect x="16.900" y="7.800" width="9" height="14.600" rx="4.500"/><rect x="38.100" y="7.800" width="9" height="14.600" rx="4.500"/></g>'''
SPY = '''<path d="M22.800 15H41.200L43.800 19.400H20.200Z" fill="#000"/><rect x="9.400" y="18.200" width="45.200" height="27.200" rx="4.600" fill="#000"/><path d="M21.800 18.900H42.200" stroke="#B0B0B0" stroke-width=".900"/>
<g fill="none" stroke="#B0B0B0" stroke-width="1"><path d="M18.800 32.200Q24.600 23.400 32 23.400Q39.400 23.400 45.200 32.200Q39.400 41 32 41Q24.600 41 18.800 32.200Z"/></g><path d="M21.200 32.200Q26.200 25.400 32 25.400Q37.800 25.400 42.800 32.200Q37.800 39 32 39Q26.200 39 21.200 32.200Z" fill="#B0B0B0"/><path d="M32 25.200Q36.800 28.600 36.800 32.200Q36.800 35.800 32 39.200Q27.200 35.800 27.200 32.200Q27.200 28.600 32 25.200Z" fill="#000"/>'''
DEMON = '''<g fill="none" stroke="#4D1341" stroke-width="1.300" stroke-linecap="round"><path d="M22.600 23.400Q32 17.800 42.800 23.800"/><path d="M50.800 29.800Q54 41.400 42.400 45.400Q35.800 47.600 29.600 45"/><path d="M13.200 42Q8.800 33.600 13 28.600"/></g>
<path d="M14.200 37.200Q16.600 41 19.900 45.400H8.600Q12.400 41.400 14.200 37.200Z" fill="#4D1341"/><g fill="#30222F" stroke="#4D1341" stroke-width=".800" stroke-linejoin="round"><path d="M11.400 15.800Q13.600 21.400 21 25.600Q27 28.800 26.600 32.600Q25.600 36.800 20.900 36.200Q13.200 33.600 11.700 24.600Q10.900 19.800 11.400 15.800Z"/><path d="M54.600 15.800Q52.400 21.400 45 25.600Q35.400 29.200 34.800 33Q35.600 37 40.300 36.200Q51.400 34.200 54 25Q55.200 19.800 54.600 15.800Z"/></g>
<g stroke="#5B3A57" stroke-width="1" fill="none" stroke-linecap="round"><path d="M13.200 24.200l5-1.200M14.800 28.400l6.200-2.600M17.400 32.200l6.600-3.400"/><path d="M52.800 24.200l-5-1.200M51.200 28.400l-6.200-2.600M47.400 32.200l-6.600-3.200"/></g>'''


def word(s, line, stops, tilt, tall, top):  # the letters of "save" and "load": bands of colour that lean, dark outline
    g = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="w" gradientUnits="userSpaceOnUse" x1="32" y1="{top}" x2="{32 + tilt}" y2="44">{g}</linearGradient>', \
        text(s, 32, 43, 27, "url(#w)", "PortUI", f'textLength="50" lengthAdjust="spacingAndGlyphs" stroke="{line}" stroke-width="2.600" stroke-linejoin="round" paint-order="stroke" transform="translate(0 {43 - 43 * tall}) scale(1 {tall})"')


SAVE = word("save", "#184952", [(0, "#fff"), (.30, "#fff"), (.34, "#5FB4D9"), (.50, "#4C9FC6"), (.51, "#9AD2E8"), (.57, "#9AD2E8"), (.58, "#1B87A3"), (.74, "#1B87A3"), (.75, "#2486B9"), (.90, "#2486B9"), (.93, "#fff"), (1, "#fff")], 1.5, 1.86, 28.6)
LOAD = word("load", "#614242", [(0, "#FFD71F"), (.16, "#FFD71F"), (.18, "#fff"), (.36, "#fff"), (.40, "#F4BC78"), (.52, "#F4BC78"), (.53, "#FFE99B"), (.59, "#FFE99B"), (.60, "#C6734F"), (.76, "#C6734F"), (.77, "#FFD71F"), (.90, "#FFD71F"), (.93, "#fff"), (1, "#fff")], 1.8, 1.62, 22.4)


def gear():
    t = ""; r0, r1 = 15.6, 23.6
    for i in range(8):
        a = i * 45; t += f'<path transform="rotate({a})" d="M-5.200 {-r0 + 2.500}V{-r1 + .6}L-4 {-r1 - .6}H4L5.200 {-r1 + .6}V{-r0 + 2.500}Z"/>'
    return f'''<g transform="translate(32.500 32)"><g fill="#4284DA" stroke="#20426F" stroke-width="2.200" stroke-linejoin="round">{t}<circle r="{r0}"/></g><g fill="#4284DA">{t}<circle r="{r0}"/></g>
<clipPath id="g"><path d="M-30 -30H30V-14Q0 -6 -30 -3Z"/></clipPath><g clip-path="url(#g)" fill="#7EB6FF">{t}<circle r="{r0}"/></g><path d="M-13.400 -8Q-6 -14.600 2 -14.400Q9 -14 13.600 -7.600L6 -5.800Q3.600 -9 0 -9.200Q-5.500 -9.200 -8 -5.400Z" fill="#154F9B"/><path d="M14.600 -2.600L23 -4.400V3.200L15.400 .8Z" fill="#154F9B"/>
<g fill="#fff"><path d="M-3.800 21.600H4.600V23.400H-3.800Z" opacity=".9"/><path d="M-18.600 12.600L-13 17.600L-15.400 20.200L-20.600 14.800Z" opacity=".8"/><path d="M-15.200 -20.800L-20.400 -15.600L-19 -14.200L-13.800 -19.400Z" opacity=".85"/><path d="M-4.200 -23.300H4V-21.800H-4.200Z" opacity=".85"/></g>
<circle r="9.200" fill="#6E7693" stroke="#20426F" stroke-width="1.600"/></g>'''


GUIDE = f'''<path d="M32 17.600Q24 12.600 10.400 13.400V45.800Q24 45 32 50Q40 45 53.600 45.800V13.400Q40 12.600 32 17.600Z" fill="{W}"/><path d="M32 17.600V50" stroke="#2F2E3A" stroke-width="1.800"/><g stroke="#A9A8B8" stroke-width="2" stroke-linecap="round"><path d="M15 21.200q6-.2 11.400 1.800M15 27.400q6-.2 11.400 1.800M15 33.600q6-.2 11.400 1.800M15 39.800q6-.2 11.400 1.800"/></g>{text("?", 43, 41, 27, "#E0A800")}'''
REWIND = '''<g fill="none" stroke="#A9FFF9" stroke-width="4.200"><path d="M17.200 22.200A18 18 0 1 1 14.600 36.800"/></g><path d="M9.600 12.800L22.800 14.400L15.600 28.200Z" fill="#A9FFF9"/><path d="M32 23V33.400L38.800 37.600" fill="none" stroke="#fff" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>'''

# the companies of the share app, all of them made up (two of them from the game's shop)


TILES = {
    "app_call": tile("#4CBA47", "#84CF7C", "#BDFF94", CALL), "app_chat": tile("#AD5497", "#C689B7", "#F498FF", CHAT), "app_shop": tile("#D6EAE0", "#E8F4EE", "#FFFFFF", SHOP),
    "app_gallery": tile("#4DACFB", "#86C7FC", "#FFFFFF", GALLERY), "app_devil": tile("#F83472", "#FA739E", "#FF9DC9", LIPS), "app_plan": tile("#C38710", "#E7AA33", "#FFDF9C", PLAN),
    "app_spy": tile("#B0B0B0", "#DADADA", "#FFFFFF", SPY), "app_lilith": tile("#A31C8C", "#A44795", "#C07ABF", DEMON), "app_save": tile("#549BAD", "#89BAC6", "#B3FFF5", SAVE[1], SAVE[0]),
    "app_load": tile("#BAA246", "#CFBF7F", "#FFD71F", LOAD[1], LOAD[0]), "app_settings": tile("#6E7693", "#9BA0B4", "#A9ABB6", gear()), "app_guide": tile("#2F2E3A", "#5C5B69", "#FAED45", GUIDE),
    "app_rewind": tile("#3C3B56", "#66658A", "#A9FFF9", REWIND), "app_hints": tile("#F08A2C", "#F5AF6E", "#FFE9A8", ""), "app_stocks": tile("#17464A", "#437A7C", "#8DFFD9", ""),}


# ---- the tiles of the apps that are new on this console
# the quick panel's
TILES.update({"app_weather": tile("#3E8FE0", "#7DB7F0", "#D6EEFF", ""), "app_tasks": tile("#E8628C", "#F292B0", "#FFD9E4", ""), "app_bank": tile("#3E9A62", "#7BBD93", "#D2FFE0", ""), "app_gear": tile("#3B74B5", "#7FA8D6", "#D5E6FB", ""),
    "app_arcade": tile("#2B2258", "#5E5490", "#C9B8FF", ""), "app_capsule": tile("#F7B52C", "#FBD27C", "#FFF3CF", ""), "app_lucky": tile("#C2342E", "#DA7571", "#FFD0C4", ""), "app_trophy": tile("#34406E", "#6C779E", "#D5DEFF", ""), "app_music": tile("#A63D9E", "#C67DC1", "#FFC9F8", ""),
    "app_photo": tile("#2A97A5", "#71BDC6", "#D2F7FB", ""), "app_names": tile("#A765C8", "#C899DE", "#F3DCFF", ""), "app_night": tile("#1F2C57", "#5A6690", "#C9D6FF", ""), "app_pause": tile("#D63C74", "#E67FA5", "#FFD3E2", ""), "app_log": tile("#8A5A34", "#B18C6E", "#FFE4C4", "")})


# ---- signs and buttons
TIPS = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 48"><path d="{cut(1, 1, 70, 46, 4.500)}" fill="#fff"/><path d="{cut(3.200, 3.200, 65.600, 41.600, 3.200)}" fill="#A63D7A"/><path d="{cut(5, 5, 62, 34.500, 2.400)}" fill="#FF79C7"/><path d="M7.400 5H64.600L67 7.400V9.400H5V7.400Z" fill="#F9BDE0"/><path d="M5 9.400H7.600V36H5Z" fill="#F9BDE0"/><path d="M4 41.600H68" stroke="#830035" stroke-width="1.800"/>
{text("TIPS", 36.200, 32, 25, "#A63D7A", "PortUI", 'textLength="50" lengthAdjust="spacingAndGlyphs" stroke="#A63D7A" stroke-width=".8"')}</svg>'''
DRAWER = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 60"><g stroke-linejoin="round"><path d="M6 14.500L31 5L60 12.500V44L39 55.500L6 46Z" fill="#fff" stroke="#fff" stroke-width="5"/><path d="M6 14.500L31 5L60 12.500L39 21.500Z" fill="#76504A" stroke="#554340" stroke-width="1.600"/><path d="M12 14.200L31 7.200L40 9.400" fill="none" stroke="#C4B0A0" stroke-width="1.800"/>
<path d="M6 14.500L39 21.500V55.500L6 46Z" fill="#937975" stroke="#554340" stroke-width="1.600"/><path d="M39 21.500L60 12.500V44L39 55.500Z" fill="#A08782" stroke="#554340" stroke-width="1.600"/><path d="M40.600 24L58.400 16.200" stroke="#C4B0A0" stroke-width="1.500"/>
<path d="M3 24.500L31 31.500V47.500L3 39.500Z" fill="#937975" stroke="#554340" stroke-width="1.800"/><path d="M3 24.500L8 20.200L37 26.800L31 31.500Z" fill="#554340" stroke="#554340" stroke-width="1.600"/><path d="M31 31.500L37 26.800V42.600L31 47.500Z" fill="#76504A" stroke="#554340" stroke-width="1.600"/><path d="M4.600 26.600L29.600 32.800" stroke="#C4B0A0" stroke-width="1.300"/>
<path d="M10.600 32.600Q16.400 37.400 23.200 35.800" fill="none" stroke="#554340" stroke-width="3.600" stroke-linecap="round"/><path d="M10.800 31.800Q16.400 36.200 23 34.900" fill="none" stroke="#C4B0A0" stroke-width="1.200" stroke-linecap="round"/></g></svg>'''
COIN = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 51"><path d="M24 .8C37.500 .8 47.200 10.600 47.200 25V27.600C46.600 41 37 50.200 24 50.200S1.400 41 .8 27.600V25C.8 10.600 10.500 .8 24 .8Z" fill="#321608"/><path d="M2.400 26C3.400 39.800 12.400 48.700 24 48.700S44.600 39.800 45.600 26Z" fill="#6C371C"/><circle cx="24" cy="23.700" r="21.700" fill="#FFAE42"/>
<path d="M2.800 28C5 39.500 13.600 45.400 24 45.400S43 39.500 45.200 28C41 36.500 33 39.800 24 39.800S7 36.500 2.800 28Z" fill="#FFCA41"/><path d="M4.200 16C7.200 7 15 2 24 2C28.600 2 32.600 3.200 36 5.300C27 3.800 13.500 6.200 4.200 16Z" fill="#FDD59F"/><circle cx="24" cy="23.400" r="16.600" fill="#CC8B35"/>
<g fill="none" stroke-linecap="butt"><path d="M32.200 18.200Q32 14.800 28 14.800H20.600Q15.600 14.800 15.600 19.200T20.400 23.600H27.800Q32.600 23.600 32.600 28T27.800 32.400H20Q15.600 32.400 15.400 28.800" stroke="#FFAE42" stroke-width="3.800"/><path d="M24 9.400V37.600" stroke="#FFAE42" stroke-width="3.600"/><path d="M16 17.400Q16.600 14 20.600 13.600H28.200" stroke="#FDD59F" stroke-width="1.300"/><path d="M22.900 9.400V13" stroke="#FDD59F" stroke-width="1.400"/></g></svg>'''
NEWS = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 78"><path d="M12 2.500C18.600 2.500 22 7.500 21.400 14L17.400 50.500Q16.600 55 12 55T6.600 50.500L2.600 14C2 7.500 5.400 2.500 12 2.500Z" fill="#FFAA00" stroke="#A86A00" stroke-width="2"/><circle cx="12" cy="67.500" r="7.600" fill="#FFAA00" stroke="#A86A00" stroke-width="2"/><path d="M7.600 9Q9 6.400 12 6.200" fill="none" stroke="#FFE1A0" stroke-width="2.400" stroke-linecap="round"/></svg>'


def cross_disc(ring, face, x, shade, edge):
    bar = '<path id="b" d="M-24 -8.500H24Q31 -8.500 31 0T24 8.500H-24Q-31 8.500 -31 0T-24 -8.500Z"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 106 106"><circle cx="53" cy="53" r="52.500" fill="{ring}"/><circle cx="53" cy="53" r="43" fill="{face}"/><path d="M53 12A41 41 0 0 1 91 38" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>
<g transform="translate(53 56)" fill="{shade}" stroke="{edge}" stroke-width="5" stroke-linejoin="round"><g transform="rotate(45)">{bar}</g><g transform="rotate(-45)">{bar}</g></g><g transform="translate(53 52)" fill="{x}"><g transform="rotate(45)">{bar}</g><g transform="rotate(-45)">{bar}</g></g></svg>'''


SHUT = cross_disc("#020B0C", "#B6EDF5", "#F9947B", "#D25739", "#893825")
SHUT_PINK = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 73 73"><circle cx="36.500" cy="36.500" r="36" fill="#FF84A8"/><g fill="{W}"><path d="M28.500 16.800Q33.200 14.400 35 18.400Q41.600 34 52.500 47.200Q51.400 50.600 45.400 49.600Q33.600 36 28.500 16.800Z"/><path d="M53.400 14.600Q58.600 14.200 59.600 17.600Q40.400 33.600 25.400 55.200Q21.600 58.800 17.600 55.600Q17.200 51.400 21.800 47.200Q36.500 30 53.400 14.600Z"/></g></svg>'''
LOGO = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 344 124"><path d="M60 26H282Q334 26 334 71T282 116H60Q10 116 10 71T60 26Z" fill="#FF84A8" stroke="#FF84A8" stroke-width="16"/><path d="M34 17L64 24L70 36" fill="none" stroke="#FF84A8" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/><path d="M60 26H282Q334 26 334 71T282 116H60Q10 116 10 71T60 26Z" fill="#fff"/>
<g fill="none" stroke="#FF84A8" stroke-width="4.600" stroke-linecap="round" stroke-linejoin="round"><path d="M36 19L52 22.500L61 95H128"/><path d="M53.500 31L137 40L128 83H60"/><path d="M57 57.500H132.500M73.500 33.500L77 83M95 35.500L95.500 83M116.500 38L112.500 83"/></g><circle cx="36" cy="19" r="6.500" fill="#fff" stroke="#FF84A8" stroke-width="4"/>
<g fill="#FF84A8" stroke="#fff" stroke-width="4"><circle cx="66" cy="106" r="12"/><circle cx="118" cy="107" r="10.500"/></g>
<g style="font-family:PortUI;font-weight:900" font-size="66" stroke-width="3.500" stroke-linejoin="round"><text x="150" y="95" fill="#FF3300" stroke="#FF3300" textLength="31" lengthAdjust="spacingAndGlyphs">E</text><text x="187" y="95" fill="#0096FF" stroke="#0096FF" textLength="40" lengthAdjust="spacingAndGlyphs">D</text><text x="230" y="95" fill="#FF9900" stroke="#FF9900" textLength="44" lengthAdjust="spacingAndGlyphs">A</text><text x="274" y="95" fill="#66CC33" stroke="#66CC33" textLength="41" lengthAdjust="spacingAndGlyphs">Y</text></g></svg>'''
SOLD = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><circle cx="60" cy="60" r="58" fill="#6A6A6A" opacity=".93"/><circle cx="60" cy="60" r="50" fill="none" stroke="#E8E8E8" stroke-width="3.500"/><g transform="rotate(-17 60 60)"><path d="M4 43H116V77H4Z" fill="#6A6A6A"/><path d="M9 43H111M9 77H111" stroke="#E8E8E8" stroke-width="3"/>{text("SOLD OUT", 60, 69.500, 26, "#F4F4F4", "PortUI", 'textLength="96" lengthAdjust="spacingAndGlyphs"')}</g></svg>'''
TXT = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 70 52"><path d="{cut(2.500, 2.500, 65, 47, 5)}" fill="#fff" stroke="#8F8F8F" stroke-width="3.200"/><path d="M5 5L35 27L65 5" fill="none" stroke="#C4C4C4" stroke-width="3"/>{text("TXT", 35, 40.500, 28, "#8F8F8F", "PortUI", 'stroke="#fff" stroke-width="5" paint-order="stroke" stroke-linejoin="round"')}</svg>'''


# ---- the phone: black glass between two bands of steel; the screen is a hole. 336 x 532
def phone(w=336, h=532):
    def rr(x, y, a, b, r): return f"M{x + r} {y}H{x + a - r}Q{x + a} {y} {x + a} {y + r}V{y + b - r}Q{x + a} {y + b} {x + a - r} {y + b}H{x + r}Q{x} {y + b} {x} {y + b - r}V{y + r}Q{x} {y} {x + r} {y}Z"
    sx, sy, sw, sh = 16, 25, w - 32, h - 70; hole = rr(sx, sy, sw, sh, 9)
    glints = f'<g fill="#C9C9C9"><path d="M0 120L30 88V210L0 242Z"/><path d="M0 330L30 298V322L0 354Z"/><path d="M{w - 30} 392L{w} 360V456L{w - 30} 488Z"/><path d="M{w - 30} 70L{w} 38V66L{w - 30} 98Z"/><path d="M96 {h - 60}H128L96 {h}H64Z"/><path d="M150 {h - 60}H252L220 {h}H118Z"/></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4F4F4"/><stop offset=".05" stop-color="#BDBDBD"/><stop offset=".10" stop-color="#4A4A4A"/><stop offset=".90" stop-color="#3C3C3C"/><stop offset=".96" stop-color="#9A9A9A"/><stop offset="1" stop-color="#D8D8D8"/></linearGradient>
<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#555"/><stop offset=".12" stop-color="#8E8E8E"/><stop offset=".88" stop-color="#6E6E6E"/><stop offset="1" stop-color="#7B7B7B"/></linearGradient>
<clipPath id="side"><path clip-rule="evenodd" d="M9 62Q9 40 22 27H{w - 22}Q{w - 9} 40 {w - 9} 62V{h - 58}Q{w - 9} {h - 34} {w - 26} {h - 24}H26Q9 {h - 34} 9 {h - 58}Z"/></clipPath><mask id="m"><path d="M0 0H{w}V{h}H0Z" fill="#fff"/><path d="{hole}" fill="#000"/></mask></defs>
<g mask="url(#m)"><path d="{rr(0, 0, w, h, 44)}" fill="#050506"/><path d="{rr(3.500, 3.500, w - 7, h - 7, 41)}" fill="none" stroke="url(#rim)" stroke-width="3"/><path d="M34 6.500H{w - 34}" stroke="#fff" stroke-width="2.600" stroke-linecap="round"/><path d="M15 27Q19 17 27 11.500M{w - 15} 27Q{w - 19} 17 {w - 27} 11.500" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".9"/><path d="M15 {h - 27}Q19 {h - 17} 27 {h - 11.500}M{w - 15} {h - 27}Q{w - 19} {h - 17} {w - 27} {h - 11.500}" fill="none" stroke="#fff" stroke-width="2.600" stroke-linecap="round" opacity=".6"/>
<g clip-path="url(#side)"><path d="M0 0H{w}V{h}H0Z" fill="url(#steel)"/>{glints}<path d="M0 0H{w}V25H0Z" fill="#050506"/></g><path d="M9.500 64V{h - 62}M{w - 9.500} 64V{h - 62}" stroke="#E6E6E6" stroke-width="1.200" opacity=".7"/>
<path d="{rr(sx - 3, sy - 3, sw + 6, sh + 6, 11)}" fill="#050506"/><rect x="{w / 2 - 26}" y="13" width="52" height="4.500" rx="2.200" fill="#2C2C2E"/><circle cx="{w / 2 + 40}" cy="15.200" r="3" fill="#24304A"/></g></svg>'''


# ---- the planner: the game's sheet with the cat's ears, wider, for this screen. 896 x 534; the days' columns begin at x 94 and are 110 wide, the parts of the day at y 156 and are 75 high
def sheet(w=896, h=534):
    edge, deep, paper, rose = "#EBC1D0", "#D98FA8", "#FBF6F7", "#D999AE"; x0, y0, cw, ch = 94, 156, 110, 75
    side = "".join(f'<circle cx="{x}" cy="{y}" r="7.500"/>' for x in (16, w - 16) for y in range(120, 462, 26))
    cells = "".join(f'<rect x="{x0 + i * cw + 2}" y="{y0 + k * ch + 2}" width="{cw - 4}" height="{ch - 4}"/>' for i in range(7) for k in range(4))
    def heart(x, y, s, turn, line=0): return f'<path transform="translate({x} {y}) rotate({turn}) scale({s})" d="M0 10C-14 0 -12 -12 -5 -12C-1.500 -12 0 -9 0 -6.500C0 -9 2 -12.500 6 -12C13 -11.500 13 0 0 10Z" ' + (f'fill="none" stroke="{deep}" stroke-width="{line / s}" stroke-linejoin="round"/>' if line else f'fill="{deep}"/>')
    def label(i, s): x = x0 + (i + .5) * cw; k = (i * 7) % 5 - 2; return f'<path transform="translate({x} 122) rotate({k * .5})" d="M-47 -7Q-44 -13 -30 -12L-28 -15Q4 -17 20 -13L31 -14Q42 -12 39 -8L48 -7Q53 -2 45 3L49 8Q44 13 28 11L20 14Q-6 16 -24 12L-40 13Q-51 11 -45 6L-53 3Q-54 -4 -47 -7Z" fill="{rose}"/>'
    def name(i, s): return text(s, x0 + (i + .5) * cw, 130, 23, "#fff", "PortBrush", 'stroke="#A85570" stroke-width="3.600" paint-order="stroke" stroke-linejoin="round" letter-spacing=".6"')
    days = tuple(enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")))
    ray = "".join(f'<path d="M{47 + math.cos(a) * 21.500:.1f} {y0 + ch / 2 + math.sin(a) * 21.500:.1f}L{47 + math.cos(a) * l:.1f} {y0 + ch / 2 + math.sin(a) * l:.1f}"/>' for a, l in ((i * math.pi / 6 + .1, 27 + (i * 5 % 4) * 1.500) for i in range(12)))
    def star(x, y, r, t): return '<path d="M' + "L".join(f"{x + math.sin(t + i * math.pi / 5) * (r if i % 2 == 0 else r * .5):.1f} {y - math.cos(t + i * math.pi / 5) * (r if i % 2 == 0 else r * .5):.1f}" for i in range(10)) + 'Z"/>'
    y1, y2, y3, y4 = (y0 + ch * (k + .5) for k in range(4)); ear = "M6 104Q10 44 46 5Q50 1 56 4Q176 28 246 70L246 130H6Z"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="1" stdDeviation="3" flood-color="#000" flood-opacity=".75"/></filter>
<filter id="c" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".16" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="3.400" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
<g filter="url(#s)" fill="{edge}"><path d="{ear}"/><path transform="translate({w} 0) scale(-1 1)" d="{ear}"/><path d="M6 100Q120 62 {w / 2} 50Q{w - 120} 62 {w - 6} 100V{h - 5}H6Z"/></g>
<path d="M16 106Q{w / 2 - 190} 74 {w / 2} 74Q{w / 2 + 190} 74 {w - 16} 106V464H16Z" fill="{paper}"/><g fill="{edge}">{side}</g>
<g filter="url(#c)">{heart(62, 42, 1.75, -14, 4.6)}{heart(118, 60, .95, 12)}{heart(66, 492, 1.55, 8)}{heart(118, 480, .8, -12)}{heart(836, 488, 1.9, 14, 4.6)}<path d="M831 506Q826 521 808 524Q792 525 800 515Q820 503 852 511" fill="none" stroke="{deep}" stroke-width="4.200" stroke-linecap="round"/></g>
<g transform="translate(10.500 0)" filter="url(#c)" fill="none" stroke="{rose}" stroke-width="3.300" stroke-linecap="round" stroke-linejoin="round">{ray}<path d="M47 {y1}Q50 {y1 - 5} 53 {y1}Q54 {y1 + 7} 46 {y1 + 7}Q38 {y1 + 5} 39 {y1 - 3}Q42 {y1 - 12} 52 {y1 - 11}Q62 {y1 - 8} 61 {y1 + 4}Q57 {y1 + 16} 44 {y1 + 15}Q36 {y1 + 13} 33 {y1 + 5}"/>
<path d="M27 {y2 + 13}Q17 {y2 + 11} 20 {y2 + 2}Q23 {y2 - 4} 30 {y2 - 3}Q31 {y2 - 12} 39 {y2 - 11}Q44 {y2 - 20} 52 {y2 - 13}Q61 {y2 - 16} 62 {y2 - 6}Q71 {y2 - 6} 71 {y2 + 1}Q76 {y2 + 8} 69 {y2 + 12}Q48 {y2 + 15} 27 {y2 + 13}Z"/>{star(34, y3 + 5, 12.500, -.15)}{star(60, y3 - 9, 10, .2)}{star(62, y3 + 15, 9.500, .1)}<path d="M52 {y4 - 19}Q30 {y4 - 22} 26 {y4 - 1}Q27 {y4 + 20} 47 {y4 + 20}Q55 {y4 + 20} 61 {y4 + 14}Q43 {y4 + 13} 42 {y4 - 1}Q43 {y4 - 13} 56 {y4 - 13}Q66 {y4 - 10} 67 {y4 + 1}Q69 {y4 - 17} 52 {y4 - 19}Z"/></g>
<g filter="url(#c)">{"".join(label(*d) for d in days)}</g>{"".join(name(*d) for d in days)}<g fill="none" stroke="{rose}" stroke-width="2" stroke-dasharray="8 4">{cells}</g></svg>"""


# ---- small things of other windows
HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 60"><circle cx="30" cy="30" r="28" fill="#FC2966"/><path d="M47 6Q58 16 57 32" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".55"/><path d="M34 57.500Q58 53 70 49.500Q90 45.500 128 48Q176 52.500 208 49Q226 47 230 42L246 41.500Q238 51 212 53Q170 56 128 51.500Q92 48.500 74 52Q56 57 34 57.500Z" fill="#FC2966"/></svg>"""
BAR = "M14 3Q3 14 3 26Q3 39 17 49.500H447Q461 39 461 27Q461 14 450 4.500Z"  # the reading bar: a long shape with round ends, not quite straight; 464 x 53
BARBACK = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 476 65"><path d="{BAR}" fill="#484545" stroke="#484545" stroke-width="10" stroke-linejoin="round"/><path d="{BAR}" fill="#fff"/></svg>"""
BARFILL = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 476 65"><defs><clipPath id="b"><path transform="translate(9.500 2) scale(.959 .925)" d="{BAR}"/></clipPath></defs><g clip-path="url(#b)"><path d="M-6 -6H470V60H-6Z" fill="#FF4A00"/>{"".join(f'<path d="M{x + 30} -4H{x + 47}L{x + 17} 56H{x}Z" fill="#FFE6AC"/>' for x in (-22, 30, 86, 152, 206, 264, 320, 382, 434))}</g></svg>"""


# ---- the stories: the frame around a portrait, the ribbons, the black heart beside a name and the white ornament, in the measures of the original
GLOW = '<filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{}"/></filter>'
def heart2(cx, cy, w, h): return f'M{cx} {cy - h * .27}C{cx - w * .12} {cy - h * .47} {cx - w * .27} {cy - h * .53} {cx - w * .36} {cy - h * .47}C{cx - w * .53} {cy - h * .38} {cx - w * .55} {cy - h * .12} {cx - w * .42} {cy + h * .06}C{cx - w * .30} {cy + h * .24} {cx - w * .08} {cy + h * .36} {cx} {cy + h * .53}C{cx + w * .08} {cy + h * .36} {cx + w * .30} {cy + h * .24} {cx + w * .42} {cy + h * .06}C{cx + w * .55} {cy - h * .12} {cx + w * .53} {cy - h * .38} {cx + w * .36} {cy - h * .47}C{cx + w * .27} {cy - h * .53} {cx + w * .12} {cy - h * .47} {cx} {cy - h * .27}Z'
FRAME = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 306 298"><defs>{GLOW.format(4)}<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#23232B" stop-opacity=".25"/><stop offset=".40" stop-color="#101014" stop-opacity=".62"/><stop offset=".72" stop-color="#050507" stop-opacity=".95"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity=".34"/></linearGradient></defs><path d="M8 300V7H298V300" fill="none" stroke="#fff" stroke-width="7" filter="url(#g)" opacity=".85"/><path d="M8 7H298V300H8Z" fill="url(#d)"/><path d="M8 300V7H298V300" fill="none" stroke="#fff" stroke-width="2.600" opacity=".9"/>
<g fill="none" stroke="url(#l)" stroke-width="5"><path d="{heart2(153, 158, 242, 198)}"/><path d="{heart2(153, 158, 150, 116)}"/></g><g fill="none" stroke="#fff" stroke-width="4.200"><path d="M16 58V16H58M248 16H290V58M16 250V291H58M248 291H290V250"/></g></svg>"""
EMBLEM = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 76 76"><defs>{GLOW.format(2.4)}</defs><g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round"><g id="e" stroke-width="4.300"><path d="M38 20C34 11 24 6 16 10C6 15 5 27 12 36C18 43 27 45 31 50C33 55 27 58 24 54"/><path d="M38 20C42 11 52 6 60 10C70 15 71 27 64 36C58 43 49 45 45 50C43 55 49 58 52 54"/><path d="M38 28C35 21 27 19 23 24C19 31 27 38 38 45C49 38 57 31 53 24C49 19 41 21 38 28Z" stroke-width="3.600"/><path d="M38 34.500L31.500 28.500M38 34.500L44.500 28.500" stroke-width="3.200"/></g><use href="#e" filter="url(#g)" opacity=".55"/></g><g fill="#fff"><circle cx="12" cy="49" r="3.200"/><circle cx="64" cy="49" r="3.200"/><circle cx="25" cy="65" r="3.100"/><circle cx="51" cy="65" r="3.100"/><circle cx="38" cy="71" r="3.100"/></g></svg>"""
RIB = "M9 8.500Q9 6 12 7L80.500 30L149 7Q152 6 152 8.500V71Q152 73.500 149.500 73.500H11.500Q9 73.500 9 71Z"
RIBBON = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 161 82"><defs>{GLOW.format(3.2)}<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4C4C4E"/><stop offset=".48" stop-color="#0B0B0C"/><stop offset="1" stop-color="#000"/></linearGradient></defs><path d="{RIB}" fill="#fff" stroke="#fff" stroke-width="5" filter="url(#g)" opacity=".7"/><path d="{RIB}" fill="url(#k)"/></svg>"""
RIBBON_ON = RIBBON.replace('stop-color="#4C4C4E"', 'stop-color="#FFC4D4"').replace('stop-color="#0B0B0C"', 'stop-color="#FF9EB8"').replace('stop-color="#000"', 'stop-color="#F7809F"')
NAMEHEART = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 68 60"><defs>{GLOW.format(2.6)}<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A6C7A"/><stop offset=".55" stop-color="#26262C"/><stop offset="1" stop-color="#000"/></linearGradient></defs><path d="{heart2(34, 30, 52, 45)}" fill="#fff" stroke="#fff" stroke-width="4" filter="url(#g)" opacity=".9"/><path d="{heart2(34, 30, 52, 45)}" fill="url(#k)"/></svg>"""


# ---- the round keys the ride's page explains (white with a dark line, seen a little from above; the lit one is pink), and the white house that leads home
HOUSE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 129 115"><path d="M49 0H68.500L117 48V58L113.500 61.500H100V95L93 102H23.500L17 95V61.500H3L0 58V48ZM53 15L16 52H28V89L31 92H85.500L89 89V52H101.500L64 15Z" fill="none" stroke="#17131F" stroke-opacity=".72" stroke-width="9" stroke-linejoin="round"/><path d="M53 15L16 52H28V89L31 92H85.500L89 89V52H101.500L64 15Z" fill="#2E2B3C" fill-opacity=".78"/><path fill-rule="evenodd" d="M49 0H68.500L117 48V58L113.500 61.500H100V95L93 102H23.500L17 95V61.500H3L0 58V48ZM53 15L16 52H28V89L31 92H85.500L89 89V52H101.500L64 15Z" fill="#FBFAF7"/></svg>"""


PLAIN = "hints stocks weather tasks bank gear arcade capsule lucky trophy music photo names night pause log".split()  # tiles whose motif is one of goods.APPS, put on by make_pack.py: they are made in the size in which they are shown
JOBS = {n: (s, *((72, 69) if n[4:] in PLAIN else (96, 92))) for n, s in TILES.items()}
JOBS.update(sk_tips=(TIPS, 90, 60), sk_drawer=(DRAWER, 80, 75), sk_coin=(COIN, 64, 68), sk_news=(NEWS, 20, 65), sk_shut=(SHUT, 72, 72), sk_shut_pink=(SHUT_PINK, 66, 66), sk_logo=(LOGO, 300, 108), sk_sold=(SOLD, 92, 92), sk_txt=(TXT, 78, 58), sk_phone=(phone(), 336, 532), sk_sheet=(sheet(), 1030, 614), sk_head=(HEAD, 288, 69), sk_bar=(BARBACK, 536, 73), sk_bar_in=(BARFILL, 536, 73), sk_frame=(FRAME, 184, 179), sk_heart=(EMBLEM, 48, 48), sk_ribbon=(RIBBON, 100, 51), sk_ribbon_on=(RIBBON_ON, 100, 51), sk_name=(NAMEHEART, 44, 39), sk_house=(HOUSE, 116, 103))

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "jobs.txt"), "a") as f:
        for n, (s, w, h) in JOBS.items():
            open(os.path.join(out, n + ".svg"), "w").write(s); f.write(f"{n} {w} {h}\n")
    print(len(JOBS), "drawings in the game's style")
