import re
P='/home/user/ntraholic-vita-port/port/sim/simgxm.cpp'
s=open(P).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
sub('int sceKernelGetFreeMemorySize(SceKernelFreeMemorySizeInfo* i) {','#ifndef ON_EMULATOR // there these come from the emulator (emu.cpp)\nint sceKernelGetFreeMemorySize(SceKernelFreeMemorySizeInfo* i) {')
sub('\n// ---- programs handed to the chip','#endif\n\n// ---- programs handed to the chip')
sub('int sceDisplayWaitVblankStartMulti(unsigned n)','#ifndef ON_EMULATOR\nint sceDisplayWaitVblankStartMulti(unsigned n)')
sub('int sceClibStrcmp(const char* a, const char* b) { return strcmp(a, b); }\n','int sceClibStrcmp(const char* a, const char* b) { return strcmp(a, b); } extern "C" void sim_dialog(); int sceCommonDialogUpdate(const SceCommonDialogUpdateParam*) { sim_dialog(); return 0; }\n#endif\n')
sub(' extern "C" void sim_dialog(); int sceCommonDialogUpdate(const SceCommonDialogUpdateParam*) { sim_dialog(); return 0; }\nint sceGxmTransferCopy','\nint sceGxmTransferCopy')
sub('ini.displayQueueCallback(wait_.data); }\nextern "C" {','ini.displayQueueCallback(wait_.data); if (wait_.shot && sim_shown) sim_shown(wait_.tick); }\nextern "C" {')
sub('extern const char* sim_shots;','void sim_shown(int t) __attribute__((weak)); extern const char* sim_shots;')
open(P,'w').write(s)
