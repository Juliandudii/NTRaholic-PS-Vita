from PIL import Image, ImageDraw
S='/tmp/claude-0/s/686048721286/scratchpad/v2/67/v3k/'
r=Image.new('RGB',(1504,802),(27,10,24)); d=ImageDraw.Draw(r)
b=Image.open(S+'e4/screen_1500.png').convert('RGB').crop((160,128,1120,672)); r.paste(b,(20,20))
p=Image.open(S+'e4/screen_1100.png').convert('RGB').crop((160+604,128,160+950,672)); r.paste(p.resize((484,762),Image.LANCZOS),(1000,20))
for i,f in enumerate(('each_03','each_05','each_08')):
    t=Image.open(S+'e5/'+f+'.png').convert('RGB').crop((660+66,128+21,660+447,128+79)); 
    r.paste(t.crop((0,0,150,58)).resize((300,116),Image.NEAREST),(20+i*330,625))
r.save(S+'pic23.png'); print(r.size)
