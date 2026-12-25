import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
f='engine/app.h'
sub(f,'extern float g_near; float page_in(PageFn f);','extern float g_near; void near_to(V2 middle, float half); /* where such a page looks: in units of the scene, half: half the height that can be seen. Once before it is opened, then in every picture */ float page_in(PageFn f);')
f='engine/app.cpp'
sub(f,'''// ---- one picture
''','''// ---- a view that moves closer to something in the scene: a lens over the game's camera, which itself stays where it is
float g_near; static float nearT; static V3 nearTo{0, 0, 1}, nearIs{0, 0, 1}; // x, y: the middle; z: half the height that can be seen
void near_to(V2 m, float half) { nearTo = {m.x, m.y, half}; }
static void near_frame(float dt) {
  Camera* c = main_camera(); if (lens_on() || !c || frozen()) { if (lens_on() || !c) nearT = g_near = 0; return; }
  bool want = false; for (Page& p : pages) want |= (p.flags & P_NEAR) && !p.closing; if (!want && nearT <= 0) return;
  if (nearT <= 0) nearIs = nearTo; dt = std::min(dt, .05f); nearT = ui_calm ? (float)want : clamp01(nearT + (want ? dt / .42f : -dt / .32f));
  const V3 d = nearTo - nearIs; const float left = fabsf(d.x) + fabsf(d.y) + fabsf(d.z); nearIs = ui_calm || left < .004f ? nearTo : nearIs + d * (1 - expf(-9 * dt)); // from one thing to the next beside it
  g_near = nearT * nearT * (3 - 2 * nearT); if (g_near <= 0) { g_near = 0; g_lens = {}; return; }
  const V3 p = c->go->tr->world().t; const float g = g_near, half = g >= 1 ? nearIs.z : c->size + (nearIs.z - c->size) * g; g_lens = {(nearIs.x - p.x) * g / (c->size * c->aspect()), (nearIs.y - p.y) * g / c->size, c->size / half}; }

// ---- one picture
''')
sub(f,'g_sceneNo++; saveTo = -1; lens_reset();','g_sceneNo++; saveTo = -1; lens_reset(); nearT = g_near = 0;')
sub(f,'''  count_game(); if (!in_menu()) { playedPart''','''  near_frame(dt); count_game(); if (!in_menu()) { playedPart''')
f='engine/home.cpp'
sub(f,'if (id == L_HUD && g_near > 0) a *= 1 - g_near; if (a < .02f) return;','if (g_near > 0 && id != L_STORY && id != L_WAY) a *= 1 - g_near; if (a < .02f) return;')
f='engine/render.cpp'
sub(f,'const bool photo = lens_on(); // the red arrows','const bool photo = lens_on() || g_near > 0; // the red arrows')
