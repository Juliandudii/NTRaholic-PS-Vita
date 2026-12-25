#!/bin/bash
# compile check of the generated files, 4 at a time; prints the distinct errors
S=/tmp/claude-0/s/686048721286/scratchpad; mkdir -p $S/obj; cd $S/gen/cpp
ls ${1:-*}.cpp | xargs -P 4 -I{} sh -c "g++ -std=gnu++20 -fsyntax-only -fno-strict-aliasing -fwrapv -w -I/home/user/ntraholic-vita-port/port/runtime {} 2>&1 | grep -E 'error|Error' | head -${2:-6}" | sed -E 's/^([a-z0-9]+\.cpp:[0-9]+):[0-9]+: /\1 /' > $S/syntax.log; wc -l < $S/syntax.log; sed -E "s/^[^ ]+ //; s/'[^']{60,}'/'..'/g" $S/syntax.log | sort | uniq -c | sort -rn | head -40
