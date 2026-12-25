# compares the opacity of the covering parts in the game's own pictures with my stored ones; numbers only
import sys, struct, numpy as np, lz4.block, zlib
S='/tmp/claude-0/s/686048721286/scratchpad/'; sys.path.insert(0,'/home/user/ntraholic-vita-port/converter'); sys.dont_write_bytecode=True
import convert as cv
data=cv.find_data(S+'game/NTRaholic'); pack=open(S+'vdata/textures.pack','rb').read(); names={zlib.crc32(n.lower().encode()):n for n in cv.FILES}
for f,cmd in (('hot_spring_story4_1593','38'),('hot_spring_story6_1241','20'),('lilith_fun_3_1008','63'),('lilith_fun_1_821','62'),('hot_spring_story3_1864','49')):
    for l in open(S+'v2/62/cov/%s.txt'%f):
        v=l.split()
        if v[0]!='L' or v[1]!=cmd: continue
        q=np.array(v[13:],np.float64).reshape(-1,3,5); slot=int(v[4]); e=struct.unpack_from("<qIHHHHHHHHBBBBIIQ",pack,16+48*slot); a=cv.ASSETS.get(names[e[1]]) or cv.ASSETS.setdefault(names[e[1]],cv.Asset(cv.os.path.join(data,names[e[1]]))); info=cv.texture_info(a.read(e[0])); w,h,wrap,px=cv.pixels(data,names[e[1]],e[0]); A=px[:,:,3]
        # the opacity at every pixel of the screen
        out=np.full((540,960),-1,int)
        for t in q:
            p=t[:,:2]; d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1]); yy,xx=np.mgrid[0:540,0:960]+.5; b=((xx-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(yy-p[0,1]))/d; c=((p[1,0]-p[0,0])*(yy-p[0,1])-(xx-p[0,0])*(p[1,1]-p[0,1]))/d; aa=1-b-c; ins=(aa>=-1e-6)&(b>=-1e-6)&(c>=-1e-6); u=(aa*t[0,2]+b*t[1,2]+c*t[2,2])[ins]; w_=(aa*t[0,3]+b*t[1,3]+c*t[2,3])[ins]; out[ins]=A[np.clip((w_*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)]
        s=lambda lo,hi:((out>=lo)&(out<=hi)).mean()
        print(f,'part',v[2],'slot',slot,'original',w,h,'format',info[2],'| 255: %.4f 250-254: %.4f 200-249: %.4f below: %.4f outside: %.4f'%(s(255,255),s(250,254),s(200,249),s(0,199),s(-1,-1)))
        lo=(out<250); ys,xs=np.nonzero(lo)
        if len(xs): print('   below 250: x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'smallest',out.min(),'| rows',np.unique(ys).size,'columns',np.unique(xs).size,'| share right 40 px %.2f, bottom 40 px %.2f, left 40 px %.2f, top 40 px %.2f'%((xs>=920).mean(),(ys>=500).mean(),(xs<40).mean(),(ys<40).mean()),'cells of 32 px touched',np.unique(ys//32*100+xs//32).size,'of',17*30, 'values',{int(k)*10:int(n) for k,n in zip(*np.unique(out[lo]//10,return_counts=True))})
