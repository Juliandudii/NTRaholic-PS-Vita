#!/bin/bash
# simgchat.sh <chat>...: reads phone conversations on the simulated console with the real vitaGL
S=/tmp/claude-0/s/686048721286/scratchpad; mkdir -p $S/simg/chat
for n in "$@"; do sv=$S/simg/chat/$n.save; rm -rf $sv; mkdir -p $sv; cp $S/sv_A/user_settings.dontdeletethisdata $sv/
m="@,,"; y=300; x="progress=3"; case $n in chiho_msg*|chiho_sm*) m="@$n,,";; shota_msg*) m="@,$n,"; y=450;; lilith_msg*) m="@,,$n"; y=610;; shota_daily*) y=450;; lilith_general) y=610;; lilith_general_after*) y=610; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac
python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $sv/ntr2.dontdeletethisdata "current_msgs=$m" $x
printf "60 tap 960 865\n160 tap 1090 573\n520 tap 1679 559\n620 tap 940 $y\n" > $S/simg/chat/$n.txt
(export SIM_BOT="640 speed 20;640 chat" R=s-chat-$n T=${T:-150}; $S/simg_run.sh $S/simg/chat/$n.txt ${FR:-6000} $sv); f=$S/simg/s-chat-$n/log
echo "chat $n: $(grep "\[bot\]" $f | tail -1 | cut -c1-120); refusals $(grep -c REFUSED $f); $(tail -30 $f | grep "exit code\|ended itself" | cut -c1-60)"; rm -rf $S/simg/s-chat-$n/ux0 $sv; done
