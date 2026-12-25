#!/bin/bash
# everything once more after the clean-up of unused parts (e101): memory check (places, random input, all stories and chats), then all stories against version 1
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S
ls $S/v2/70/as/*.txt | OUTA=$S/v2/71/asan T=900 xargs -P4 -I{} bash scripts69/asan3.sh {} ; echo "special done $(date +%H:%M)"
X=_as101 B=$S/buildasan/ntraholic ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 T=900 bash hands.sh 12000 A:2:1101 A:1:1102 A:7:1103 A:0:1104 A:3:1105 A:5:1106 A:6:1107 N2:2:1108 N3:2:1109 B:2:1110 C:7:1111 D:1:1112 > v2/71/asanhands.txt 2>&1; echo "random done $(date +%H:%M)"
{ cat v2/60/reg_real.lst; sed 's/^/2 chat /' v2/60/chatnames.txt; } | xargs -P4 -I{} bash v2/71/asanstory.sh "{}"; echo "stories done $(date +%H:%M)"
export ST=own_101; xargs -P4 -L1 ./own1.sh < v2/60/reg.lst; FR=9000 xargs -P4 -n1 ./chat2.sh < v2/60/chatnames.txt
for k in "1story 1" "7story 7" "2story 2" "2replay replay2" "7replay replay7" "chat chat"; do ./cmpown.sh $k; done; echo "end $(date +%H:%M)"
