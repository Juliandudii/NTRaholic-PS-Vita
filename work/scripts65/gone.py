P='/home/user/ntraholic-vita-port/port/engine/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:110]); open(P+f,'w').write(s.replace(a,b))
sub('vui.cpp','struct Grp { float a, b, c, d, x, y, k; bool on; size_t from; };','struct Grp { float a, b, c, d, x, y, k; bool on; size_t from; bool gone; };')
sub('vui.cpp','scale != 1 || turn || shift.x || shift.y || alpha < 1, V.size()}); }','scale != 1 || turn || shift.x || shift.y || alpha < 1, V.size(), alpha <= 0 || gone()}); }')
sub('vui.cpp','static void with(Texture* t) {','static bool gone() { return !grps.empty() && grps.back().gone; } /* inside of something that can\'t be seen yet: nothing is worked out, so what comes in one after the other also costs its time one after the other */ static void with(Texture* t) {')
sub('vui.cpp','static bool away(float x0, float y0, float x1, float y1) { Area c','static bool away(float x0, float y0, float x1, float y1) { if (gone()) return true; Area c')
sub('vui.cpp','if (!(c >> 24)) return w; if (al == MID)','if (!(c >> 24) || gone()) return w; if (al == MID)')
sub('vui.cpp','{ px = roundf(px); if (!(c >> 24)) return;','{ px = roundf(px); if (!(c >> 24) || gone()) return;')
sub('vui.cpp','void ui_mesh(const V2* p, const Ink* c, int n, const uint16_t* t, int nt) { with(sheet);','void ui_mesh(const V2* p, const Ink* c, int n, const uint16_t* t, int nt) { if (gone()) return; with(sheet);')
sub('render.cpp','static void frame_open() {','static void frame_open() { if (vb.capacity() < 32768) { vb.reserve(32768); ib.reserve(98304); } // growing would copy everything in the very picture that is larger than all before\n ')
