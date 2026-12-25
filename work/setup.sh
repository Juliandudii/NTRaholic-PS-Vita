#!/bin/bash
# setup.sh <new folder>: makes a working folder in which my test and measuring scripts run on your machine. Call it after game/unpack.sh
here=$(cd "$(dirname "$0")" && pwd); repo=$(dirname "$here"); u=$repo/unpacked; [ $# = 1 ] && [ -d "$u/gen" ] || { echo "usage: work/setup.sh <new folder>   (first run game/unpack.sh)"; exit 1; }
mkdir -p "$1" && to=$(cd "$1" && pwd) && [ -n "$to" ] && [ "$to" != / ] && [ -z "$(ls -A "$to")" ] || { echo "Please name a new or empty folder: $1"; exit 1; }
cp -r "$here/." "$to/" || exit 1; old=/tmp/claude-0/s/68604872128"6/scratchpad"; oldport=/home/user/ntraholic-vita"-port"
grep -rIlE "$old|$oldport" "$to" | tr '\n' '\0' | xargs -0 sed -i "s#$old#$to#g; s#$oldport#$repo#g"
ln -sfn "$u/gen" "$to/gen"; ln -sfn "$u/decompiled" "$to/src"; ln -sfn "$u/story-texts" "$to/textassets"; ln -sfn "$u/translator-input/named" "$to/named"; cp "$u/translator-input/scripts.json" "$to/monob_usage.json"; echo "$u/translator-input" > "$to/G.txt"
unzip -qo "$u/ntraholic-data.zip" -d "$to" && { ln -sfn ntraholic "$to/vnew"; ln -sfn ntraholic "$to/vdata"; }; mkdir -p "$to/tools" "$to/shots"; ln -sfn "$u/reference-runs" "$to/st"
[ -x "$to/venv/bin/python" ] || { python3 -m venv "$to/venv" && "$to/venv/bin/pip" install -q -r "$here/requirements.txt"; } || echo "The Python packages are missing (work/requirements.txt): needed by the art scripts and some of the tests"
d=$(command -v dotnet) && ln -sfn "$(dirname "$(readlink -f "$d")")" "$to/tools/dotnet" || echo "No .NET SDK found: only needed when il2c/rules.txt or il2c/exports.txt change"
echo "Ready: $to. Build the PC program with: bash $to/hb.sh ntraholic 0 30"
