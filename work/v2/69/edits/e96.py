import sys
sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/walk.cpp','static bool free_now() {','''bool walk_pool(V2 p) { // the water of the two baths at the inn, where nothing stands in front of it: of the layers of the baths the uppermost one here has to be the water, and nobody may be there
  if (!at_inn()) return false; static int at = -99, scene = -1; static bool busy; if (scene != g_sceneNo || g_frame - at > 20 || g_frame < at) { at = g_frame; scene = g_sceneNo; busy = false; if (Transform* t = game_at("live2d")) for (Transform* k : t->kids) busy = busy || (k && k->go && k->go->active()); } if (busy) return false;
  int top = -1; bool water = false; for (Renderer* q : g_rends) if (q->cls == C_SpriteRenderer && !q->dead && q->loaded) { auto* r = (SpriteRenderer*)q; if (r->color.w <= .3f) continue; const Transform* u = r->go->tr; bool bath = false; for (; u && !bath; u = u->parent) bath = u->go && u->go->name == "onsen1+2"; if ((bath && r->order <= top) || !covers(r, p)) continue; if (!bath) { if (r->sprite && r->sprite->bmax.x - r->sprite->bmin.x < 10) return false; continue; } top = r->order; water = r->go->name.compare(0, 6, "N Copy") == 0; } return water; }
static bool free_now() {''')
sub('engine/walk.h','bool walk_open(V2 world);','bool walk_open(V2 world); bool walk_pool(V2 world);')
import re
p='/home/user/ntraholic-vita-port/port/engine/weather.cpp'; s=open(p).read(); a=s.index('static bool pool(V2 p) {'); b=s.index('\n',a); assert s.count('static bool pool(V2 p) {')==1; s=s[:a]+'static bool pool(V2 p) { return walk_pool({p.x / unit_of(7), -p.y / unit_of(7)}); }'+s[b:]; open(p,'w').write(s)
