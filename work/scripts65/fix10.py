P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:80]); open(P+f,'w').write(s.replace(a,b))
sub('engine/balcony.cpp','if (sk_button(uid("cat dry"), b1, full ?','if (sk_button(uid("cat dry"), full ? b2 : b1, full ?')
# tests: the three games play themselves (ARCADE=<how good, 0 to 100>)
f='engine/arcade.cpp'
sub(f,'// ---- the app\n','''#ifndef __vita__
static uint32_t robot() { // tests: the games play themselves; ARCADE=<how well, 0 to 100>
  static const int good = getenv("ARCADE") ? atoi(getenv("ARCADE")) : -1; if (good < 0) return 0; static uint32_t r = 9; r = life_mix(r, 3); const bool well = (int)(part(r) * 100) < good; if (game == 0) { if (falling) return 0; const float d = 178 * sinf(swing + 1 / 40.f) + F.w / 2 - tower.back().x; return fabsf(d) < (well ? 4 : 30) ? PB_OK : 0; }
  if (game == 1) { if (stepT < pace() * .5f || !turns.empty()) return 0; const P2 h = fox.front(), to = star.x >= 0 ? star : berry; int best = -1; float low = 1e9f; static const P2 D[4] = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}}; for (int k = 0; k < 4; k++) { if (D[k].x == -dir.x && D[k].y == -dir.y) continue; P2 q{(h.x + D[k].x + GC) % GC, (h.y + D[k].y + GR) % GR}; if (on_fox(q)) continue; int room = 0; for (P2 e : D) room += !on_fox({(q.x + e.x + GC) % GC, (q.y + e.y + GR) % GR}); auto far = [](int a, int b, int n) { const int d = abs(a - b); return std::min(d, n - d); }; const float c = (float)(far(q.x, to.x, GC) + far(q.y, to.y, GR)) + (room < 2 ? 60 : 0) - .1f * (D[k].x == dir.x && D[k].y == dir.y); if (c < low) { low = c; best = k; } } return best < 0 || (D[best].x == dir.x && D[best].y == dir.y) ? 0 : best == 0 ? PB_UP : best == 1 ? PB_RIGHT : best == 2 ? PB_DOWN : PB_LEFT; }
  if (slideT < .22f) return 0; static int n; n++; auto can = [](int x, int y) { for (int b = 0; b < 4; b++) for (int a = 0; a < 4; a++) { const int q = a + x, w = b + y; if (q >= 0 && w >= 0 && q < 4 && w < 4 && cell[b][a] && (!cell[w][q] || cell[w][q] == cell[b][a])) return true; } return false; }; const bool l = can(-1, 0), d = can(0, 1), u = can(1, 0); return n & 1 && l ? PB_LEFT : d ? PB_DOWN : l ? PB_LEFT : u ? PB_RIGHT : PB_UP; }
#endif

// ---- the app
''')
sub(f,'if (game >= 0 && !over && !rest && front) { age += dt;','''if (game >= 0 && !over && !rest && front) { age += dt;
#ifndef __vita__
    if (const uint32_t k = robot()) { ui_in.hit |= k; ui_in.step |= k; }
#endif
   ''')
