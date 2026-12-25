#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; sort -k3 v2/60/reg.lst | xargs -P4 -L1 ./lines1.sh
