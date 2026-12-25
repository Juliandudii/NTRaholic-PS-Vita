#!/bin/bash
# most picture memory per story: texuse.sh <pack folder> <name>
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export ST=v2/tu_$2 B=$S/build/ntraholic
xargs -P4 -n1 $S/own1.sh 2 story < $S/mainstories.txt
xargs -P4 -n1 $S/own1.sh 2 replay < $S/replays.txt
grep -H "pictures: " $S/v2/tu_$2/2story/*.log $S/v2/tu_$2/2replay/*.log | sed 's|.*/||; s|.log:.*pictures: | |' | sort -k2,2nr | head -${3:-12}
