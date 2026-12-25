P='/home/user/ntraholic-vita-port/port/engine/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:110]); open(P+f,'w').write(s.replace(a,b))
sub('vui.h','void ui_icon_at(float drawn, char32_t i, float x, float y, float px, Ink c); // for a size that changes from picture to picture: always the letter drawn in one size, because a new one costs a fifth of a millisecond',
 'void ui_icon_at(std::initializer_list<int> drawn, char32_t i, float x, float y, float px, Ink c); // for a size that changes from picture to picture, because a new letter costs a fifth of a millisecond: drawn are the sizes in which it may rest, sharp to the pixel; in between the next larger one is scaled')
sub('vui.cpp','void ui_icon_at(float drawn, char32_t i, float x, float y, float px, Ink c) { if (px < .5f || !(c >> 24)) return; ui_push({x, y}, px / drawn, {0, 0}, 1); ui_icon(i, x, y, drawn, c); ui_pop(); }',
 'void ui_icon_at(std::initializer_list<int> drawn, char32_t i, float x, float y, float px, Ink c) { if (px < .5f || !(c >> 24)) return; int d = 0; for (int s : drawn) { d = s; if ((float)s > px - .5f) break; } if (fabsf(px - (float)d) <= .5f) { ui_icon(i, x, y, (float)d, c); return; } ui_push({x, y}, px / (float)d, {0, 0}, 1); ui_icon(i, x, y, (float)d, c); ui_pop(); }')
sub('balcony.cpp','ui_icon_at(21, icon,','ui_icon_at({21}, icon,')
sub('balcony.cpp','ui_icon_at(16, I_SPARKLE,','ui_icon_at({16}, I_SPARKLE,')
sub('balcony.cpp','ui_icon_at(38, I_HEART,','ui_icon_at({38}, I_HEART,')
sub('life.cpp','if (r > 36) ui_icon_at(56, TR[i].icon, x, y, r * 1.02f, fade(has ? K_WHITE : ink(0x6C769C), a)); else ui_icon(TR[i].icon, x, y, r * 1.02f, fade(has ? K_WHITE : ink(0x6C769C), a)); }',
 'ui_icon_at({26, 29, 61}, TR[i].icon, x, y, r * 1.02f, fade(has ? K_WHITE : ink(0x6C769C), a)); }')
sub('quick.cpp','ui_icon_at(38, I_HEART, x, y + 1, z + 8, K_WHITE); ui_icon_at(30, I_HEART, x, y + 1, z, rose);','ui_icon_at({38, 42, 46, 50}, I_HEART, x, y + 1, z + 8, K_WHITE); ui_icon_at({30, 34, 38, 42}, I_HEART, x, y + 1, z, rose);')
sub('games.cpp','ui_push({480, 270}, z / 232, {0, 0}, 1); /* drawn once in one size: a letter this large is slow to draw */ for (int i = 0; i < 8; i++) { const float q = i * .7854f, e = 5 * 232 / z; ui_text(UF_BOLD, 232, 480 + e * cosf(q), 270 + e * .8f + 83.5f + e * sinf(q), s, ink(0x1C0F02, .5f * a), MID); } ui_text(UF_BOLD, 232, 480, 270 + 83.5f, s,',
 'ui_push({480, 270}, z / 200, {0, 0}, 1); /* always the letter in the size in which it rests: one this large is slow to draw */ for (int i = 0; i < 8; i++) { const float q = i * .7854f, e = 5 * 200 / z; ui_text(UF_BOLD, 200, 480 + e * cosf(q), 270 + e * .8f + 72 + e * sinf(q), s, ink(0x1C0F02, .5f * a), MID); } ui_text(UF_BOLD, 200, 480, 270 + 72, s,')
