#!/bin/bash
# v3k.sh <name> <seconds> [title id]: runs an installed app in the emulator Vita3K, without network, in a home folder and on a screen of its own; log and screenshots in v2/67/v3k/<name>
S=/tmp/claude-0/s/686048721286/scratchpad; V=$S/dl/vita3k; n=$1 t=$2 id=${3:-NTRA00001}; o=$S/v2/67/v3k/$n; mkdir -p $o; d=:$((60 + RANDOM % 30))
export HOME=$V/home XDG_CONFIG_HOME=$V/home/c XDG_DATA_HOME=$V/home/d XDG_CACHE_HOME=$V/home/k XDG_RUNTIME_DIR=$V/home/r SDL_AUDIODRIVER=dummy LP_NUM_THREADS=2; mkdir -p $XDG_RUNTIME_DIR; chmod 700 $XDG_RUNTIME_DIR
Xvfb $d -screen 0 1280x800x24 > $o/xvfb.log 2>&1 & x=$!; sleep 1; export DISPLAY=$d
cd $V/ai/AppDir; timeout -k 5 $t unshare -n ./AppRun --frontend sdl -B ${BACK:-OpenGL} -l ${LOG:-1} -c $V/cfg/config.yml -r $id > $o/out.log 2>&1 & p=$!
for i in $(seq 1 ${SHOTS:-3}); do sleep $((t / (${SHOTS:-3} + 1))); import -window root -display $d $o/s$i.png 2>> $o/shots.log; done; wait $p; echo "exit $?"; kill $x
