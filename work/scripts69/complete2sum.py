import glob,collections,numpy as np
S='/tmp/claude-0/s/686048721286/scratchpad'; R=[l.rstrip('\n').split('\t') for p in sorted(glob.glob(S+'/v2/70/pic/p*.tsv')) for l in open(p)]
bad=[r for r in R if len(r)<12]; R=[r for r in R if len(r)>=12]; print('pictures',len(R),'not readable',bad[:5]); f=np.array([[float(r[4]),float(r[5]),float(r[6]),float(r[7]),float(r[9]),float(r[10]),float(r[11])] for r in R])
print('with a part that is not in the pack',int((f[:,5]>0).sum()),'; with no stored part',int((f[:,4]==0).sum())); u=f[:,1]>0; print('with visible points outside of every stored part',int(u.sum()),'points in all',int(f[:,1].sum()),'largest share',f[:,0].max())
for r in sorted((r for r in R if float(r[5])>0),key=lambda r:-float(r[4]))[:12]: print('   uncovered',r[:6],'parts',r[9])
print('mean difference of a picture (of 255): half below %.2f, 90 %% below %.2f, 99 %% below %.2f, largest %.2f'%tuple([*np.percentile(f[:,2],[50,90,99]),f[:,2].max()])); print('worst 1/8 x 1/8 block of a picture: half below %.1f, 90 %% below %.1f, 99 %% below %.1f, largest %.1f'%tuple([*np.percentile(f[:,3],[50,90,99]),f[:,3].max()]))
for r in sorted(R,key=lambda r:-float(r[7]))[:25]: print('  ',r[0],r[1],r[2]+'x'+r[3],'mean',r[6],'block',r[7],'at',r[8],'parts',r[9],'scale',r[11])
