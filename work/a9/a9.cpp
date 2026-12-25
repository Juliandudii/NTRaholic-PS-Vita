// a9.cpp: emulator plug-in that times one thread of an ARM program on a model of the Cortex-A9 (the Vita's processor).
// Every executed instruction goes through a small out-of-order pipeline: two decoded per cycle, a window, units with their published latencies,
// L1 and L2 caches with misses that overlap, branch prediction with history, target and return tables. Costs are booked per function (own and with everything it calls).
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
#include <unistd.h>
extern "C" {
#include <qemu-plugin.h>
uint32_t qemu_plugin_arm_reg(int r);
QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;
}
#include <capstone/capstone.h>
typedef int64_t I64; typedef uint32_t U;
enum Unit { ALU, MUL, LS, FP, BR, NONE }; enum { F_LOAD = 1, F_STORE = 2, F_COND = 4, F_CALL = 8, F_RET = 16, F_IND = 32, F_JUMP = 64, F_BAR = 128 };
struct Ins { U pc; uint8_t size, unit, lat, busy; int8_t wb; uint8_t flags; uint64_t r[2], w[2]; };
struct Fn { std::string name; U at, size; bool sim; uint64_t calls = 0, ins = 0, l1 = 0, l2 = 0, miss = 0; double own = 0, all = 0; int depth = 0; };
struct Tb { U pc, end; std::vector<Ins> in; int fn; bool entry; };
struct Mem { Tb* t; uint16_t i; uint8_t size; bool store; U a; };
static std::vector<Fn> fns; static std::vector<Tb*> all; static csh cs; static int cpuWanted = 0; static std::string outName = "a9.tsv"; static int from = 0, to = 1 << 30, warm = 3; static bool onMain = false;
// ---- parameters of the model (cycles)
static int L1 = 5, L2 = 25, DRAM = 110, UNC_W = 30, FILLS = 2, WALK = 15, ROB = 32, REFILL = 8, BTB_BUBBLE = 3, TAKEN = 1, BARRIER = 20;
// ---- caches
struct Cache { int sets, ways; std::vector<U> tag; std::vector<uint8_t> next; void init(int kb, int w) { ways = w; sets = kb * 1024 / 32 / w; tag.assign(sets * w, ~0u); next.assign(sets, 0); } bool hit(U line) { U* t = &tag[(line % sets) * ways]; for (int i = 0; i < ways; i++) if (t[i] == line) return true; return false; } void put(U line) { int s = line % sets; tag[s * ways + next[s]] = line; next[s] = (next[s] + 1) % ways; } };
static Cache ci, cd, c2; static uint64_t nIns, nL1i, nL1d, nL2, nMiss, nBr, nUncR, nUncW, nBtb;
struct Fill { U line; I64 done; }; /* done: the whole line has arrived */ static Fill fill[4]; static U tlb[64][2]; static uint8_t tlbN[64]; static uint64_t nTlb; static bool page(U a) { U p = a >> 12; int s = p & 63; if (tlb[s][0] == p || tlb[s][1] == p) return true; tlb[s][tlbN[s]] = p; tlbN[s] ^= 1; nTlb++; return false; } static I64 wc[4]; static U wcLine = ~0u;
struct Range { U a, b; }; static std::vector<Range> unc; static bool uncached(U a) { for (auto& r : unc) if (a - r.a < r.b) return true; return false; }
// ---- pipeline
static I64 ready[82], fe2 /* front end, in half cycles */, retire_, rob[64], lsFree, fpFree, mulFree, lastFp; static unsigned robAt; enum { W = 1 << 14 }; static struct { I64 c; uint8_t n; } slot[W];
static int access(U a, int size, bool store, I64& t, Fn& f) { // latency; may move t when no line buffer is free
  U line = a >> 5; if (uncached(a)) { if (store) { nUncW++; if (line != wcLine) { wcLine = line; int k = 0; for (int i = 1; i < 4; i++) if (wc[i] < wc[k]) k = i; if (wc[k] > t) t = wc[k]; wc[k] = t + UNC_W; } return 1; } nUncR++; t += DRAM; return DRAM; }
  int walk = page(a) ? 0 : WALK; if (cd.hit(line)) { for (Fill& q : fill) if (q.line == line && q.done > t) { if (store) return 1; int l = (int)(q.done - t) + 1; t = q.done; return l; } t += walk; return L1; } // a load from a line that is still coming holds up the ones behind it
  nL1d++; f.l1++; cd.put(line); int lat = L2; if (!c2.hit(line)) { nL2++; f.l2++; c2.put(line); lat = DRAM; } lat += walk; int k = 0; for (int i = 1; i < FILLS; i++) if (fill[i].done < fill[k].done) k = i; if (fill[k].done > t) t = fill[k].done; fill[k] = {line, t + lat + lat / 4}; return lat + L1; }
static uint8_t pht[4096]; static U hist; static struct { U pc, to; } btb[512]; static U ras[8]; static int rasAt; static int ghist = 8;
static void run(Tb* tb, const Mem* m, int nm, U next, Fn& f) {
  I64 before = retire_; int mi = 0; U l0 = tb->pc >> 5, l1 = (tb->end - 1) >> 5; for (U l = l0; l <= l1; l++) if (!ci.hit(l) || (l == l0 && !page(l << 5) && ((fe2 += 2 * WALK), false))) { ci.put(l); nL1i++; int lat = L2; if (!c2.hit(l)) { c2.put(l); nL2++; f.l2++; lat = DRAM; } fe2 = std::max(fe2, 2 * retire_) + 2 * lat; }
  size_t n = tb->in.size(); for (size_t i = 0; i < n; i++) { const Ins& q = tb->in[i]; nIns++; f.ins++; I64 t = std::max((fe2 + 1) / 2, rob[(robAt + 64 - ROB) & 63]); fe2 = std::max(fe2, 2 * rob[(robAt + 64 - ROB) & 63]) + 1;
    for (int k = 0; k < 2; k++) for (uint64_t b = q.r[k]; b; b &= b - 1) t = std::max(t, ready[k * 64 + __builtin_ctzll(b)]);
    if (q.unit == LS) t = std::max(t, lsFree); else if (q.unit == FP) t = std::max(t, std::max(fpFree, lastFp)); else if (q.unit == MUL) t = std::max(t, mulFree);
    while (slot[t & (W - 1)].c == t && slot[t & (W - 1)].n >= 2) t++; if (slot[t & (W - 1)].c != t) slot[t & (W - 1)] = {t, 0}; slot[t & (W - 1)].n++;
    int lat = q.lat; if (q.flags & (F_LOAD | F_STORE)) { int most = q.flags & F_LOAD ? L1 : 1; U last = ~0u; I64 t0 = t; for (; mi < nm && m[mi].i == i; mi++) { if (m[mi].a >> 5 == last) continue; last = m[mi].a >> 5; I64 u = t; int l = access(m[mi].a, m[mi].size, m[mi].store, u, f); int whole = (int)(u - t0) + (m[mi].store ? 1 : l); most = std::max(most, whole); if (u > t) t = u; } lat = std::max(lat, most); lsFree = t + q.busy; }
    if (q.flags & F_BAR) lsFree = std::max(lsFree, t) + BARRIER;
    if (q.unit == FP) { fpFree = t + q.busy; lastFp = t; } if (q.unit == MUL) mulFree = t + q.busy;
    for (int k = 0; k < 2; k++) for (uint64_t b = q.w[k]; b; b &= b - 1) ready[k * 64 + __builtin_ctzll(b)] = t + lat; if (q.wb >= 0) ready[(int)q.wb] = t + 1;
    I64 done = t + (q.flags & F_STORE && !(q.flags & F_LOAD) ? 1 : lat); retire_ = std::max(retire_, done); rob[robAt++ & 63] = retire_;
    if (i + 1 == n) { bool taken = next != tb->end; bool wrong = false, bubble = false; if (q.flags & F_COND) { nBr++; U x = ((q.pc >> 1) ^ (hist << (12 - ghist))) & 4095; bool guess = pht[x] >= 2; if (taken) { if (pht[x] < 3) pht[x]++; } else if (pht[x]) pht[x]--; hist = (hist << 1 | taken) & ((1u << ghist) - 1); wrong = guess != taken; }
      if (taken && (q.flags & F_RET)) { rasAt = (rasAt + 7) & 7; if (ras[rasAt] != next) wrong = true; } else if (taken) { auto& b = btb[(q.pc >> 1) & 511]; if (b.pc != q.pc || b.to != next) { b.pc = q.pc; b.to = next; nBtb++; if (q.flags & F_IND) wrong = true; else bubble = true; } } if (q.flags & F_CALL) { ras[rasAt] = tb->end; rasAt = (rasAt + 1) & 7; }
      if (wrong) { nMiss++; f.miss++; fe2 = std::max(fe2, 2 * (t + 1 + REFILL)); } else if (taken) fe2 += 2 * (TAKEN + (bubble ? BTB_BUBBLE : 0)); } }
  f.own += (double)(retire_ - before); }
// ---- decoding
static void reg(uint64_t* m, unsigned r) { auto on = [&](int i) { m[i >> 6] |= 1ull << (i & 63); }; if (r >= ARM_REG_R0 && r <= ARM_REG_R12) on(r - ARM_REG_R0); else if (r == ARM_REG_SP) on(13); else if (r == ARM_REG_LR) on(14); else if (r >= ARM_REG_S0 && r <= ARM_REG_S31) on(16 + r - ARM_REG_S0); else if (r >= ARM_REG_D0 && r <= ARM_REG_D31) { int d = r - ARM_REG_D0; on(16 + 2 * d); if (d < 16) on(17 + 2 * d); } else if (r >= ARM_REG_Q0 && r <= ARM_REG_Q15) { int d = 2 * (r - ARM_REG_Q0); for (int k = d; k < d + 2; k++) { on(16 + 2 * k); if (k < 16) on(17 + 2 * k); } } else if (r == ARM_REG_CPSR || r == ARM_REG_APSR_NZCV || r == ARM_REG_APSR) on(80); else if (r == ARM_REG_FPSCR || r == ARM_REG_FPSCR_NZCV) on(81); }
static void decode(cs_insn* c, Ins& q) {
  cs_arm& a = c->detail->arm; cs_regs rr, ww; uint8_t nr = 0, nw = 0; memset(q.r, 0, 16); memset(q.w, 0, 16); q.pc = (U)c->address; q.size = (uint8_t)c->size; q.unit = ALU; q.lat = 1; q.busy = 1; q.wb = -1; q.flags = 0; if (cs_regs_access(cs, c, rr, &nr, ww, &nw) == CS_ERR_OK) { for (int i = 0; i < nr; i++) reg(q.r, rr[i]); for (int i = 0; i < nw; i++) reg(q.w, ww[i]); }
  bool cond = a.cc != ARM_CC_AL && a.cc != ARM_CC_INVALID; if (cond) { q.r[0] |= q.w[0]; q.r[1] |= q.w[1] | 1ull << 16; } if (a.update_flags) q.w[1] |= 1ull << 16;
  const char* m = c->mnemonic; auto is = [&](const char* p) { return !strncmp(m, p, strlen(p)); }; bool pcw = false; int nreg = 0; for (int i = 0; i < a.op_count; i++) if (a.operands[i].type == ARM_OP_REG) { nreg++; if (a.operands[i].reg == ARM_REG_PC && (a.operands[i].access & CS_AC_WRITE || (i == 0 && a.op_count > 1) || c->id == ARM_INS_POP || c->id == ARM_INS_LDM)) pcw = true; }
  auto wback = [&] { if (!a.writeback) return; for (int i = 0; i < a.op_count; i++) if (a.operands[i].type == ARM_OP_MEM) { unsigned b = a.operands[i].mem.base; q.wb = b == ARM_REG_SP ? 13 : b == ARM_REG_LR ? 14 : b >= ARM_REG_R0 && b <= ARM_REG_R12 ? (int8_t)(b - ARM_REG_R0) : -1; } };
  if (m[0] == 'v') { q.unit = FP; bool f64 = strstr(m, ".f64"), qr = false; for (int i = 0; i < a.op_count; i++) if (a.operands[i].type == ARM_OP_REG && a.operands[i].reg >= ARM_REG_Q0 && a.operands[i].reg <= ARM_REG_Q15) qr = true; q.lat = 3;
    if (is("vldr") || is("vldm") || is("vpop") || is("vld")) { q.unit = LS; q.flags |= F_LOAD; q.lat = L1 + 1; int n = std::max(1, nreg - (is("vldm") ? 1 : 0)); q.busy = (uint8_t)(is("vldr") ? 1 : n); wback(); if (is("vldm") && a.writeback && a.operands[0].reg >= ARM_REG_R0 && a.operands[0].reg <= ARM_REG_R12) q.wb = (int8_t)(a.operands[0].reg - ARM_REG_R0); if (is("vpop")) q.wb = 13; }
    else if (is("vstr") || is("vstm") || is("vpush") || is("vst")) { q.unit = LS; q.flags |= F_STORE; int n = std::max(1, nreg - (is("vstm") ? 1 : 0)); q.busy = (uint8_t)(is("vstr") ? 1 : n); wback(); if (is("vstm") && a.writeback && a.operands[0].reg >= ARM_REG_R0 && a.operands[0].reg <= ARM_REG_R12) q.wb = (int8_t)(a.operands[0].reg - ARM_REG_R0); if (is("vpush")) q.wb = 13; }
    else if (is("vdiv")) { q.busy = f64 ? 20 : 10; q.lat = f64 ? 25 : 15; } else if (is("vsqrt")) { q.busy = f64 ? 28 : 13; q.lat = f64 ? 32 : 17; } else if (is("vmla") || is("vmls") || is("vnmla") || is("vnmls") || is("vfma") || is("vfms")) { q.busy = f64 || qr ? 2 : 1; q.lat = qr ? 11 : f64 ? 9 : 8; } else if (is("vmul") || is("vnmul")) { q.busy = f64 || qr ? 2 : 1; q.lat = qr ? 7 : f64 ? 6 : 5; } else if (is("vadd") || is("vsub") || is("vcvt") || is("vmax") || is("vmin")) { q.busy = qr ? 2 : 1; q.lat = qr ? 6 : 4; } else if (is("vcmp")) { q.lat = 2; q.w[1] |= 1ull << 17; } else if (is("vmrs")) { q.r[1] |= 1ull << 17; q.w[1] |= 1ull << 16; q.lat = 3; } else if (is("vmov") || is("vabs") || is("vneg")) q.lat = 2; return; }
  if (is("ldm") || is("pop")) { q.unit = LS; q.flags |= F_LOAD; int n = nreg - (is("ldm") ? 1 : 0); q.busy = (uint8_t)std::max(1, (n + 1) / 2); q.lat = L1; if (is("pop")) q.wb = 13; else if (a.writeback) q.wb = a.operands[0].reg == ARM_REG_SP ? 13 : a.operands[0].reg >= ARM_REG_R0 && a.operands[0].reg <= ARM_REG_R12 ? (int8_t)(a.operands[0].reg - ARM_REG_R0) : -1; if (pcw) q.flags |= F_RET | (cond ? F_COND : 0); return; }
  if (is("stm") || is("push")) { q.unit = LS; q.flags |= F_STORE; int n = nreg - (is("stm") ? 1 : 0); q.busy = (uint8_t)std::max(1, (n + 1) / 2); if (is("push")) q.wb = 13; else if (a.writeback) q.wb = a.operands[0].reg == ARM_REG_SP ? 13 : a.operands[0].reg >= ARM_REG_R0 && a.operands[0].reg <= ARM_REG_R12 ? (int8_t)(a.operands[0].reg - ARM_REG_R0) : -1; return; }
  if (is("ldr") || is("pld")) { q.unit = LS; q.flags |= F_LOAD; q.lat = L1; wback(); if (pcw) { bool ret = a.op_count > 1 && a.operands[1].type == ARM_OP_MEM && a.operands[1].mem.base == ARM_REG_SP; q.flags |= (ret ? F_RET : F_IND) | (cond ? F_COND : 0); } return; }
  if (is("str")) { q.unit = LS; q.flags |= F_STORE; wback(); return; }
  if (is("dmb") || is("dsb") || is("isb") || is("mcr")) { q.unit = LS; q.flags |= F_BAR; return; }
  if (is("smull") || is("umull") || is("smlal") || is("umlal") || is("umaal") || is("smmul") || is("smmla")) { q.unit = MUL; q.busy = 3; q.lat = 5; return; } if (is("smul") || is("smla")) { q.unit = MUL; q.lat = 3; return; } if (is("mul") || is("mla") || is("mls")) { q.unit = MUL; q.busy = 2; q.lat = 4; return; }
  if (is("tbb") || is("tbh")) { q.unit = LS; q.flags |= F_LOAD | F_IND; q.lat = L1; return; } if (is("cbz") || is("cbnz")) { q.unit = BR; q.flags |= F_COND | F_JUMP; return; }
  if (c->id == ARM_INS_BL || c->id == ARM_INS_BLX) { q.unit = BR; q.flags |= F_CALL | (a.op_count && a.operands[0].type == ARM_OP_REG ? F_IND : 0) | (cond ? F_COND : 0); q.w[0] |= 1ull << 14; return; }
  if (c->id == ARM_INS_BX) { q.unit = BR; q.flags |= (a.op_count && a.operands[0].reg == ARM_REG_LR ? F_RET : F_IND) | (cond ? F_COND : 0); return; } if (c->id == ARM_INS_B) { q.unit = BR; q.flags |= F_JUMP | (cond ? F_COND : 0); return; }
  if (c->id == ARM_INS_IT || c->id == ARM_INS_NOP) { q.unit = NONE; q.r[0] = q.r[1] = q.w[0] = q.w[1] = 0; return; }
  if (pcw) q.flags |= F_IND; for (int i = 0; i < a.op_count; i++) if (a.operands[i].shift.type != ARM_SFT_INVALID && a.operands[i].shift.value) q.lat = 2; }
static int fn_at(U pc) { size_t lo = 0, hi = fns.size(); while (hi - lo > 1) { size_t m = (lo + hi) / 2; if (fns[m].at <= pc) lo = m; else hi = m; } return (int)lo; }
// ---- following the program
static std::vector<Mem> mem; static Tb* prev; static bool rec, seen; static int tick; struct Call { int fn; U ret, sp; double start; }; static std::vector<Call> st; static int simDepth = -1; static double base; struct Frame { int tick; double cyc; uint64_t ins, l1i, l1d, l2, miss, br, uw, ur; }; static std::vector<Frame> frames; static Frame f0;
static double now() { return (double)retire_; }
static void pop() { Call c = st.back(); st.pop_back(); Fn& f = fns[c.fn]; if (--f.depth == 0 && rec) f.all += now() - c.start; if ((int)st.size() == simDepth) simDepth = -1; }
static void flush(U next) { if (!prev) return; if (simDepth < 0) run(prev, mem.data(), (int)mem.size(), next, fns[prev->fn]); mem.clear(); }
static void on_tb(unsigned cpu, void* u) { if ((int)cpu != cpuWanted || !seen) return; Tb* t = (Tb*)u; Tb* p = prev; flush(t->pc); U sp = qemu_plugin_arm_reg(13); while (!st.empty() && (sp > st.back().sp || (sp == st.back().sp && t->pc == st.back().ret))) pop();
  if (t->entry && p && ((p->in.back().flags & (F_CALL | F_IND)) || p->fn != t->fn)) { Fn& f = fns[t->fn]; if (simDepth < 0) { if (rec) f.calls++; } st.push_back({t->fn, qemu_plugin_arm_reg(14) & ~1u, sp, now()}); f.depth++; if (f.sim && simDepth < 0) simDepth = (int)st.size() - 1; } prev = t; }
static void on_mem(unsigned cpu, qemu_plugin_meminfo_t info, uint64_t a, void* u) { if ((int)cpu != cpuWanted || !seen || simDepth >= 0) return; Mem m; m.i = (uint16_t)(uintptr_t)u; m.a = (U)a; m.size = (uint8_t)(1 << qemu_plugin_mem_size_shift(info)); m.store = qemu_plugin_mem_is_store(info); mem.push_back(m); }
static void on_trans(qemu_plugin_id_t, struct qemu_plugin_tb* tb) {
  Tb* t = new Tb; size_t n = qemu_plugin_tb_n_insns(tb); t->pc = (U)qemu_plugin_tb_vaddr(tb); std::vector<uint8_t> b; t->end = t->pc; for (size_t i = 0; i < n; i++) { qemu_plugin_insn* q = qemu_plugin_tb_get_insn(tb, i); size_t z = qemu_plugin_insn_size(q); const uint8_t* h = (const uint8_t*)qemu_plugin_insn_haddr(q); b.insert(b.end(), h, h + z); t->end += (U)z; }
  cs_option(cs, CS_OPT_MODE, qemu_plugin_arm_reg(16) ? CS_MODE_THUMB : CS_MODE_ARM); cs_insn* c = nullptr; size_t k = cs_disasm(cs, b.data(), b.size(), t->pc, 0, &c); std::map<U, size_t> at; for (size_t i = 0; i < k; i++) at[(U)c[i].address] = i;
  for (size_t i = 0; i < n; i++) { qemu_plugin_insn* q = qemu_plugin_tb_get_insn(tb, i); Ins x; memset(&x, 0, sizeof x); x.pc = (U)qemu_plugin_insn_vaddr(q); x.size = (uint8_t)qemu_plugin_insn_size(q); x.lat = x.busy = 1; x.wb = -1; auto e = at.find(x.pc); if (e != at.end()) decode(&c[e->second], x); t->in.push_back(x); qemu_plugin_register_vcpu_mem_cb(q, on_mem, QEMU_PLUGIN_CB_NO_REGS, QEMU_PLUGIN_MEM_RW, (void*)i); }
  if (c) cs_free(c, k); t->fn = fn_at(t->pc); t->entry = fns[t->fn].at == t->pc; qemu_plugin_register_vcpu_tb_exec_cb(tb, on_tb, QEMU_PLUGIN_CB_R_REGS, t); }
static void write_out(const char* why) { static bool done; if (done || frames.empty()) return; done = true; FILE* o = fopen(outName.c_str(), "w"); if (!o) return; double n = (double)frames.size(); fprintf(o, "# %s; %zu frames; L2 %d DRAM %d\n", why, frames.size(), L2, DRAM); for (auto& f : frames) fprintf(o, "F\t%d\t%.0f\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\t%llu\n", f.tick, f.cyc, (unsigned long long)f.ins, (unsigned long long)f.l1i, (unsigned long long)f.l1d, (unsigned long long)f.l2, (unsigned long long)f.miss, (unsigned long long)f.br, (unsigned long long)f.uw, (unsigned long long)f.ur);
  for (auto& f : fns) if (f.calls || f.ins) fprintf(o, "%c\t%.3f\t%.1f\t%.1f\t%.1f\t%.2f\t%.2f\t%.2f\t%s\n", f.sim ? 'S' : 'P', f.calls / n, f.all / n, f.own / n, f.ins / n, f.l1 / n, f.l2 / n, f.miss / n, f.name.c_str()); fclose(o); }
static void on_sys(qemu_plugin_id_t, unsigned cpu, int64_t num, uint64_t a1, uint64_t a2, uint64_t a3, uint64_t a4, uint64_t, uint64_t, uint64_t, uint64_t) {
  if (num == 248 || num == 1) { write_out("end of the program"); return; } if ((num & 0xffffff) != 0x7a9) return; if (a1 == 3) { if (a4) unc.push_back({(U)a2, (U)a3}); return; } if (a1 != 1 || (int)cpu != cpuWanted) return; tick = (int)a2;
  if (tick >= from - warm && !seen) { seen = true; prev = nullptr; mem.clear(); } Frame g{tick, now(), nIns, nL1i, nL1d, nL2, nMiss, nBr, nUncW, nUncR}; if (rec) frames.push_back({f0.tick, g.cyc - f0.cyc, g.ins - f0.ins, g.l1i - f0.l1i, g.l1d - f0.l1d, g.l2 - f0.l2, g.miss - f0.miss, g.br - f0.br, g.uw - f0.uw, g.ur - f0.ur}); f0 = g;
  if (tick == from) { rec = true; for (auto& f : fns) { f.own = f.all = 0; f.calls = f.ins = f.l1 = f.l2 = f.miss = 0; } for (auto& c : st) c.start = now(); } if (tick >= to) { write_out("last frame reached"); _exit(0); } }
extern "C" QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id, const qemu_info_t*, int argc, char** argv) {
  std::string sym; for (int i = 0; i < argc; i++) { std::string a = argv[i]; size_t e = a.find('='); std::string k = a.substr(0, e), v = e == std::string::npos ? "" : a.substr(e + 1); int n = atoi(v.c_str()); if (k == "sym") sym = v; else if (k == "out") outName = v; else if (k == "from") from = n; else if (k == "to") to = n; else if (k == "warm") warm = n; else if (k == "l2") L2 = n; else if (k == "mem") DRAM = n; else if (k == "rob") ROB = n; else if (k == "cpu") cpuWanted = n; else if (k == "refill") REFILL = n; else if (k == "unc") UNC_W = n; else if (k == "l1") L1 = n; else if (k == "fills") FILLS = n; else if (k == "walk") WALK = n; }
  FILE* f = fopen(sym.c_str(), "r"); char l[4096]; while (f && fgets(l, sizeof l, f)) { unsigned at, size; int sim, p = 0; if (sscanf(l, "%x %x %d %n", &at, &size, &sim, &p) < 3) continue; std::string s = l + p; while (!s.empty() && s.back() == '\n') s.pop_back(); Fn q; q.name = s; q.at = at; q.size = size; q.sim = sim; fns.push_back(q); } if (f) fclose(f); if (fns.empty()) { fprintf(stderr, "a9: no symbols\n"); return -1; }
  if (cs_open(CS_ARCH_ARM, CS_MODE_THUMB, &cs) != CS_ERR_OK) return -1; cs_option(cs, CS_OPT_DETAIL, CS_OPT_ON); cs_option(cs, CS_OPT_SKIPDATA, CS_OPT_OFF); ci.init(32, 4); cd.init(32, 4); c2.init(2048, 16); memset(pht, 1, sizeof pht); for (auto& q : fill) q = {~0u, 0};
  qemu_plugin_register_vcpu_tb_trans_cb(id, on_trans); qemu_plugin_register_vcpu_syscall_cb(id, on_sys); return 0; }
