#!/bin/bash
# Builds the simulated console: the VPK's own object files and the real vitaGL, linked with stand-ins for the
# system functions, the graphics chip and the shader compiler. Run ../build.sh first.
#     sim/build.sh <build folder of build.sh>          then: sim/run.sh
set -euo pipefail
port=$(cd "$(dirname "$0")/.." && pwd)
[ $# = 1 ] || { echo "usage: sim/build.sh <build folder of build.sh>"; exit 1; }
b=$(cd "$1" && pwd); o=$b/sim; mkdir -p "$o"; : "${VITASDK:?Please set VITASDK to the folder of your VitaSDK}"; PATH="$VITASDK/bin:$PATH"
cpu="-mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard"; own="$cpu -c -g1 -fno-strict-aliasing -w"; cxx="arm-vita-eabi-g++ -std=gnu++20 $own"
game=(-I"$port/runtime" -I"$port/engine" -I"$b/gen/cpp")
python3 "$port/sim/shaders_cpu.py" "$port" "$o/shaders_cpu.inc"
arm-vita-eabi-gcc $own -O1 -DREAL_GL -fno-builtin -fno-tree-loop-distribute-patterns -o "$o/sim.o" "$port/sim/sim.c"
$cxx -O2 -ffast-math -fno-finite-math-only -fno-exceptions -I"$o" -o "$o/simgxm.o" "$port/sim/simgxm.cpp"
$cxx -O1 -fwrapv "${game[@]}" -Dpad_mouse=sim_mouse -Dpad_mouse_button=sim_button -o "$o/bot.o" "$port/host/bot.cpp"
$cxx -O1 -fwrapv "${game[@]}" -o "$o/simbot.o" "$port/sim/simbot.cpp"
cd "$b/vita"; mapfile -t objects < <(find CMakeFiles/ntraholic.dir -name "*.obj" | sort)
arm-vita-eabi-g++ $cpu -Wl,--gc-sections -Wl,-e,sim_start -Wl,-u,sim_start -o "$o/ntraholic" "$o"/{sim,simgxm,bot,simbot}.o "${objects[@]}" -Wl,--start-group \
  -lvitaGL -lvitashark -lSceShaccCgExt -lmathneon -lvorbisfile -lvorbis -logg -lfreetype -lpng -lbz2 -lz -lm -Wl,--end-group 2>&1 | grep -E "error|undefined|multiple" && exit 1
ls -l "$o/ntraholic"
