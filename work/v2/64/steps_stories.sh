#!/bin/bash
# all stories with the program from before the small steps and the new one, compared by numbers
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; P=/home/user/ntraholic-vita-port/port; export LOADER=100000,100000 SPARE=95 T=300
one() { S=/tmp/claude-0/s/686048721286/scratchpad; P=/home/user/ntraholic-vita-port/port; nice -n 8 $S/scripts61/twice.sh "$1" 50 2300 build_still:$P:vnew build_steps:$P:vnew 2>&1 | tail -4 | cut -c1-260; }; export -f one
xargs -P ${PAR:-2} -I{} bash -c 'one "{}"' < v2/60/reg_real.lst > v2/64/steps_stories.txt 2>&1; echo "done $(date +%H:%M)" >> v2/64/steps_stories.txt
