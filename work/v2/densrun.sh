#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad
export DENS=$S/v2/dens/$$-$RANDOM.tsv; exec $S/v2/ntraholic-dens "$@"
