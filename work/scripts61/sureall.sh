#!/bin/bash
# sureall.sh <out> <A> <B>: all test scripts with two programs
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export LOADER=100000,100000 SPARE=95; sed 's/^/0 file /' v2/61/t3.lst | xargs -P ${PAR:-3} -I{} venv/bin/python -I scripts61/sure.py "{}" 0 0 "$2" "$3" > $1 2>&1
