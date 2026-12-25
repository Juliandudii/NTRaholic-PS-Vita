#!/bin/bash
# show.sh <log> <mark> [lines]: the blocks of a mark with the names of the functions that took them
S=/tmp/claude-0/s/686048721286/scratchpad; D=$S/v2/70/mem; export PATH=$PATH:/usr/local/vitasdk/bin; grep "\[mem\]" $1 | cut -c1-80
grep "\[mem$2\]" $1 | sort -k2 -n -r | head -${3:-10} | while read -r _ b n rest; do echo "$((b/1024)) KB in $n blocks: $(arm-vita-eabi-addr2line -Cfse $D/ntraholic $rest | paste - - | awk -F'\t' '{split($1,a,"("); print a[1]"@"$2}' | head -8 | tr '\n' ' ' | cut -c1-${W:-420})"; done
