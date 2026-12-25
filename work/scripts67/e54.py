P='/home/user/ntraholic-vita-port/port/sim/simgxm.cpp'
s=open(P).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub('\n// the console\'s memory pools;','#endif\n\n// the console\'s memory pools;')
sub('#endif\n\n// ---- programs handed to the chip','\n// ---- programs handed to the chip')
sub('mkBuf = (uint8_t*)sim_map(BW * BW); lyBuf = (uint8_t*)sim_map(BW * BW); lvBuf = (uint8_t*)sim_map(BW * BW); }','mkBuf = (uint8_t*)sim_map(BW * BW); if (sim_pix) { lyBuf = (uint8_t*)sim_map(BW * BW); lvBuf = (uint8_t*)sim_map(BW * BW); } }')
open(P,'w').write(s)
P='/home/user/ntraholic-vita-port/port/sim/emu.cpp'
s=open(P).read()
sub('void* sim_map(unsigned n) { n = (n + 4095) & ~4095u; void* p = nullptr;','static char* pool; static unsigned left; // taken before vitaGL takes all the rest\nvoid* sim_map(unsigned n) { n = (n + 4095) & ~4095u; if (n <= left) { void* p = pool; pool += n; left -= n; return p; } void* p = nullptr;')
sub('first = sceKernelGetThreadId(); SceUID f','first = sceKernelGetThreadId(); pool = (char*)sim_map(24 << 20); left = pool ? 24 << 20 : 0; SceUID f')
open(P,'w').write(s)
