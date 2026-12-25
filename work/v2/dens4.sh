#!/bin/bash
# dens4.sh <test>: how many stored pixels of the game's pictures lie under one pixel of the screen on the port's own pages; the pictures of the run are thrown away unseen
S=/tmp/claude-0/s/686048721286/scratchpad; t=$(realpath $1); n=$(basename $t .txt); d=$S/v2/dens4/t/$n; mkdir -p $d; cp -r $S/sv_A $d/sv; f=$(($(grep -oE '^[0-9]+' $t | tail -1)+10)); cd $S; env -u PLAIN DENS=$S/v2/dens4/$n.tsv GAME_FAST=1 T=100 N=50 CLOCK=1766430000 bash run.sh --shots $d --save $d/sv --scene 0 --frames $f --script $t > $S/v2/dens4/$n.log 2>&1; rm -rf $d
