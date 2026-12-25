#!/bin/bash
# Builds ntraholic.vpk from your own copy of the PC game:
#     ./build.sh "<folder of the game>" [build folder]
# It needs VitaSDK, the .NET SDK and Python with UnityPy; BUILDING.md lists everything. The game's files are only read.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 1 ] || { echo "usage: ./build.sh \"<folder of the game>\" [build folder]"; exit 1; }
data=$(find "$1" -maxdepth 3 -name globalgamemanagers -print -quit 2>/dev/null || true); [ -n "$data" ] || { echo "No Ntraholic_Data folder in: $1"; exit 1; }
data=$(cd "$(dirname "$data")" && pwd); mkdir -p "${2:-$here/build}"; out=$(cd "${2:-$here/build}" && pwd)
: "${VITASDK:?Please set VITASDK to the folder of your VitaSDK}"; export VITASDK PATH="$VITASDK/bin:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1
python=${PYTHON:-python3}; jobs=${JOBS:-$(nproc)}

echo "1/4 scripts and method names in the game's data"
mkdir -p "$out/named"
"$python" "$here/assets/find_scripts.py" "$data" "$out/scripts.json"
for f in level{0..7} resources.assets sharedassets{0..7}.assets; do echo "$f"; done |
  xargs -P "$jobs" -I{} "$python" "$here/assets/find_named_calls.py" "$data" {} "$out/named/{}.json"

echo "2/4 the game's C# code becomes C++"
dotnet build "$here/il2c" -c Release -o "$out/il2c" --nologo -v q -p:BaseIntermediateOutputPath="$out/obj/"
dotnet "$out/il2c/il2c.dll" "$data/Managed" "$out/scripts.json" "$out/named" "$data/RuntimeInitializeOnLoads.json" "$here/il2c/rules.txt" "$here/il2c/exports.txt" "$out/gen"

echo "3/4 compiling for the Vita"
cmake -S "$here/vita" -B "$out/vita" -DGEN="$out/gen/cpp" > "$out/cmake.log" || { cat "$out/cmake.log"; exit 1; }
cmake --build "$out/vita" -j "$jobs"

echo "4/4 done"
cp "$out/vita/ntraholic.vpk" "$out/ntraholic.vpk"; ls -l "$out/ntraholic.vpk"
