#!/bin/bash
# unpack.sh [folder]: unpacks the archives beside this file into a folder (without one: "unpacked", beside the folder "game"). Asks for the password once.
here=$(cd "$(dirname "$0")" && pwd); to=${1:-$here/../unpacked}; z=$(command -v 7z || command -v 7zz || command -v 7za) || { echo "Please install 7-Zip first, for example with: sudo apt install 7zip"; exit 1; }
[ -n "$NTR_PASSWORD" ] || { read -rsp "Password: " NTR_PASSWORD; echo; }; mkdir -p "$to"
for a in ntraholic-code.7z ntraholic-vpk.7z ntraholic-data.7z.001; do "$z" x -y -p"$NTR_PASSWORD" -bso0 -bsp0 -o"$to" "$here/$a" && echo "$a: unpacked" || { echo "$a: could not be unpacked. Is the password right?"; exit 1; }; done
echo "Everything is in $(cd "$to" && pwd)"
