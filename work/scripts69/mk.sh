#!/bin/bash
# draws parts of the quarter with the real street in front: mk.sh <look 0|1> <view e|n|r|a|-> <k> "<name l t r b>" ...   -> v2/69/mk2/<name>.png
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/art; look=$1; v=$2; k=$3; shift 3
one(){ timeout 300 $S/venv/bin/python market.py $S/v2/69/mk2/$1.raw.png $2 $3 $4 $5 $k $look >$S/v2/69/mk2/$1.log 2>&1 && $S/venv/bin/python -I $S/scripts69/laymarket.py $S/v2/69/mk2/$1.raw.png $2 $3 $k $v $S/v2/69/mk2/$1.png >/dev/null || tail -4 $S/v2/69/mk2/$1.log; }
n=0; for j in "$@"; do one $j & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
