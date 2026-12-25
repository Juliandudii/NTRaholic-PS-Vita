P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:80]); open(P+f,'w').write(s.replace(a,b))
sub('engine/money.cpp','sk_hints(sel ? "{padx} Amount    {ok} Do it    {back} Back"','sk_hints((sel == 1 || sel == 2) && nBank[B_LOCKED] ? "{pady} Choose    {back} Back" : sel ? "{padx} Amount    {ok} Do it    {back} Back"')
