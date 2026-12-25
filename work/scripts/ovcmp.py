S='/tmp/claude-0/s/686048721286/scratchpad/v2/'
def rd(n):
    d={}
    for l in open(S+n):
        c=l.rstrip('\n').split('\t'); d[(c[0],c[1])]=(float(c[-3]),c[-2],int(c[-1]))
    return d
a,b=rd('over0.tsv'),rd('over.tsv')
new=[(round(b[k][0]-a.get(k,(0,))[0],2),k,b[k]) for k in b if b[k][0]>a.get(k,(0,))[0]+.1]
new.sort(reverse=True); print(len(a),len(b),len(new)); print(new[:8])
