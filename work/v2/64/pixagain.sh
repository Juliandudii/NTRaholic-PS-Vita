#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; T=600 PAR=3 ./pixset.sh > v2/64/z_pix2.txt 2>&1; echo "places counted $(date +%H:%M)"; T=600 ./scripts61/zoomset.sh pix .z > v2/64/z_zoompix2.txt 2>&1; echo "zoom counted $(date +%H:%M)"
