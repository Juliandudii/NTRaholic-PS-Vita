#!/bin/sh
# Makes the PS Vita data from your own copy of the PC game: ./convert.sh "<folder of the game>"
set -e
[ $# = 1 ] || { echo "Please give the folder of the game, the one with Ntraholic.exe."; exit 1; }
game=$(cd "$1" && pwd); cd "$(dirname "$0")"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
.venv/bin/python convert.py "$game" ntraholic
