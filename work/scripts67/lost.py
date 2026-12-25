# kinds of the old list that the new one no longer has
def rd(f):
    d={}
    for l in open(f):
        if l[0]=='#' or l.startswith('game '): continue
        a,b,c,e=l.split(); d[a,int(b),int(c)]=set(e.split(','))
    return d
S='/tmp/claude-0/s/686048721286/scratchpad/v2/67/letters_before.txt'; a=rd(S); b=rd('/home/user/ntraholic-vita-port/port/art/letters.txt')
print('gone:',[(k,len(a[k])) for k in sorted(a) if k not in b]); print('fewer:',[(k,len(a[k]-b[k])) for k in sorted(a) if k in b and a[k]-b[k]])
