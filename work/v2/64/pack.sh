#!/bin/bash
# pack.sh <new folder>: the port's folder as it will be delivered (without the caches of Python), and the zip of it
set -e; S=/tmp/claude-0/s/686048721286/scratchpad; o=$1; mkdir -p "$o"; python3 -I - "$o" <<'P'
import sys, os, zipfile
o = sys.argv[1]; root = '/home/user/ntraholic-vita-port'; z = zipfile.ZipFile(o + '/ntraholic-vita-port.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9); n = 0
for d, ds, fs in os.walk(root):
    ds[:] = sorted(x for x in ds if x not in ('__pycache__', 'build')); 
    for f in sorted(fs):
        if f.endswith('.pyc'): continue
        p = os.path.join(d, f); z.write(p, 'ntraholic-vita-port/' + os.path.relpath(p, root)); n += 1
z.close(); print(n, 'files', os.path.getsize(o + '/ntraholic-vita-port.zip'), 'bytes')
P
