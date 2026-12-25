#!/bin/bash
# all picture comparisons between the PC build and the simulated console, three at a time
S=/tmp/claude-0/s/686048721286/scratchpad; P=$S/pair
{ echo "home $S/sv_A $P/home.txt 790 480_600_780 -"; echo "save $S/sv_A $P/save.txt 835 400_550_650_750_825 -"; echo "story - $P/story.txt 1000 150_395_690_850_990 -"; echo "menu - $P/one.txt 135 30_125 -"; for n in 1 3 5 6 7; do echo "sc$n $S/sv_B $P/none.txt 410 100_250_400 20_$n"; done; } | grep -E "${1:-.}" | xargs -P 3 -L 1 bash -c 'S=/tmp/claude-0/s/686048721286/scratchpad; [ $5 != - ] && export SIM_SCENE="${5/_/ }"; T=150 $S/pair.sh $0 $1 $2 $3 "${4//_/ }"'
