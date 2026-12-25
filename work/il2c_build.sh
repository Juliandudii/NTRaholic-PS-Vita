#!/bin/bash
export DOTNET_ROOT=/tmp/claude-0/s/686048721286/scratchpad/tools/dotnet DOTNET_CLI_TELEMETRY_OPTOUT=1 PATH=/tmp/claude-0/s/686048721286/scratchpad/tools/dotnet:$PATH; cd /home/user/ntraholic-vita-port/port/il2c && dotnet build -c Release -o /tmp/claude-0/s/686048721286/scratchpad/il2c_bin -v q 2>&1 | grep -E "error" | sort -u | head -${1:-20}; rm -rf bin obj
