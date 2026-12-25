#!/bin/bash
# v3kgdb.sh <name> <seconds> [title id]: like v3k.sh, but under the debugger, for a crash of the emulator itself
S=/tmp/claude-0/s/686048721286/scratchpad; V=$S/dl/vita3k; n=$1 t=$2 id=${3:-NTRA00002}; o=$S/v2/67/v3k/$n; mkdir -p $o; d=:$((60 + RANDOM % 30))
export HOME=$V/home XDG_CONFIG_HOME=$V/home/c XDG_DATA_HOME=$V/home/d XDG_CACHE_HOME=$V/home/k XDG_RUNTIME_DIR=$V/home/r SDL_AUDIODRIVER=dummy LP_NUM_THREADS=2
Xvfb $d -screen 0 1280x800x24 > $o/xvfb.log 2>&1 & x=$!; sleep 1; export DISPLAY=$d; cd $V/ai/AppDir
timeout -k 5 $t unshare -n gdb -nx -batch -ex 'set pagination off' -ex 'set debuginfod enabled off' -ex 'handle SIGSEGV nostop noprint pass' -ex 'handle SIGBUS nostop noprint pass' -ex 'handle SIG33 nostop noprint pass' -ex run -ex 'bt 24' -ex 'info registers' -ex 'info proc mappings' --args ./AppRun --frontend sdl -B Vulkan -l 2 -c $V/cfg/config.yml -r $id > $o/out.log 2>&1; echo "exit $?"; kill $x
