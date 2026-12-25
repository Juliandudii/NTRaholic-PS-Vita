#!/bin/bash
# Builds an ARM emulator that can run a9.cpp, the model of the Vita's processor:
#     timing/build.sh <folder with the source of QEMU 8.2.2> <new folder for the result>
# It needs ninja, pkg-config, and the development packages of glib 2 and capstone. The source gets one small function: a plug-in can't read the program's registers otherwise.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[ $# = 2 ] && [ -f "$1/plugins/api.c" ] || { sed -n 2,4p "$0"; exit 1; }
q=$(cd "$1" && pwd); mkdir -p "$2/qemu"; out=$(cd "$2" && pwd)
if ! grep -q qemu_plugin_arm_reg "$q/plugins/api.c"; then
  printf '\nuint32_t qemu_plugin_arm_reg(int r);\nuint32_t qemu_plugin_arm_reg(int r) { CPUARMState *env = cpu_env(current_cpu); return r == 16 ? env->thumb : env->regs[r]; }\n' >> "$q/plugins/api.c"
  sed -i 's/^{$/{\n  qemu_plugin_arm_reg;/' "$q/plugins/qemu-plugins.symbols"
fi
cd "$out/qemu"; "$q/configure" --target-list=arm-linux-user --enable-plugins --disable-system --disable-tools --disable-docs --without-default-features --enable-linux-user --disable-install-blobs --disable-werror > "$out/configure.log" 2>&1 || { tail -5 "$out/configure.log"; exit 1; }
ninja qemu-arm | tail -1; cp qemu-arm "$out/qemu-arm"
g++ -O3 -shared -fPIC -std=gnu++20 -w -idirafter "$q/include/qemu" $(pkg-config --cflags glib-2.0) -o "$out/a9.so" "$here/a9.cpp" -lcapstone
ls -l "$out/qemu-arm" "$out/a9.so"
