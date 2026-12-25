# compares the logs of two story rounds: result line, exceptions, exit codes
import sys,os,re
a,b=sys.argv[1:3]; n=same=0; diff=[]
def facts(p):
    t=open(p,errors='replace').read(); f=re.findall(r'^\[bot\] .*',t,re.M); f=[re.sub(r'\d+ frames|\d+(\.\d+)? s\b','',x) for x in f if 'finished' in x or 'stopped' in x or 'stuck' in x or 'answers' in x]
    return f, sorted(set(re.findall(r'^\[exception\] (.*)',t,re.M))), re.findall(r'exit code \d+',t), len(re.findall(r'^\[missing\]',t,re.M))
for d in sorted(os.listdir(b)):
    for f in sorted(os.listdir(b+'/'+d)):
        if not f.endswith('.log'): continue
        n+=1
        if not os.path.exists('%s/%s/%s'%(a,d,f)): diff.append((d,f,'no old log')); continue
        x,y=facts('%s/%s/%s'%(a,d,f)),facts('%s/%s/%s'%(b,d,f))
        if x==y: same+=1
        else: diff.append((d,f,[ (p,q) for p,q in zip(x,y) if p!=q]))
print(n,'logs,',same,'the same'); [print(*k) for k in diff[:int(sys.argv[3]) if len(sys.argv)>3 else 20]]
