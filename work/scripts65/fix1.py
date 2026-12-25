import re
P='/home/user/ntraholic-vita-port/port/engine/'
def sub(f,a,b):
    s=open(P+f).read(); assert s.count(a)==1,(f,s.count(a),a[:60]); open(P+f,'w').write(s.replace(a,b))
sub('life.cpp','V2 p[28]; fx_heart_shape(p, 28, {x, y}, r * .62f); for (int i = 1; i + 1 < 28; i++) { V2 q[3] = {{x, y + r * .1f}, p[i], p[i + 1]}; const Ink k[3] = {c, c, c}; const uint16_t t[3] = {0, 1, 2}; ui_mesh(q, k, 3, t, 3); } V2 q[4] = {{x, y + r * .1f}, p[27], p[0], p[1]}; const Ink k[4] = {c, c, c, c}; const uint16_t t[6] = {0, 1, 2, 0, 2, 3}; ui_mesh(q, k, 4, t, 6); ui_pop(); }','ui_icon(I_HEART, x, y + r * .05f, r * 1.28f, c); ui_pop(); }')
sub('weather.cpp','ui_line({px, py}, {px - s * .035f, py + s * .1f}, s * .055f, ink(0x8FD6FF, a * std::min(1.f, 4 * std::min(q, 1 - q) + .15f))); }','drop(px, py, s * .15f, ink(0x8FD6FF, a * std::min(1.f, 4 * std::min(q, 1 - q) + .15f))); }')
sub('weather.cpp','void sky_icon(int k, float x, float y, float s, float a, bool night) {','static void drop(float x, float y, float h, Ink c) { V2 p[12]; p[0] = {x + h * .16f, y}; for (int i = 0; i < 11; i++) { const float w = -.5f + 4.1f * i / 10; p[1 + i] = {x + cosf(w) * h * .3f - h * .05f, y + h * .68f + sinf(w) * h * .3f}; } ui_poly(p, 12, c); }\nvoid sky_icon(int k, float x, float y, float s, float a, bool night) {')
