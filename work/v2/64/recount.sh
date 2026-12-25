#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export BP=buildcut DATA=$S/vnew OUTP=$S/v2/64/count_real; unset LOADER PLAIN; mkdir -p $OUTP
nice -n 8 xargs -P 2 -I{} ./scripts61/pxchat_real.sh {} < v2/60/chatnames.txt; echo "chats $(date +%H:%M)"; nice -n 8 xargs -P 2 -I{} ./scripts61/pxtest_real.sh {} < v2/64/t3.lst; echo "done $(date +%H:%M)"
