import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
P='/home/user/ntraholic-vita-port/port/'
# ---- art: no third star at the moon; tiles of the new apps get a drawing on the sprites' grid; keys for the thumbs
sub('art/goods.py','[s.fill(star5(x, y, r), GOLD[0]) if False else s.part(s.poly([(x, y - r), (x + r * .35, y - r * .35), (x + r, y), (x + r * .35, y + r * .35), (x, y + r), (x - r * .35, y + r * .35), (x - r, y), (x - r * .35, y - r * .35)]), WHITE[0]) for x, y, r in ((36, 9, 7), (39, 27, 4.5))]','s.part(s.poly([(36, 2), (38.5, 6.5), (43, 9), (38.5, 11.5), (36, 16), (33.5, 11.5), (29, 9), (33.5, 6.5)]), WHITE[0])')
f=P+'art/skin.py'; s=open(f).read()
def tile_(n):
    global s; m=re.search(r'"app_%s": tile\(("#[0-9A-F]{6}", "#[0-9A-F]{6}", "#[0-9A-F]{6}"), [A-Z]+\)'%n,s); assert m,n; s=s.replace(m.group(0),'"app_%s": tile(%s, "")'%(n,m.group(1)))
NEW='hints stocks weather tasks bank gear arcade capsule lucky trophy music photo names night pause log'.split()
for n in NEW: tile_(n)
s,k=re.subn(r'\n?    "st_bull": tile\(.*?\n    "st_dream": tile\([^\n]*?"st_ramen": tile\([^)]*\)','',s,flags=re.S); print('firm tiles',k)
i=s.index('sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import toys'); j=s.index('TILES.update({"app_weather"'); s=s[:i]+s[j:]
s=s.replace('JOBS = {n: (s, 96, 92) for n, s in TILES.items()}','PLAIN = "%s".split()  # tiles whose motif is one of goods.APPS, put on by make_pack.py: they are made in the size in which they are shown\nJOBS = {n: (s, *((72, 69) if n[4:] in PLAIN else (96, 92))) for n, s in TILES.items()}'%' '.join(NEW))
s,k=re.subn(r'sk_key=\(key\([^)]*\), 128, 136\), sk_key_lit=\(key\([^)]*\), 128, 136\), ','',s); assert k==1; open(f,'w').write(s)
f=P+'art/pixel.py'; s=open(f).read()
s=s.replace('if __name__ == "__main__":','''# the keys of the port on the ride's page (two screen pixels per cell) and under the thumbs (three), with their signs
HAND = ["....##......", "....##......", "....##......", "....##.##...", "....##.##.#.", ".##.##.##.##", ".##.########", "..##########", "..#########.", "...########.", "...#######..", "....######.."]
FAST = ["##...##....", "###..###...", "####.####..", "##########.", "###########", "##########.", "####.####..", "###..###...", "##...##...."]
DIAL = ["....#####....", "..##..#..##..", ".#.........#.", ".#.#.....#.#.", "#....#......#", "#.....#.....#", "#.....##....#", "##....##...##", "#############"]
DOWN = [".#########.", ".#########.", "..#######..", "...#####...", "....###....", ".....#....."]
SIGNS = {"tap": HAND, "fast": FAST, "speed": DIAL, "l": L_, "r": R_, "down": DOWN, "up": DOWN[::-1], "left": ["".join(r[y] for r in DOWN[::-1]) for y in range(11)], "right": ["".join(r[y] for r in DOWN) for y in range(11)]}


def sign_key(rows): w, h = 24, 26; a = np.array([[c == "#" for c in r] for r in rows]); return key(disc(w, h, 12, 10, 10), text(rows, w, h, 12 - a.shape[1] // 2, 10 - a.shape[0] // 2))


def round_key(r, face, low, rim):  # in full colours: the pen, the face with a darker lower edge, the rim below
    w, h = 2 * r + 4, 2 * r + 7; c = r + 2; f = disc(w, h, c, c, r); b = f | shift(f, 0, 1) | shift(f, 0, 2) | shift(f, 0, 3); a = np.zeros((h, w, 4), np.uint8)
    a[grow(b)] = (*PEN, 255); a[b] = (*rim, 255); a[f] = (*face, 255); a[f & ~shift(f, 0, -2)] = (*low, 255); return a


PEN = (34, 32, 52); JOBS.update({"kx_" + k: (sign_key(v), WHITE, 2) for k, v in SIGNS.items()}); JOBS.update({"kx_" + k: (button(k), WHITE, 2) for k in ("cross", "circle", "triangle", "square")})
JOBS.update({"ks_" + k: (np.array([[c == "#" for c in r] for r in v]), PEN, 3) for k, v in SIGNS.items()}); FULL = {f"key_{n}{e}": round_key(r, *c) for n, r in (("big", 16), ("small", 12)) for e, c in (("", ((241, 241, 246), (197, 199, 210), (157, 157, 170))), ("_lit", ((234, 150, 186), (205, 105, 150), (150, 66, 108))))}

if __name__ == "__main__":''',1)
s=s.replace('    print(len(JOBS), "pixel drawings")','    for n, a in FULL.items(): Image.fromarray(a.repeat(3, 0).repeat(3, 1)).save(os.path.join(out, n + ".png"))\n    print(len(JOBS) + len(FULL), "pixel drawings")'); open(f,'w').write(s)
f=P+'art/make_pack.py'; s=open(f).read()
def one(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
one('import brush, games, goods, outdoors, props, skin, tabletop, toys','import brush, games, goods, outdoors, pixel, props, skin, tabletop'); one('*skin.JOBS, *toys.JOBS)]','*skin.JOBS, *(n for n in pixel.JOBS if n[0] == "k"), *pixel.FULL)]'); one('; subprocess.run([sys.executable, "-I", os.path.join(HERE, "toys.py"), tmp], check=True)','')
one('    table, body, at = [], [], 0\n','''    for n in goods.APPS:  # the drawing of an app on its tile; both have the size in which the phone shows them
        t, m = Image.open(os.path.join(tmp, f"app_{n}.png")).convert("RGBA"), small.pop("mo_" + n); pics.pop("mo_" + n); t.alpha_composite(m.convert("RGBA"), (39 - m.width // 2, 37 - m.height // 2)); pics["app_" + n] = t
    table, body, at = [], [], 0
'''); one('name[:3] not in ("px_", "pk_")','name[:3] not in ("px_", "pk_", "kx_", "ks_", "key")'); open(f,'w').write(s)
# ---- the signs of the font become small drawings wherever the page belongs to the game
sub('engine/vui.cpp','void ui_icon(char32_t i, float x, float y, float px, Ink c) { px = roundf(px); if (!(c >> 24) || gone()) return;','bool sk_sign(char32_t i, float x, float y, float px, Ink c); void ui_icon(char32_t i, float x, float y, float px, Ink c) { px = roundf(px); if (!(c >> 24) || gone()) return; if (ui_plain && sk_sign(i, x, y, px, c)) return;')
sub('engine/skin.h','bool sk_turn(','bool sk_sign(char32_t icon, float x, float y, float px, Ink c); /* the small drawing that stands for a sign of the menus\' font inside the game; false if there is none */ bool sk_turn(')
sub('engine/skin.cpp','void sk_app(const char* name, float x, float y, float z, float a, int day) { sk_pic(name, {x - 36 * z, y - 34.5f * z, 72 * z, 69 * z}, a);','''namespace { struct Drawn { char32_t i; const char *small, *large; bool white; }; }
bool sk_sign(char32_t i, float x, float y, float px, Ink c) {
  static const Drawn D[] = {{I_COINS, "ic_coin", "ic_coin_l", false}, {I_STAR, "ic_star", "ic_star_l", false}, {I_HEART, "ic_heart", "ic_heart_l", false}, {I_CHECK, "ic_tick", "ic_tick_l", false}, {I_LOCK, "ic_lock", "ic_lock_l", false}, {I_PHONE, "ic_phone", "ic_phone_l", false}, {I_MUSIC, "ic_note", "ic_note_l", true}, {I_ENERGY, "ic_bolt", "ic_bolt_l", false}, {I_BELL, "ic_bell", "ic_bell_l", false}, {I_CHAT, "ic_chat", "ic_chat_l", false}, {I_EYE, "ic_eye", "ic_eye_l", false}, {I_INFO, "ic_info", "ic_info_l", false}, {I_SAVE, "ic_disk", "ic_disk_l", false}, {I_SPARKLE, "ic_spark", "ic_spark_l", false}, {I_TIP, "ic_bulb", "ic_bulb_l", false}, {I_WARNING, "ic_warn", "ic_warn_l", false}, {I_LIST, "ic_list", "ic_list_l", false}, {I_LOG, "ic_list", "ic_list_l", false}, {I_NOTE, "ic_news", "ic_news_l", false}, {I_TROPHY, "ic_cup", "ic_cup_l", false}, {I_TIMER, "ic_watch", "ic_watch_l", false}, {I_CLOCK, "ic_clock", "ic_clock_l", false}, {I_SOUND, "ic_sound", "ic_sound_l", true}, {I_FAST, "ic_fast", "ic_fast_l", true}, {I_PAUSE, "ic_pause", "ic_pause_l", true}, {I_PLAY, "ic_play", "ic_play_l", true}, {I_SKIP, "ic_skip", "ic_skip_l", true}, {I_PREV, "ic_back", "ic_back_l", true}, {I_UP, "ic_up", "ic_up_l", true}, {I_DOWN, "ic_down", "ic_down_l", true}, {I_LEFT, "ic_left", "ic_left_l", true}, {I_RIGHT, "ic_right", "ic_right_l", true}, {I_PLUS, "ic_plus", "ic_plus_l", true}, {I_AGAIN, "ic_again", "ic_again_l", true}, {I_TRASH, "ic_trash", "ic_trash_l", false}, {I_IMAGE, "ic_picture", "ic_picture_l", false}, {I_BAG, "ic_bag", "ic_bag_l", false}, {I_GAUGE, "ic_speed", "ic_speed_l", false}, {I_CHART, "ic_chart", "ic_chart_l", false}, {I_HOME, "ic_home", "ic_home_l", false}, {I_CAMERA, "ic_camera", "ic_camera_l", false}};
  for (const Drawn& d : D) if (d.i == i) { sk_px(px < 26 ? d.small : d.large, x, y, (c >> 24) / 255.f, d.white ? c | 0xFF000000u : ~0u); return true; } return false; }
void sk_app(const char* name, float x, float y, float z, float a, int day) { sk_pic(name, z == 1 ? Area{roundf(x) - 36, roundf(y - 34.5f), 72, 69} : Area{x - 36 * z, y - 34.5f * z, 72 * z, 69 * z}, a);''')
sub('art/goods.py','bell=bell, home=house,','bell=bell, camera=camera, home=house,')
