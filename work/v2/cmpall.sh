#!/bin/bash
# plays all stories, replays and chats with one version: cmpall.sh <o|n> [processes]
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S WHICH=$1 B=$S/v2/thr.sh ST=v2/cmp$1; mkdir -p $S/v2/cmp$1
( while read s; do echo "$S/story1.sh 2 $s"; done < $S/mainstories.txt; while read s; do echo "$S/replay1.sh 1 $s"; done < $S/replays.txt; while read s; do echo "$S/chat1.sh $s"; done < $S/chats.txt ) | xargs -P${2:-4} -I{} bash -c '{}'; echo finished $1
