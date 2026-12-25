# writes port/art/typos.tsv: single misspelled words of the game's English texts and where they stand
import csv,io,re
S='/tmp/claude-0/s/686048721286/scratchpad'; P='/home/user/ntraholic-vita-port/port'
FIX={}
for w in 'Ryunsoke Ryunsouke Ryuosuke Ryuunosuke Ryonosuke Rynosuke ryunosuke'.split(): FIX[w]='Ryunosuke'
FIX.update({'Chho':'Chiho','Chihiro':'Chiho','Chitose':'Chiho','chiho':'Chiho','Mohwak':'Mohawk','absense':'absence','accompanion':'companionship','acess':'access','almmost':'almost','anniversay':'anniversary','approcahed':'approached','avaiable':'available','beatutiful':'beautiful','casul':'casual','cilck':'click','concious':'conscious','conciousness':'consciousness','contirbute':'contribute','couldnt':"couldn't",'thats':"that's",'descrease':'decrease','diferent':'different','disppears':'disappears','dont':"don't",'drpo':'drop','furnitures':'furniture','hypeness':'hype','imgaine':'imagine','informations':'information','kitche':'kitchen','knowed':'learned','knowledgable':'knowledgeable','lounder':'louder','lucjy':'lucky','memebr':'member','nervouseness':'nervousness','neignbour':'neighbour','nightmarket':'night market','offsprings':'offspring','partialy':'partially','parttime':'part-time','quarentine':'quarantine','remeber':'remember','suprise':'surprise','sweetlyand':'sweetly and','termporarily':'temporarily','thier':'their','unleased':'unleashed','werid':'weird','Therw':'There','Everytime':'Every time','Afterall':'After all','HouseWork':'housework','MidNight':'Midnight','bursted':'burst','brutely':'brutally','houseworking':'housework','bedstand':'bedside table','Tatoo':'tattoo','tatoo':'tattoo','tatoos':'tattoos','Tatoos':'tattoos'})
SKIP={'menu/9','menu/8','menu/10'} # the supporters' names
out=[]; n=0; hard=[]
for f,t in (('3747_InkTable.txt','InkTable'),('3489_UITable.txt','UITable'),('3459_ScriptTable.txt','ScriptTable')):
    for r in list(csv.reader(io.StringIO(open(S+'/textassets/'+f,encoding='utf-8-sig').read())))[1:]:
        if len(r)<4 or r[0] in SKIP: continue
        plain=re.sub(r'<[^>]*>',lambda m:'#'*len(m.group()),r[3])
        for w,g in FIX.items():
            hits=[m.start() for m in re.finditer(r"(?<![A-Za-z_])"+w+r"(?![A-Za-z_]|'(?!s\b))",plain)]
            if not hits: continue
            if r[3].count(w)!=len(hits): # it is also a part of something else: with its neighbours
                for h in hits:
                    a,b=max(0,h-1),min(len(r[3]),h+len(w)+1); old=r[3][a:b]
                    if '\n' in old or r[3].count(old)!=1: hard.append((r[0],w)); continue
                    out.append((t,r[0],old,old.replace(w,g))); n+=1
                continue
            out.append((t,r[0],w,g)); n+=len(hits)
open(P+'/art/typos.tsv','w').write(''.join('\t'.join(x)+'\n' for x in out))
print(len(out),'rows,',n,'words; by hand:',hard)
import collections; c=collections.Counter(x[2].strip() for x in out); print(', '.join('%s %d'%k for k in c.most_common(70)))
