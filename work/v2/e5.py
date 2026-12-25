exec(open('/tmp/claude-0/s/686048721286/scratchpad/rep.py').read())
R='/home/user/ntraholic-vita-port/port/'; D=R+'engine/'
# ---- drawings: the white keys of the ride's page, the white house
p=R+'art/skin.py'; s=open(p).read()
new=r'''
# ---- the round keys the ride's page explains (white with a dark line, seen a little from above; the lit one is pink), and the white house that leads home
def key(top, side): return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 106"><circle cx="50" cy="56" r="49" fill="#17181C"/><circle cx="50" cy="55.500" r="45.500" fill="{side}"/><circle cx="50" cy="50" r="48" fill="#17181C"/><circle cx="50" cy="50" r="44.500" fill="{top}"/></svg>"""
HOUSE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 129 115"><path d="M49 0H68.500L117 48V58L113.500 61.500H100V95L93 102H23.500L17 95V61.500H3L0 58V48ZM53 15L16 52H28V89L31 92H85.500L89 89V52H101.500L64 15Z" fill="none" stroke="#17131F" stroke-opacity=".72" stroke-width="9" stroke-linejoin="round"/><path fill-rule="evenodd" d="M49 0H68.500L117 48V58L113.500 61.500H100V95L93 102H23.500L17 95V61.500H3L0 58V48ZM53 15L16 52H28V89L31 92H85.500L89 89V52H101.500L64 15Z" fill="#FBFAF7"/></svg>"""

'''
assert s.count('\nJOBS = {n:')==1; s=s.replace('\nJOBS = {n:', new+'\nJOBS = {n:'); assert s.count('sk_name=(NAMEHEART, 44, 39))')==1
s=s.replace('sk_name=(NAMEHEART, 44, 39))','sk_name=(NAMEHEART, 44, 39), sk_key=(key("#F7F7F5", "#C9CACD"), 128, 136), sk_key_lit=(key("#FF84A8", "#D85B82"), 128, 136), sk_house=(HOUSE, 116, 103))'); open(p,'w').write(s)
# ---- toolkit: a fade from left to right
edit(D+'vui.h',[('void ui_fade(Area b, Ink top, Ink bottom);','void ui_fade(Area b, Ink top, Ink bottom); void ui_side(Area b, Ink left, Ink right);')])
t=open(D+'vui.cpp').read(); i=t.index('void ui_fade(Area b, Ink top, Ink bottom)'); j=t.index('\n',i); line=t[i:j]; side=line.replace('void ui_fade(Area b, Ink top, Ink bottom)','void ui_side(Area b, Ink left, Ink right)').replace('i & 2 ? bottom : top','i & 1 ? right : left'); assert side!=line and 'left}' in side; t=t[:j]+'\n'+side+t[j:]; open(D+'vui.cpp','w').write(t)
