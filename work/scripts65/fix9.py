P='/home/user/ntraholic-vita-port/port/'
f='engine/arcade.cpp'; s=open(P+f).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub('"{b_pad} Turn"','"{pad} Turn"'); sub('"{b_pad} Push"','"{pad} Push"')
# the body keeps to the squares it went over; only head and tail are between two of them
a=s.index('static std::vector<V2> p; static std::vector<char> cut; p.clear()'); b=s.index('ui_clip(F); trail(p, cut, 0, 29'); s=s[:a]+'''static std::vector<V2> p; static std::vector<char> cut; fox_path(p, cut, f); size_t tip = p.size() - 1; for (float l = 0; tip > 0; tip--) { const V2 u = p[tip], v = p[tip - 1]; const float k = cut[tip - 1] ? 0 : hypotf(u.x - v.x, u.y - v.y); if (l + k >= 40 && k > 0) { const float q = (40 - l) / k; p.insert(p.begin() + (long)tip, {u.x + (v.x - u.x) * q, u.y + (v.y - u.y) * q}); cut.insert(cut.begin() + (long)tip, 0); break; } l += k; }
  '''+s[b:]
sub('if (n > 2) { trail(p, cut, n - 2, 24, ink(0xFFF1DC, a)); }','trail(p, cut, tip, 24, ink(0xFFF1DC, a));')
sub('static void trail(const std::vector<V2>& p','''static void fox_path(std::vector<V2>& p, std::vector<char>& cut, float f) { // from the head to the tail; at an edge it goes on at the other side, so there are two pieces
  p.clear(); cut.clear(); auto add = [&](V2 v, char c = 0) { p.push_back(v); cut.push_back(c); }; auto way = [](P2 to, P2 at, bool& over) { int x = to.x - at.x, y = to.y - at.y; over = abs(x) > 1 || abs(y) > 1; return P2{abs(x) > 1 ? (x > 0 ? -1 : 1) : x, abs(y) > 1 ? (y > 0 ? -1 : 1) : y}; }; auto off = [](P2 c, P2 d, float k) { const V2 m = mid_of(c); return V2{m.x + d.x * CELL * k, m.y + d.y * CELL * k}; }; const size_t n = fox.size(); bool w; P2 d = way(fox[0], fox[1], w); add(off(fox[0], d, f - 1)); if (w) { add(off(fox[0], d, -1), 1); add(off(fox[1], d, f)); }
  for (size_t i = 1; i < n; i++) { add(mid_of(fox[i])); if (i + 1 < n) { d = way(fox[i], fox[i + 1], w); if (w) { add(off(fox[i], d, -1), 1); add(off(fox[i + 1], d, 1)); } } } if (!grew) { d = way(fox[n - 1], gone, w); add(off(fox[n - 1], d, f - 1)); if (w) { cut.back() = 1; add(off(gone, d, 1)); add(off(gone, d, f)); } } }
static void trail(const std::vector<V2>& p''')
# the head is seen at both edges while it goes over
sub('const V2 h = p[0]; ui_push(h, 1.12f','for (int two = 0; two < 2; two++) { if (two && !(p.size() > 2 && cut[1])) break; const V2 h = p[two ? 2 : 0]; ui_push(h, 1.12f')
sub('over ? 1.6f : 2.6f, fade(EDGE, a)); ui_pop(); ui_unclip(); }','over ? 1.6f : 2.6f, fade(EDGE, a)); ui_pop(); } ui_unclip(); }')
sub('from = {0','from = {0',0)
# words
sub('std::string(s.unit) + (over && won ? "" : ", best so far " + std::to_string(std::max(record, score)))','std::string(show == 2 ? "is the best coin" : s.unit) + (over && (won || fresh) ? "" : ", record " + std::to_string(std::max(record, score)))')
sub('"Best: " + std::to_string(std::max(record, score))','"Record: " + std::to_string(std::max(record, score))'); sub('top ? "Best: " + std::to_string((long long)top) + " " + (i == 2 ? "" : q.unit)','top ? "Record: " + std::to_string((long long)top) + (i == 2 ? "" : std::string(" ") + q.unit)')
sub('playing ? over || rest ? "{ok} Go on    {back} Stop"','playing ? over ? "{ok} Play again    {back} Stop" : rest ? "{ok} Go on    {back} Stop"')
# the first instruction on a plate of its own
sub('if (ui_pads) sk_hints(s.pads, m.x, F.y + 74, fade(K_WHITE, in * q), ink(0, .8f * q), MID); else ui_text2(UF_BOLD, 24, m.x, F.y + 78, s.touch, fade(K_WHITE, in * q), ink(0x140A20, .85f * q), MID, 0, 2); }','const std::string w = ui_pads ? s.pads : s.touch; const float ww = ui_width(UF_BOLD, 20, w) + 44; ui_push({m.x, F.y + 68}, ui_calm ? 1 : .8f + .2f * out_back(clamp01(age * 5))); ui_round({m.x - ww / 2, F.y + 48, ww, 40}, 20, ink(0x140A20, .86f * q * in)); ui_text(UF_BOLD, 20, m.x, F.y + 75, w, fade(K_WHITE, in * q), MID); ui_pop(); }')
# behind the first page the fox runs below the words
sub('seed = 5; tower_new(); fox_new(); merge_new(); score = 0;','seed = 5; tower_new(); fox_new(); merge_new(); score = 0; fox.clear(); for (int i = 0; i < 7; i++) fox.push_back({9 - std::min(i, 4), 12 - std::max(0, i - 4)}); gone = {5, 9}; berry = {12, 12}; stepT = 9;')
open(P+f,'w').write(s)
