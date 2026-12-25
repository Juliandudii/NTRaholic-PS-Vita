import sys,re; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
B='/home/user/ntraholic-vita-port/port/'
s=open(B+'engine/walk.cpp').read(); a=s.index('  if (scene_name() != build_scenes()[1] || !inside(STREET, p)) return false; static int told;'); b=s.index('return false; return true; }',a)+len('return false; return true; }')
s=s[:a]+'''  if (scene_name() != build_scenes()[1] || !inside(STREET, p)) return false; if (w.on && fabsf(p.x - w.p.x) < .8f && p.y > w.p.y - .2f && p.y < w.p.y + 4.3f) return false;
  for (Renderer* q : g_rends) if (q->cls == C_SpriteRenderer && !q->dead && q->loaded && q->order > 1 && q->order < 100) if (auto* r = (SpriteRenderer*)q; r->color.w > .5f && covers(r, p)) return false; return true; } // order 1 is the ground itself, 100 the light over everything'''+s[b:]
# the figure's state is declared further down
i=s.index('static bool covers(SpriteRenderer* r, V2 p)'); j=s.index('\n',s.index('100 the light over everything'))+1; block=s[i:j]; s=s[:i]+s[j:]
open(B+'engine/walk.cpp','w').write(s)
k=s.index('bool walk_floor(V2 p) { return w.on && inside(room->floor, p); }'); e=s.index('\n',k)+1; assert s.index('static struct { bool on; int fig;')<k
s=s[:e]+block+s[e:]; open(B+'engine/walk.cpp','w').write(s)
f='engine/weather.cpp'; s=open(B+f).read(); a=s.index('  if (at == 1) walk_open({-2.7f, 5}); if (at != 5) for'); b=s.index('  ui_mesh(p.data(), c.data()',a)
s=s[:a]+'''  if (at == 1) { static struct { V2 p; double from = -1; float life = 0; bool on = false; } drops[64]; static uint32_t no; const int m = std::min(64, (int)((n / 3 + 4) * (e.k < .7f ? 1.6f : 1))); for (int i = 0; i < m; i++) { auto& s = drops[i]; if (t < s.from || t > s.from + s.life) { // the next one lands somewhere on the open ground that is seen
        s.life = .32f + .3f * h3(i); s.from = s.on || no > 200 ? t : t - s.life * h1(i); s.on = false; for (int k = 0; k < 3 && !s.on; k++) { no++; s.p = {e.x + (part(life_mix(no, 8)) - .5f) * 960 / e.k, e.y + (part(life_mix(no, 9)) - .5f) * 540 / e.k}; s.on = walk_open({s.p.x / 67.5f, -s.p.y / 67.5f}); } }
      if (s.on) splash(e.at(s.p.x, s.p.y), (float)((t - s.from) / s.life), a); } }
  if (at == 3) for (int i = 0; i < 22; i++) { const float s = a * thin(e, h1(i + 300), 1.2f); if (s <= 0) continue; const double k = t * (1.7f + h3(i)) + h1(i); const uint32_t turn = (uint32_t)k; const float x = 22 + part(life_mix((uint32_t)i, turn, 8)) * 1400, y = .5f * x + 109 + 14 * part(life_mix((uint32_t)i, turn, 9)); if (balcony_bare(x)) splash(e.at(x - 480 - 1.16f * 270 / 3.24f, y - 270 + .30f * 270 / 3.24f), (float)fmod(k, 1), s); } // x, y: in the view the balcony starts with
'''+s[b:]
def one(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x[:80]); s=s.replace(x,y)
one('const float s = a * thin(e, h1(i + 200), 1.5f); if (s <= 0) continue; const bool front','const float s = a * thin(e, h1(i + 200), 1.2f) * (g > 1 ? 1 : 1.4f); if (s <= 0) continue; const bool front')
a=s.index('static void petals(const Eye& e'); b=s.index('static int place()')
s=s[:a]+'''static void petals(const Eye& e, double t, float a) { // they drift through the scene, some nearer than others
  static const char* const N[] = {"petal0", "petal1", "petal0", "petal1", "petalb0", "petalb1"}; for (int kind = 0; kind < 6; kind++) { const int deep = kind / 2; float own; const float size = (deep ? 1 : .7f) * e.k; Sprite* s = scene_sprite(N[kind], size, own); if (!s || !s->tex) continue; const float u = size / own, w = (float)s->tex->w * u, h = (float)s->tex->h * u; // one drawing after the other: that is one order for the graphics chip each
    for (int i = 0; i < 34; i++) { const float z = .6f + .75f * h3(i + 90), v = thin(e, h1(i + 130), 1); if ((z < .85f ? 0 : z < 1.1f ? 1 : 2) != deep || ((int)(t * 2.2 + i) & 1) != (kind & 1) || v <= 0) continue; const float W = 1040 + 97.f * (i % 3), H = 620 + 71.f * (i % 4); const Ink c = fade(deep ? ~0u : ink(0xE6C8D8), a * v); const bool m = (int)(t * 1.1 + i * .5) & 1;
      each(e, (float)fmod(h2(i + 90) * W + t * 62 * z, W) + 26 * sinf((float)fmod(t * 1.1 + i, 6.2831853)), (float)fmod(h1(i + 90) * H + t * 34 * z, H), W, H, 45, [&](V2 q) { ui_sprite(s, {roundf(q.x - w / 2), roundf(q.y - h / 2), w, h}, c, m); }); } } }
'''+s[b:]
open(B+f,'w').write(s)
s=open(B+'engine/life.h').read(); m=re.search(r'bool cat_here\(\);',s); assert m; sub('engine/life.h','bool cat_here();','bool cat_here(); bool balcony_bare(float x); /* nobody sits or leans there on the railing */')
sub('engine/balcony.cpp','// ---- all of it in the picture of the game, under the display and the weather\n','bool balcony_bare(float x) { return (x < 380 || x > 510) && (fabsf(x - CATX) > 52 || !cat_here()) && (fabsf(x - FINDX) > 20 || !nC[GIFT]); }\n\n// ---- all of it in the picture of the game, under the display and the weather\n')
s=open(B+'art/outdoors.py').read(); a=s.index('def petal(k):'); b=s.index('PLANTS = {"radish"')
s=s[:a]+'''def petal(k):
    """A cherry petal in the air: 0 and 1 small, seen from the side and turned towards us; 2 and 3 the same closer to us."""
    s = Sheet(16, 11); c = dict(k=rgb("b8677d"), p=rgb("f2c4d4"), w=rgb("fbe3ea"), d=rgb("dca3b8")); s.rows(1, 1, ("..kkkkkkk.\\n.kwwpppppk\\nkpppppppdk\\n.kkpddddk.\\n...kkkkk..", "...kkkk...\\n.kkwwppkk.\\nkwwpppppdk\\nkppppppdk.\\nkpppppdddk\\n.kkddddkk.\\n...kkkk...",
      "....kkkkkkk..\\n..kkwwwppppk.\\n.kwwppppppddk\\nkpppppppdddk.\\n.kkppddddkk..\\n...kkkkkk....", "....kkkkk....\\n..kkwwwppkk..\\n.kwwpppppppk.\\nkwppppppppddk\\nkpppppppppdk.\\nkppppppppdddk\\n.kpppppddddk.\\n..kkddddkkk..\\n....kkkk.....")[k], c); return s


'''+s[b:]
s=s.replace('"petal0": lambda: petal(0), "petal1": lambda: petal(1),','**{n: (lambda k=k: petal(k)) for k, n in enumerate(("petal0", "petal1", "petalb0", "petalb1"))},'); assert 'petalb0' in s
open(B+'art/outdoors.py','w').write(s)
