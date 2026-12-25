S='/tmp/claude-0/s/686048721286/scratchpad/'
import sys,zlib
src=open(S+'scripts/densum4.py').read(); src=src.split("if __name__")[0]; exec(src)
want=set(map(int,sys.argv[1:])); ra=zlib.crc32(b'resources.assets')
for k,e in sorted(d.items()):
    if k[0]==ra and k[1] in want: t=names.get(k,{}); print(k[1],t.get('name','?')[:20],'%.2f (%.2f-%.2f)'%(e['avg'],e['lo'],e['hi']),'area',int(e['big']),'orig',e['w'],e['h'],'stored',e['vw'],e['vh'],dict(e['sc'].most_common(1)))
