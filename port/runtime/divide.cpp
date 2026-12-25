// Division of whole numbers for the Vita's processor, which has no instruction for it: by the floating-point unit instead of bit by bit as in the compiler's own routine.
// Every table of the game divides at each search. Exact, because a double holds 53 bits: a quotient of two 32-bit numbers that is no whole number is at least 2^-32 of its size away from the next one.
#if defined(__arm__) && !defined(__ARM_FEATURE_IDIV)
#define NAME(n) ".global " #n "\n.thumb_func\n.type " #n ", %function\n" #n ":\n"
#define DIVIDE(kind) "vmov s0, s1, r0, r1\nvcvt.f64." kind " d1, s0\nvcvt.f64." kind " d2, s1\nvdiv.f64 d1, d1, d2\nvcvt." kind ".f64 s0, d1\nvmov r2, s0\nmls r1, r2, r1, r0\nmov r0, r2\nbx lr\n" // r0: quotient, r1: rest
asm(".syntax unified\n.section .text.divide, \"ax\", %progbits\n.thumb\n.align 2\n" NAME(__udivsi3) NAME(__aeabi_uidiv) NAME(__aeabi_uidivmod) DIVIDE("u32") ".align 2\n" NAME(__divsi3) NAME(__aeabi_idiv) NAME(__aeabi_idivmod) DIVIDE("s32") ".text\n");
#endif
