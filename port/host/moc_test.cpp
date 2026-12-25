// Compares default poses of the port's Live2D evaluator with the meshes stored in the game: moc_test <moc3 dir> <reference file...>
#include "../engine/moc3.h"
int moc3_more(const Moc&) { return 0; } // live2d.cpp wants some more points behind the figure; not needed here
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <dirent.h>
#include <chrono>
static std::vector<uint8_t> slurp(const std::string& p) { std::vector<uint8_t> v; FILE* f = fopen(p.c_str(), "rb"); if (!f) return v; fseek(f, 0, SEEK_END); v.resize(ftell(f)); rewind(f); if (fread(v.data(), 1, v.size(), f) != v.size()) v.clear(); fclose(f); return v; }
int main(int argc, char** argv) {
  std::map<long long, std::string> files; DIR* d = opendir(argv[1]); while (dirent* e = readdir(d)) { std::string n = e->d_name; if (n.size() > 5 && n.substr(n.size() - 5) == ".moc3") files[atoll(n.c_str())] = std::string(argv[1]) + "/" + n; } closedir(d);
  struct M { std::vector<uint8_t> b; std::vector<uint64_t> mem; Moc moc; Moc3Model* m; }; std::map<long long, M> ms; bool verbose = getenv("V");
  for (auto& f : files) { M& x = ms[f.first]; x.b = slurp(f.second); if (!moc_open(x.b.data(), x.b.size(), x.moc)) { printf("%s: not opened\n", f.second.c_str()); return 1; } size_t n = moc3_size(x.moc); x.mem.resize(n / 8 + 8); x.m = moc3_init(x.moc, x.mem.data(), n); auto t0 = std::chrono::steady_clock::now(); int N = 200; for (int i = 0; i < N; i++) { for (int k = 0; k < x.moc.c[MC_PARAM]; k++) x.m->param[k] += (i & 1) ? .01f : -.01f; moc3_update(x.m); } double us = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t0).count() / N; moc3_init(x.moc, x.mem.data(), n);
    printf("%-34s v%d meshes %d verts %d deformers %d glue %d  %.0f KB  %.0f us/update\n", f.second.substr(f.second.rfind('/') + 1).c_str(), x.b[4], x.moc.c[MC_MESH], x.moc.c[MC_UV] / 2, x.moc.c[MC_DEF], x.moc.c[MC_GLUE], n / 1024., us); }
  int total = 0, bad = 0; for (int a = 2; a < argc; a++) { auto r = slurp(argv[a]); size_t p = 0; while (p + 28 <= r.size()) { p += 4; int64_t pid, mp; int32_t mf; uint32_t n; memcpy(&pid, &r[p], 8); memcpy(&mf, &r[p + 8], 4); memcpy(&mp, &r[p + 12], 8); memcpy(&n, &r[p + 20], 4); p += 24; auto it = ms.find(mp); int mb = 0; float worst = 0; int worstI = -1; double sum = 0; long cnt = 0; std::vector<std::pair<float, int>> l;
      for (uint32_t k = 0; k < n; k++) { int32_t idx; uint32_t vc; memcpy(&idx, &r[p], 4); memcpy(&vc, &r[p + 4], 4); p += 8; const MV2* v = (const MV2*)&r[p]; p += vc * 8; if (it == ms.end()) continue; auto& m = *it->second.m; total++; float e = 0; if (idx >= m.moc.c[MC_MESH] || (uint32_t)m.moc.s<int32_t>(43)[idx] != vc) { mb++; e = 1e9; l.push_back({e, idx}); continue; } for (uint32_t q = 0; q < vc; q++) { float dx = m.posPtr[idx][q].x - v[q].x, dy = m.posPtr[idx][q].y - v[q].y, z = sqrtf(dx * dx + dy * dy); e = std::max(e, z); sum += z; cnt++; } if (e > 1e-3f) { mb++; l.push_back({e, idx}); } if (e > worst) { worst = e; worstI = idx; } }
      bad += mb; printf("%s model %lld moc %lld: parts %u wrong %d worst %.6f (part %d) mean %.7f%s\n", strrchr(argv[a], '_') + 1, (long long)pid, (long long)mp, n, mb, worst, worstI, cnt ? sum / cnt : 0., it == ms.end() ? "  (model file not here)" : ""); if (verbose) { std::sort(l.rbegin(), l.rend()); for (size_t i = 0; i < l.size() && i < 12; i++) { auto& m = *it->second.m; int q = l[i].second, par = m.moc.s<int32_t>(40)[q]; printf("    part %d err %.5f parent %d type %d glue? \n", q, l[i].first, par, par >= 0 ? m.moc.s<int32_t>(17)[par] : -1); } } } }
  printf("parts compared %d, wrong %d\n", total, bad); }
