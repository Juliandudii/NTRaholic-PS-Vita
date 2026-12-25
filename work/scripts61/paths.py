# paths.py <log>: path of every object with a sprite, from the tree listing
import re, sys
def walk(f):
    st=[]
    for l in open(f, errors='replace'):
        m=re.match(r'^( *)(.*?) (?:\((off|parent off)\) )?\((-?[\d.e+-]+,-?[\d.e+-]+,-?[\d.e+-]+)\)(.*)$', l.rstrip('\n'))
        if not m: continue
        d=len(m.group(1))//2; st=st[:d]+[m.group(2)]
        s=re.search(r'\+Sprite\{(.*?)#(-?\d+) (\d+)x(\d+) o(-?\d+)', l)
        if s: yield '/'.join(st), s.group(1), int(s.group(2)), int(s.group(3)), int(s.group(4)), int(s.group(5)), '+Animator' in l
if __name__=='__main__':
    import collections
    g=collections.OrderedDict()
    for p,n,pid,w,h,o,a in walk(sys.argv[1]):
        k='/'.join(p.split('/')[:int(sys.argv[2])]); g.setdefault(k,[]).append((p.split('/')[-1],pid,a))
    for k,v in g.items(): print(k,len(v),' '.join(sorted({x[0] for x in v}))[:150])
