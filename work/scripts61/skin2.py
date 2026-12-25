import sys; sys.argv=[sys.argv[0],sys.argv[1]]
src=open('/tmp/claude-0/s/686048721286/scratchpad/scripts61/skin.py').read().split('\n')
src=[l for l in src if not l.startswith('for k,v in g.items()')]
src=[l.split('g[s,')[0]+'print(k[0],k[1],"%.2f"%float(skin),len(np.unique(q,axis=0)),c[8].split("/")[-2]+"/"+c[8].split("/")[-1],c[6]+"x"+c[7])' if 'g[s,' in l else l for l in src]
exec('\n'.join(src))
