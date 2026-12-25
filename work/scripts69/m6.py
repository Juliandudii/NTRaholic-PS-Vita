f='/home/user/ntraholic-vita-port/port/art/market.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r('p.lines([(x - 40, m + 24, w + 40), (x, y + B, w + 24)','p.lines([(x, y + B, w + 24)')
r('p.change([(x - 40, y + B, w), (x + L + 60, y + B, w), (x + L + 60, y + B + 34, w), (x - 20, y + B + 40, w)], "s2")','p.change([(x - 6, y + B - 10, w), (x + L + 40, y + B - 10, w), (x + L + 20, y + B + 30, w), (x + 8, y + B + 30, w)], "s2")')
open(f,'w').write(s)
