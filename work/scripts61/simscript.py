"""simscript.py <test script>: the script of the PC test program as commands for the simulated console; prints the number of pictures and the commands"""
import sys
out=[]; last=0; skipped=set()
for l in open(sys.argv[1], encoding='utf-8', errors='replace'):
    p=l.split('#')[0].split()
    if len(p) < 2 or not p[0].isdigit(): continue
    t, c, a = int(p[0]), p[1], p[2:]; last=max(last,t)
    if c in ('load','scene','show','hide','pad','stick','state','zoom','ride','goto','walktest','app','more','feat','report','life'): out.append((t, c+' '+' '.join(a)))
    elif c == 'finger': out.append((t, 'finger '+' '.join(a[1:])))
    elif c in ('tap','click','down') and len(a) >= 2:
        x, y = float(a[0]), float(a[1]); out.append((t, 'finger %d %d' % (x*1920/1920, y*1080/1080)))
        if c != 'down': out.append((t+4, 'finger up'))
    elif c == 'up': out.append((t, 'finger up'))
    elif c == 'bot' and a and a[0] not in ('items','off'): out.append((t, a[0]+' '+' '.join(a[1:])))
    elif c == 'call': out.append((t, 'call '+a[0]+('/'+' '.join(a[1:]) if len(a) > 1 else '')))
    elif c not in ('shot','game','treeall','tree','where','parts','noparts','mem','apps','texts','roots','spots','items','dim','boxes','list','near','who','draws','overlaps','quit'): skipped.add(c)
print(last, ' '.join(sorted(skipped)) or '-'); print(';'.join('%d %s' % x for x in out))
