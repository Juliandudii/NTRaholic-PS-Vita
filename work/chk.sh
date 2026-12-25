#!/bin/bash
# compile check of engine files given by name
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port
for f in "$@"; do echo $f; done | xargs -P 4 -I{} sh -c "g++ -std=gnu++20 -fsyntax-only -Wall -Wno-parentheses -Wno-invalid-offsetof -Wno-misleading-indentation -Wno-unused-variable -Wno-unused-function -Wno-attributes -Wno-return-type-c-linkage -I/usr/include/freetype2 -Iengine -Iruntime -I$S/gen/cpp engine/{}.cpp 2>&1 | grep -E 'error|warning' | cut -c1-300 | head -25"
