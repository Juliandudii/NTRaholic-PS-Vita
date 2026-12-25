# e84: the front view of the figure has a stray line across its shins (from the converter): the net jumps over these few rows of the picture
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
Q='engine/walk.cpp'
sub(Q,'struct Look { int view; float hip, crotch, split, foot; int faces; };','struct Look { int view; float hip, crotch, split, foot; int faces; float gap0 = 0, gap1 = 0; /* rows of the picture that are left out */ };')
sub(Q,'FRONT{1, .47f, .35f, .55f, .035f, -1}, ROBE','FRONT{1, .47f, .35f, .55f, .035f, -1, .1455f, .1595f}, ROBE')
sub(Q,'float up[16] = {0, .04f, .08f, .12f, .17f, .22f, .28f, k.crotch - .012f, k.crotch, (k.crotch + k.hip) / 2, k.hip, .55f, .66f, .8f, .9f, 1}; const int R = 16; std::sort(up, up + R);','const int R = 18; float up[R] = {0, .04f, .08f, .12f, k.gap0, k.gap1, .17f, .22f, .28f, k.crotch - .012f, k.crotch, (k.crotch + k.hip) / 2, k.hip, .55f, .66f, .8f, .9f, 1}; std::sort(up, up + R); const float jump = (k.gap0 + k.gap1) / 2;')
sub(Q,'for (int i = 0; i < R; i++) { float y = up[i], h =','for (int i = 0; i < R; i++) { const float from = up[i]; float y = k.gap1 > 0 && (from == k.gap0 || from == k.gap1) ? jump : from, h =')
sub(Q,'net.uv.push_back({ua.x + (ub.x - ua.x) * xs[j], ua.y + (ub.y - ua.y) * y}); }','net.uv.push_back({ua.x + (ub.x - ua.x) * xs[j], ua.y + (ub.y - ua.y) * from}); }')
sub(Q,'for (int j : {behind, 2 - behind}) for (int i = 1; i < R; i++) {','for (int j : {behind, 2 - behind}) for (int i = 1; i < R; i++) if (up[i] > up[i - 1] && !(k.gap1 > 0 && up[i] == k.gap1)) {')
