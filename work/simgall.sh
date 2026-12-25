#!/bin/bash
# all main stories and replays on the simulated console with the real vitaGL, four at a time, each in a scene where it can end; skips what $S/simg/done.txt lists already
S=/tmp/claude-0/s/686048721286/scratchpad; export FR=${FR:-20000} T=${T:-200}; O=$S/simg/all.txt; : > $O; touch $S/simg/done.txt; seven=" after_story1 hot_spring_story2 hot_spring_story3 hot_spring_story5 hot_spring_story6 lilith_reward shota_pov_corridor1 shota_pov_corridor2 shota_pov_onsen2 "
( for n in $(cat $S/mainstories.txt); do [ $n = story6 ] && continue; case "$seven" in *" $n "*) echo "story 7 $n";; *) echo "story 1 $n";; esac; done; for n in $(cat $S/replays.txt); do echo "replay 2 $n"; done ) | grep -v -w -F -f $S/simg/done.txt | xargs -P 4 -L 1 $S/simgstory.sh >> $O 2>&1
