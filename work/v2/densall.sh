#!/bin/bash
# plays everything once while measuring picture sizes
S=/tmp/claude-0/s/686048721286/scratchpad; export S B=$S/v2/densrun.sh ST=v2/st LP_NUM_THREADS=1; mkdir -p $S/mk2
( while read s; do echo "$S/story1.sh 2 $s"; done < $S/mainstories.txt; while read s; do echo "$S/replay1.sh 1 $s"; done < $S/replays.txt; while read s; do echo "$S/chat1.sh $s"; done < $S/chats.txt ) | xargs -P4 -I{} bash -c '{}'
$S/pcbots.sh 20000 A:1 B:2 C:3 D:4 A:5 B:6 C:7 D:8 A:9 B:10 C:11 D:12 A:13 B:14 C:15 D:16 > $S/v2/densbots.log 2>&1
echo finished
