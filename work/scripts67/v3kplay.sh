#!/bin/bash
# v3kplay.sh <name> <seconds> <test.txt> [save folder]: plays a script on the test program in the emulator; takes a screenshot whenever the program says that a picture is shown
S=/tmp/claude-0/s/686048721286/scratchpad; V=$S/dl/vita3k; n=$1 t=$2 id=NTRA00002; o=$S/v2/67/v3k/$n; mkdir -p $o; D=$V/pref/ux0/data/ntraholic; cp "$3" $D/test.txt; rm -f $D/shot-*.ppm
if [ -n "$4" ]; then mkdir -p $S/v2/67/v3k/saves; [ -d $D/save ] && mv $D/save $(mktemp -d $S/v2/67/v3k/saves/old.XXXXXX)/save; cp -rL "$4" $D/save; fi
export HOME=$V/home XDG_CONFIG_HOME=$V/home/c XDG_DATA_HOME=$V/home/d XDG_CACHE_HOME=$V/home/k XDG_RUNTIME_DIR=$V/home/r SDL_AUDIODRIVER=dummy LP_NUM_THREADS=2; d=:$((60 + RANDOM % 30))
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json
Xvfb $d -screen 0 1280x800x24 > $o/xvfb.log 2>&1 & x=$!; sleep 1; export DISPLAY=$d; cd $V/ai/AppDir
timeout -k 5 $t unshare -n ./AppRun --frontend sdl -B Vulkan -l ${LOG:-2} -c $V/cfg/config.yml -r $id > $o/out.log 2>&1 & p=$!; seen=0
if [ -n "$EACH" ]; then (for i in $(seq 1 $EACH); do sleep .8; import -window root -display $d $o/each_$(printf %02d $i).png 2>> $o/shots.log; done) & fi
while kill -0 $p 2> /dev/null; do k=$(grep -c "\[shown\]" $o/out.log); if [ "$k" -gt "$seen" ]; then seen=$k; sleep 1.2; import -window root -display $d $o/screen_$(grep -o "\[shown\] [0-9]*" $o/out.log | tail -1 | grep -o "[0-9]*").png 2>> $o/shots.log; fi; sleep .3; done; wait $p; echo "exit $?"; kill $x; cp $D/log.txt $o/log.txt; cp $D/shot-*.ppm $o/ 2>/dev/null; ls $o | tr '\n' ' '
