s=open('fast.h').read(); a="for (; m >= 4; m -= 4, f += 4, r += 4) { __builtin_prefetch(f + 12);"; assert s.count(a)==1
s=s.replace(a,"for (; m >= 4; m -= 4, f += 4, r += 4) { __builtin_prefetch(f + 16); __builtin_prefetch(r + 64);"); open('fast.h','w').write(s)
