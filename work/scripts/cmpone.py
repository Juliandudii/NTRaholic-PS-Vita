import numpy as np,sys
S='/tmp/claude-0/s/686048721286/scratchpad/v2/'
for r in sys.argv[1:]:
    a=np.fromfile(S+'cmpo/'+r+'.th',np.uint8); b=np.fromfile(S+'cmpn/'+r+'.th',np.uint8); Z=34*60*3; n=min(len(a),len(b))//Z
    a=a[:n*Z].reshape(n,34,60,3).astype(int); b=b[:n*Z].reshape(n,34,60,3).astype(int); d=abs(b-a).max(-1).reshape(n,-1); w=(d>28).sum(1)
    print(r,n,' '.join(f'{i}:{w[i]}' for i in range(n) if w[i]))
