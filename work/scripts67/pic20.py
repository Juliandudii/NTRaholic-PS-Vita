import sys; from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/v2/67/'; T=S+'trp2/'; o=Image.new('RGB',(1540,872),(0x1b,0x0a,0x18))
def cells(name): p=Image.open(T+name).convert('RGB'); return p.resize((p.width//2,p.height//2),0)
b=cells('ICON0.PNG'); o.paste(b.resize((640,352),0),(24,28)); p=cells('TROP000.PNG'); o.paste(p.resize((360,360),0),(688,24))
c=Image.open(S+'t/v3_tr.png').convert('RGB').crop((84,112,542,412)); o.paste(c,(1066,54))
for i in range(1,37): o.paste(cells(f'TROP{i:03d}.PNG'),(24+((i-1)%12)*125,420+((i-1)//12)*145))
o.save(sys.argv[1]); print(o.size)
