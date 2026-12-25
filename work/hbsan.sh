#!/bin/bash
# 32-bit x86 build with the alignment check, without graphics
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/host && make -j${J:-4} GEN=$S/gen/cpp OUT=$S/buildsan NOGL=1 CXX="ccache g++-13" LINK="g++-13 -m32 -fsanitize=alignment -static-libubsan" OPT="-O1 -m32 -msse2 -mfpmath=sse -funsigned-char -malign-double -fsanitize=alignment" $S/buildsan/$1 2>&1 | grep -E "error|Error|undefined|cannot find" | cut -c1-260 | sort -u | head -30
