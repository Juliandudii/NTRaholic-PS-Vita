#include "/home/user/ntraholic-vita-port/port/engine/moc3.h"
#include <stdio.h>
#include <string.h>
#include <vector>
#include <string>
#include <stdlib.h>
static std::vector<uint8_t> slurp(const std::string& p) { std::vector<uint8_t> v; FILE* f = fopen(p.c_str(), "rb"); if (!f) return v; fseek(f, 0, SEEK_END); v.resize(ftell(f)); rewind(f); if (fread(v.data(), 1, v.size(), f) != v.size()) v.clear(); fclose(f); return v; }
int main(int c, char** a) { auto b = slurp(a[1]); auto r = slurp(a[2]); long long want = atoll(a[3]); Moc m; moc_open(b.data(), b.size(), m); const float* cv = m.s<float>(1); printf("canvas %g %g %g %g %g flags %d\n", cv[0], cv[1], cv[2], cv[3], cv[4], ((uint8_t*)(cv + 5))[0]); std::vector<uint64_t> mem(moc3_size(m) / 8 + 8); auto* x = moc3_init(m, mem.data(), mem.size() * 8);
  size_t p = 0; while (p + 28 <= r.size()) { p += 4; int64_t pid, mp; uint32_t n; memcpy(&pid, &r[p], 8); memcpy(&mp, &r[p + 12], 8); memcpy(&n, &r[p + 20], 4); p += 24; for (uint32_t k = 0; k < n; k++) { int32_t idx; uint32_t vc; memcpy(&idx, &r[p], 4); memcpy(&vc, &r[p + 4], 4); p += 8; const MV2* v = (const MV2*)&r[p]; p += vc * 8; if (pid != want || k > 7) continue; int par = m.s<int32_t>(40)[idx]; printf("part %d parent %d type %d vc %u kb %d:", idx, par, par >= 0 ? m.s<int32_t>(17)[par] : -1, vc, m.s<int32_t>(34)[idx]); for (int q = 0; q < 3; q++) printf("  mine (%.4f %.4f) ref (%.4f %.4f)", x->posPtr[idx][q].x, x->posPtr[idx][q].y, v[q].x, v[q].y); puts(""); } } }
