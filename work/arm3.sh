#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; export B="qemu-arm -cpu cortex-a9 $S/buildarm/ntraholic" ST=sta FR=9000
{ sed "s#^#$S/replay1.sh 7 #" $S/replays.txt; sed "s#^#$S/chat1.sh #" $S/chats.txt; } | xargs -P4 -L1 bash -c '"$@"' _
