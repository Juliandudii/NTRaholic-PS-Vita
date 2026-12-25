#!/bin/bash
# plays the stories of the main player in a scene, four at a time: stories.sh <scene> [file with names]
S=/tmp/claude-0/s/686048721286/scratchpad; rm -rf $S/st/$1; time xargs -P4 -n1 $S/story1.sh $1 < ${2:-$S/mainstories.txt}
