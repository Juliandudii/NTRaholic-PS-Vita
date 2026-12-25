import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/tex.cpp','static bool ask(int slot, bool now, bool fit = false) {','int g_texAsked; // how often a place in the memory was looked for: that is the part of asking that takes time\nstatic bool ask(int slot, bool now, bool fit = false) {')
sub('engine/tex.cpp','return true; } } // nobody else touches a job in state 0\n  const Entry& e = ent[slot];','return true; } } // nobody else touches a job in state 0\n  g_texAsked++; const Entry& e = ent[slot];')
sub('engine/land.cpp','static bool pieces(int size, int look, const V4& a,','extern int g_texAsked; static int beside; // what may still be asked for in this picture for squares that aren\'t in view yet. A view that jumps would want a hundred at once\nstatic bool pieces(int size, int look, const V4& a,')
sub('engine/land.cpp','const bool there = wait || tex_there(t); if (ask || there) tex_soon(t, nullptr);','const bool there = wait || tex_there(t); if (there || (ask && (inView || g_texAsked < beside))) tex_soon(t, nullptr);')
sub('engine/land.cpp','bool wait, bool ask) { // out: those that are there. false: some aren\'t','bool wait, bool ask, bool inView = true) { // out: those that are there. false: some aren\'t')
s=open(P+'engine/land.cpp').read()
a='pieces(i, l, {a.x - ring, a.y - ring, a.z + ring, a.w + ring}, nullptr, false, true); // its neighbours'; assert s.count(a)==1
s=s.replace(a,'beside = wait ? INT_MAX : g_texAsked + 6; pieces(i, l, {a.x - ring, a.y - ring, a.z + ring, a.w + ring}, nullptr, false, true, false); // its neighbours')
a='pieces(i + 1, l, {a.x - ring, a.y - ring, a.z + ring, a.w + ring}, nullptr, false, true);'; assert s.count(a)==1; s=s.replace(a,a.replace('false, true);','false, true, false);'))
a='pieces(i - 1, l, a, nullptr, false, true);'; assert s.count(a)==1; s=s.replace(a,a.replace('false, true);','false, true, false);'))
if '#include <climits>' not in s: s=s.replace('#include','#include <climits>\n#include',1)
open(P+'engine/land.cpp','w').write(s); print('ok')
