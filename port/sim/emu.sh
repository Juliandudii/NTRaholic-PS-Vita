#!/bin/bash
# Builds the test program for an emulator (emu.cpp): the VPK's own object files and the real vitaGL, with stand-ins for the graphics chip and
# the shader compiler only. Run ../build.sh and sim/build.sh first.
#     sim/emu.sh <build folder of build.sh>          makes <build folder>/sim/emu.bin
# Install the VPK in the emulator, put emu.bin in the place of its eboot.bin, the converted data in ux0:data/ntraholic, and an empty file ur0:data/libshacccg.suprx.
set -euo pipefail
port=$(cd "$(dirname "$0")/.." && pwd); [ $# = 1 ] || { sed -n 2,6p "$0"; exit 1; }
b=$(cd "$1" && pwd); o=$b/sim; : "${VITASDK:?Please set VITASDK to the folder of your VitaSDK}"; PATH="$VITASDK/bin:$PATH"
cpu="-mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard"; cxx="arm-vita-eabi-g++ -std=gnu++20 $cpu -c -O2 -g1 -fno-strict-aliasing -w"
[ -f "$o/shaders_cpu.inc" ] || { echo "Please run sim/build.sh first."; exit 1; }
$cxx -DON_EMULATOR -ffast-math -fno-finite-math-only -fno-exceptions -I"$o" -o "$o/emugxm.o" "$port/sim/simgxm.cpp" &
$cxx -fwrapv -I"$port/runtime" -I"$port/engine" -I"$b/gen/cpp" -o "$o/emu.o" "$port/sim/emu.cpp"; wait $!
cd "$b/vita"; mapfile -t objects < <(find CMakeFiles/ntraholic.dir -name "*.obj" | sort)
arm-vita-eabi-g++ $cpu -Wl,--gc-sections -Wl,-q -Wl,-z,nocopyreloc -Wl,-T,"$port/vita/room.ld" -Wl,--wrap=sceCtrlPeekBufferPositive,--wrap=sceTouchPeek,--wrap=sceKernelGetFreeMemorySize -o "$o/emu" "$o"/{emu,emugxm,bot,simbot}.o "${objects[@]}" \
  -lvitaGL -lvitashark -lSceShaccCgExt -lmathneon -lvorbisfile -lvorbis -logg -lfreetype -lpng -lbz2 -lz -lm $(for l in AppMgr AppUtil Audio CommonDialog Ctrl Display Iofilemgr KernelDmacMgr KernelThreadMgr LibKernel Motion Power Rtc Sysmem Sysmodule Touch; do echo "-lSce${l}_stub"; done) -lSceNpTrophy_stub_weak -lScePhotoExport_stub_weak 2>&1 | grep -E "error|undefined|multiple" | sort -u | head -20 && exit 1
vita-elf-create "$o/emu" "$o/emu.velf" > "$o/emu.txt" 2>&1 || { tail -5 "$o/emu.txt"; exit 1; }; vita-make-fself -c "$o/emu.velf" "$o/emu.bin"; ls -l "$o/emu.bin"
