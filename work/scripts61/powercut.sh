#!/bin/bash
# powercut.sh <step>: the power goes off at that step while a used slot is overwritten; then a new start
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; d=v2/61/pw; mkdir -p $d; cp v2/61/sv/cut_n.txt $d/c$1.txt; printf '60 game\n' > $d/s$1.txt
DISK_STOP=$1 DRAW_EVERY=2 NL=9000 bash pt.sh $d c$1 >/dev/null 2>&1; a=$(grep -o "power goes off at step [0-9]*" $d/c$1.log)
SV=$S/$d/sv_c$1 DRAW_EVERY=2 NL=9000 bash pt.sh $d s$1 >/dev/null 2>&1; echo "step $1 [$a]: $(python3 -I scripts61/saveinfo.py $d/sv_s$1 | grep -v "ntr0" | cut -c1-60 | tr '\n' ';') $(ls $d/sv_s$1 | grep -c "tmp\|\.x$") left over"
