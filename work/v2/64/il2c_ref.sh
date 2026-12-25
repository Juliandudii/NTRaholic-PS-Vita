#!/bin/bash
# runs the translator on the game's DLLs; output stays in the scratchpad
S=/tmp/claude-0/s/686048721286/scratchpad; export DOTNET_ROOT=$S/tools/dotnet DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_TieredPGO=1
P=/tmp/claude-0/s/686048721286/scratchpad/v2/64/refport/il2c; G="/tmp/claude-0/s/686048721286/scratchpad/game/NTRaholic/Ntraholic_Data"
exec $S/tools/dotnet/dotnet $S/il2c_bin/il2c.dll "$G/Managed" $S/monob_usage.json $S/named "$G/RuntimeInitializeOnLoads.json" $P/rules.txt $P/exports.txt $S/gen_eff0 "$@"
