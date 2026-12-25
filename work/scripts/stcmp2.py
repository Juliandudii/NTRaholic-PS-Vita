# compares what the game itself logged in two story rounds, line by line
import sys,os,re
a,b=sys.argv[1:3]; n=same=lines=ends=0
def game(p): return [x for x in open(p,errors='replace').read().split('\n') if x.startswith(('[log]','[error]','[warning]','[exception]','[bot]')) and 'Table' not in x]
for d in sorted(os.listdir(b)):
    for f in sorted(os.listdir(b+'/'+d)):
        if not f.endswith('.log'): continue
        x,y=game('%s/%s/%s'%(a,d,f)),game('%s/%s/%s'%(b,d,f)); n+=1; lines+=len(y); ends+=d=='chat' and '[error] not continueable' in y
        if x==y: same+=1; continue
        i=next((i for i,(p,q) in enumerate(zip(x,y)) if p!=q),min(len(x),len(y))); print(d,f,'line',i,'of',len(x),len(y),'|',x[i][:90] if i<len(x) else '-','|',y[i][:90] if i<len(y) else '-')
print(n,'logs with',lines,'lines from the game,',same,'exactly the same; chats that reach their end:',ends)
