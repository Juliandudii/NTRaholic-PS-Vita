#!/bin/bash
# regression against version 1 with the finished build, at low priority
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export ST=own_end
ST=own_end nice -n 12 xargs -P2 -L1 ./own1.sh < v2/60/reg.lst; ST=own_end FR=9000 nice -n 12 xargs -P2 -n1 ./chat2.sh < v2/60/chatnames.txt
for k in "1story 1" "7story 7" "2story 2" "2replay replay2" "7replay replay7" "chat chat"; do ST=own_end ./cmpown.sh $k; done; echo "done $(date +%H:%M)"
