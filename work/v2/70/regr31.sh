#!/bin/bash
# all 301 stories and replays and all 48 chats with the finished program, then compared with version 1
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; while ! grep -q '^end' v2/70/asst/sum.txt; do sleep 2; done
export ST=own_31; nice -n 3 xargs -P4 -L1 ./own1.sh < v2/60/reg.lst; FR=9000 nice -n 3 xargs -P4 -n1 ./chat2.sh < v2/60/chatnames.txt
for k in "1story 1" "7story 7" "2story 2" "2replay replay2" "7replay replay7" "chat chat"; do ./cmpown.sh $k; done; echo "done $(date +%H:%M)"
