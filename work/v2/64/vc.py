import re
s=open('fast.h').read(); a="for (; m >= 4; m -= 4, f += 4, r += 4) { __builtin_prefetch(f + 12);"; assert s.count(a)==1
s=s.replace(a,"for (; m >= 4; m -= 4, f += 4, r += 4) { __builtin_prefetch(f + 24); __builtin_prefetch(r + 96); __builtin_prefetch(o + r[24], 1);")
i=s.index("static inline void fast_mix("); j=s.index("static inline void fast_side("); t=s[i:j].replace("i + 24)","i + 40)"); s=s[:i]+t+s[j:]; open('fast.h','w').write(s)
