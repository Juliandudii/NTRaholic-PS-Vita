"""several eyes and faces for the cat, enlarged and in the console's sizes"""
import sys; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art')
import outdoors as o
from sprite import *
W=rgb('ffffff'); D=rgb('4d9944')
V={
 'a':(".kkkk.\nkwgkgk\n.ggkg.\n..gg..",".kkkkk.\nkwggkgk\n.gggkg.\n..ggg.."),
 'b':(".kkkk.\nkgkkgk\nkgkkgk\n.gkkg.\n..gg..",".kkkkk.\nkggkkgk\nkggkkgk\n.ggkkg.\n..ggg.."),
 'c':("..kkk.\n.kwkkk\nkgkkgk\nkgkkg.\n.ggg..",".kkkk..\nkwkkkk.\nkgkkkgk\n.gkkkg.\n..ggg.."),
 'd':(".kkkk.\nkwkkgk\nkgkkgk\n.dggd.",".kkkkk.\nkgwkkgk\nkggkkgk\n.dgggd."),
}
sheets=[]
for k,(l,r) in V.items():
    s=Sheet(100,140,BLACK); b=o.cat_body(); s.paste(b,0,24); h=Sheet(42,50,BLACK); o.head(h,20,30,'none'); c=dict(k=BLACK,g=o.EYE,w=W,d=D); h.rows(20-13,30-3,l,c); h.rows(20+1,30-3,r,c); s.paste(h,16,23); sheets.append(s)
z=5; im=Image.new('RGB',(100*z*4+40,140*z+260),(150,152,146)); x=0
for s in sheets:
    p=s.image().resize((100*z,140*z),Image.NEAREST); im.paste(p,(x,0),p)
    for i,k in enumerate((.8395,1.679)):
        q=s.drawn(k); im.paste(q,(x+10+i*100,140*z+10),q)
    x+=100*z+10
im.save(sys.argv[1]); print(im.size)
