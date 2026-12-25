#!/bin/bash
# the graphics chip's work with the finished program and the real pictures: places, zooming, all 301 stories, chats, all test scripts (2 at a time, low priority)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export BP=buildcut DATA=$S/vnew; unset LOADER PLAIN SPARE PBIN; o=$S/v2/71
T=300 PAR=2 nice -n 8 ./pixset.sh > $o/px_places.txt 2>&1; echo "places $(date +%H:%M)"
nice -n 8 ./scripts61/zoomset.sh pix .x > $o/px_zoom.txt 2>&1; echo "zoom $(date +%H:%M)"
export OUTP=$S/v2/62/fin6_reg; mkdir -p $OUTP; PAR=2 nice -n 8 scripts61/pcpixall.sh < v2/60/reg.lst > $o/px_reg.txt 2>&1; echo "stories $(date +%H:%M)"
export OUTP=$o/count; mkdir -p $OUTP; nice -n 8 xargs -P 2 -I{} ./scripts61/pxchat_real.sh {} < v2/60/chatnames.txt > $o/px_chats.txt 2>&1; echo "chats $(date +%H:%M)"
nice -n 8 xargs -P 2 -I{} ./scripts61/pxtest_real.sh {} < v2/64/t3.lst > $o/px_tests.txt 2>&1; echo "tests $(date +%H:%M)"
export OUTP=$o/count_new; mkdir -p $OUTP; { cat v2/65/r5.lst v2/67/r6.lst v2/67/wx.lst; ls $S/v2/70/tw/*.txt $S/v2/70/hb/{b3,b4,t1,t2}.txt; } | nice -n 8 xargs -P 2 -I{} ./scripts61/pxtest_real.sh {} $S/sv_T > $o/px_new.txt 2>&1; echo "new $(date +%H:%M)"; echo end
