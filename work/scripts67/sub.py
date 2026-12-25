P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n, (f, s.count(a), a[:90]); open(P+f,'w').write(s.replace(a,b))
