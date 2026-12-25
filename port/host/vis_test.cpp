// Compares the evaluator's visible parts with the ones stored in the game's scenes: vis_test <folder with list.txt and moc3 files> [tolerance]
#include "../engine/moc3.h"
int moc3_more(const Moc&) { return 0; } // live2d.cpp wants some more points behind the figure; not needed here
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
extern float g_mocEps;
int main(int argc, char** argv) {
  std::string dir = argv[1], l; if (argc > 2) g_mocEps = (float)atof(argv[2]); std::ifstream f(dir + "/list.txt"); int tot = 0, extra = 0, miss = 0, off = 0;
  while (std::getline(f, l)) {
    std::istringstream h(l); std::string scene, fn, p, q, r; long long pid; int a, b, c; h >> scene >> pid >> fn >> a >> b >> c; std::getline(f, p); std::getline(f, q); std::getline(f, r);
    std::ifstream mf(dir + "/" + fn, std::ios::binary); std::string s((std::istreambuf_iterator<char>(mf)), {}); std::vector<uint8_t> raw(s.size() + 128); uint8_t* base = (uint8_t*)(((size_t)raw.data() + 63) & ~(size_t)63); memcpy(base, s.data(), s.size()); Moc m; if (!moc_open(base, s.size(), m)) { printf("%s not opened\n", fn.c_str()); continue; }
    size_t n = moc3_size(m); std::vector<uint64_t> mem(n / 8 + 8); Moc3Model* M = moc3_init(m, mem.data(), n); std::istringstream P(p), Q(q), R(r); int i, e; float v; while (P >> i >> v) M->param[i] = v; while (Q >> i >> v) M->partOp[i] = v; moc3_update(M); int x = 0, y = 0, z = 0; std::string ex;
    while (R >> i >> e) { bool vis = M->dyn[i] & 1; tot++; z += !e; if (vis && !e) { x++; if (ex.size() < 60) ex += " +" + std::to_string(i); } if (!vis && e) { y++; if (ex.size() < 60) ex += " -" + std::to_string(i); } } extra += x; miss += y; off += z; if (x || y) printf("%s %lld %s: %d parts, %d stored hidden, %d wrongly shown, %d wrongly hidden%s\n", scene.c_str(), pid, fn.c_str(), c, z, x, y, ex.c_str()); }
  printf("tolerance %g: %d parts, %d stored hidden, %d wrongly shown, %d wrongly hidden\n", g_mocEps, tot, off, extra, miss); }
