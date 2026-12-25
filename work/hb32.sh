#!/bin/bash
# builds the 32-bit Linux test program: same pointer size and same unsigned char as the console
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/host && make -j${J:-4} GEN=$S/gen/cpp OUT=$S/build32 ARCH="-m32 -msse2 -mfpmath=sse -funsigned-char -malign-double" $S/build32/$1 2>&1 | grep -E "error|Error|undefined|warning: unused|cannot find" | cut -c1-${2:-260} | sort -u | head -${3:-30}
