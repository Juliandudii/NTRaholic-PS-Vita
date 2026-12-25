import sys
p=sys.argv[1]; t=open(p).read()
if 'g_thumb' in t: sys.exit('done already')
a='extern bool g_waiting; void gfx_swap() {'; assert t.count(a)==1
t=t.replace(a,'''static bool g_thumb; // test: every n-th picture very small into a file, to compare two versions by numbers
static void thumb() { static FILE* f = fopen(getenv("THUMBS"), "wb"); std::vector<uint8_t> b((size_t)VW * VH * 4); glFinish(); glReadPixels(0, 0, VW, VH, GL_RGBA, GL_UNSIGNED_BYTE, b.data()); const int C = 16; std::vector<uint8_t> o; for (int y = VH / C - 1; y >= 0; y--) for (int x = 0; x < VW / C; x++) for (int k = 0; k < 3; k++) { int s = 0; for (int v = 0; v < C; v++) for (int u = 0; u < C; u++) s += b[((size_t)(y * C + v) * VW + x * C + u) * 4 + k]; o.push_back((uint8_t)(s / (C * C))); } fwrite(o.data(), 1, o.size(), f); fflush(f); }
'''+a+' if (g_thumb && !g_waiting) thumb();')
a='g_noDraw = fast && wantShots.empty();'; assert t.count(a)==1
t=t.replace(a,'static int every = getenv("THUMBS") ? std::max(1, atoi(getenv("EVERY") ? getenv("EVERY") : "60")) : 0; g_thumb = every && fr % every == 0; g_noDraw = fast && wantShots.empty() && !g_thumb;')
open(p,'w').write(t)
