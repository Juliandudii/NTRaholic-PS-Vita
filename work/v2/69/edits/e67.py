import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
W='engine/weather.cpp'
sub(W,'static Ink fog_ink(int at) { static const Ink C[] = {ink(0xE6ECF2), ink(0xF1E7D6), ink(0xB3A6CC), ink(0x7C88B4)}; return at == 1 ? ink(0x8F88A8) : C[at == 5 ? std::min(1, life_time()) : life_time()]; }',
      'static Ink fog_ink(int at) { static const Ink C[] = {ink(0xE6ECF2), ink(0xF1E7D6), ink(0xB3A6CC), ink(0x7C88B4)}; return at == 1 ? ink(0x8F88A8) : at == 5 ? ink(0x8DB1DA) /* the ride has one sky for all times of day: a lighter tone of its own clouds */ : C[life_time()]; }')
import re
p='/home/user/ntraholic-vita-port/port/engine/weather.cpp'; s=open(p).read(); i=s.index('static void fog_ride(float t, float a)'); j=s.index('\n',s.index('\n',i)+1)+1
new='''static void veils_ride(const float* at, const float* v, int n, float t, float size, Ink c) { for (int i = 0; i < n; i++) { static const char* const N[] = {"veil2", "veil0", "veil1"}; Sprite* s = port_sprite(N[i % 3]); const V2 q = sk_size(N[i % 3]), z{q.x * size, q.y * size}; const float W = 960 + z.x; ui_sprite(s, {960 - (float)fmod(h3(i + 60) * W + t * v[i], W), at[i], z.x, z.y}, c); } }
void sky_behind() { // on the ride: the town in the distance gets paler, the lower the more, and the road stays clear
  if (sky_now() != SKY_FOG) return; const Ink c = fog_ink(5); const float t = ui_calm ? 0 : (float)fmod(ui_in.now, 3600); ui_fade({0, 150, 960, 170}, fade(c, 0), fade(c, .50f)); ui_fade({0, 320, 960, 138}, fade(c, .50f), fade(c, .64f)); static const float at[] = {228, 296, 340}, v[] = {14, 22, 31}; veils_ride(at, v, 3, t, 1, fade(c, .5f)); }
static void fog_ride(float t, float a) { // who rides sees less of what is coming: it gets thicker towards the right without a beginning that could be seen, and thin veils pass over the road
  const Ink c = fog_ink(5); static const float x[] = {470, 590, 710, 830, 960}, k[] = {0, .09f, .28f, .50f, .66f}; for (int i = 0; i < 4; i++) ui_side({x[i], -2, x[i + 1] - x[i], 544}, fade(c, k[i] * a), fade(c, k[i + 1] * a)); static const float at[] = {424, 452}, v[] = {112, 150}; veils_ride(at, v, 2, t, .8f, fade(c, .26f * a)); }
'''
s=s[:i]+new+s[j:]; open(p,'w').write(s)
sub('engine/games.cpp','for (float a = x; a < 960; a += 960) ui_pic(L(city->tex), {a, 0, 960.5f, 540}); float r = floorf(','for (float a = x; a < 960; a += 960) ui_pic(L(city->tex), {a, 0, 960.5f, 540}); sky_behind(); float r = floorf(')
