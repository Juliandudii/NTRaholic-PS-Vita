#!/bin/bash
# builds the VPK from the unpacked delivery into an empty folder
S=/tmp/claude-0/s/686048721286/scratchpad; export VITASDK=/usr/local/vitasdk DOTNET_ROOT=$S/tools/dotnet PATH=$S/tools/dotnet:$PATH PYTHON=$S/venv/bin/python JOBS=${JOBS:-2} CCACHE_DISABLE=1; t=$(date +%s)
nice -n 10 $S/v2/64/deliv/ntraholic-vita-port/port/build.sh "$S/game/NTRaholic" > $S/v2/64/cleanbuild.log 2>&1; echo "exit $? after $(( $(date +%s) - t )) s, ended $(date +%H:%M)" >> $S/v2/64/cleanbuild.log
