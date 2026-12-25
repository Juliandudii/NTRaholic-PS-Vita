#!/bin/bash
# solid.sh <out dir> <kind:name...>: as ord.sh, but notes which parts of figures fill the whole picture
S=/tmp/claude-0/s/686048721286/scratchpad; export S o=$1; shift; mkdir -p $o
one() { IFS=: read -r k a b <<< "$1"; w=$(mktemp -d $S/v2/60/ltshots/XXXX); sv=$S/sv_A; n=${1//[:\/]/_}; fr=${FR:-30000}; q=1
case $k in story|replay) ( echo "20 load 2"; [ $a != 2 ] && echo "300 scene $a"; printf "460 bot speed ${STEP:-1}\n460 bot $k $b\n" ) > $w/t;;
test) grep -v " shot \| items\| tree\| roots" $a > $w/t; n=test_$(basename $(dirname $a))_$(basename $a .txt); fr=$(($(grep -oE '^[0-9]+' $a | sort -n | tail -1)+60)); q=;;
chat) m="@,,"; y=0; x="progress=3"; case $a in chiho_msg*|chiho_sm*) m="@$a,,";; shota_msg*) m="@,$a,"; y=1;; lilith_msg*) m="@,,$a"; y=2;; shota_daily*) y=1;; lilith_general) y=2;; lilith_general_after*) y=2; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac; mkdir $w/s; cp $S/sv_A/user_settings.dontdeletethisdata $w/s/; python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $w/s/ntr2.dontdeletethisdata "current_msgs=$m" $x; sv=$w/s; printf "20 load 2\n460 bot speed ${STEP:-1}\n460 bot chat $y\n" > $w/t;; esac
[ -d $w/sv ] || cp -r $sv $w/sv; cd /home/user/ntraholic-vita-port/port; env -u PLAIN -u OWNUI SOLID=$o/$n.solid ${q:+BOT_QUIT=1} GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-120} $S/build/ntraholic $S/vdata --shots $w --save $w/sv --scene 0 --frames $fr --script $w/t > $o/$n.log 2>&1; r=$?; [ $r != 0 ] && echo "$n: exit $r"; rm -rf $w; }
export -f one; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'
