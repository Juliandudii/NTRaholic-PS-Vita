#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; export B="qemu-arm -cpu cortex-a9 $S/buildarm/ntraholic" ST=sta
{ sed -n '46,200p' $S/mainstories.txt | sed "s#^#$S/story1.sh 1 #"; for n in after_story1 hot_spring_story2 hot_spring_story3 hot_spring_story5 hot_spring_story6 lilith_reward; do echo "$S/story1.sh 7 $n"; done; } > $S/arm2.jobs
xargs -P4 -L1 < $S/arm2.jobs bash -c '"$@"' _
