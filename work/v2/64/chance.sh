#!/bin/bash
# chance.sh <A> <B> <n> "<story>"...: the same story n times with two programs; how many pictures differ each time
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; P=/home/user/ntraholic-vita-port/port; export LOADER=100000,100000 SPARE=95 T=300; A=$1; B=$2; n=$3; shift 3
for s in "$@"; do for ((i=0;i<n;i++)); do echo "$s"; done; done | xargs -P 3 -I{} bash -c 'nice -n 5 '$S'/scripts61/twice.sh "{}" 50 2300 '$A:$P:vnew' '$B:$P:vnew' 2>&1 | tail -1 | cut -c1-160' | sort | uniq -c
