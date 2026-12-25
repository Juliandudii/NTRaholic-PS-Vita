S=/tmp/claude-0/s/686048721286/scratchpad; P="$S/venv/bin/python -I $S/scripts/strip.py $S/v2/w/t"; i=0; for l in "$@"; do $P s$i $l > /dev/null; i=$((i+1)); done; cd $S/v2/w/t; $S/venv/bin/python -I - $i <<'P'
import sys
from PIL import Image
a=[Image.open(f's{i}.png') for i in range(int(sys.argv[1]))]; s=Image.new('RGB',(max(i.width for i in a),sum(i.height for i in a))); y=0
for i in a: s.paste(i,(0,y)); y+=i.height
s.save('sb.png'); print(s.size)
P
