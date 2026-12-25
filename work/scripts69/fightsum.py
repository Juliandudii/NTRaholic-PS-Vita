import re,sys
# fightsum.py <file>...: how many battles were won, how long they took, how many hits and hearts
for a in sys.argv[1:]:
    t=open(a).read(); v=re.findall(r'\[fighter\] \d+ level (\d) (won|lost) ([\d.]+) s health (-?\d+) hearts (\d+) hits (\d+)',t); w=[x for x in v if x[1]=='won']; m=lambda q,i: sum(float(x[i]) for x in q)/max(1,len(q))
    print(f"{a.split('/')[-1]:22} {len(v):3} battles, won {100*len(w)/max(1,len(v)):4.0f} %, {m(v,2):5.1f} s, hits {m(v,5):4.1f}, hearts {m(v,4):3.1f}, left {m(w,3):4.0f}  {re.findall('exit .*',t)}")
