"""names.py: every name in the C++ that looks like one of the port's own drawings, and isn't in port.pack"""
import re,zlib,struct,glob,sys
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
P='/home/user/ntraholic-vita-port/port/'; d=open(P+'tailor/port.pack','rb').read()
def there(n): return struct.pack('<I',zlib.crc32(n.encode())) in d
seen={}
for f in glob.glob(P+'engine/*.cpp')+glob.glob(P+'engine/*.h'):
    if f.endswith('pins.h'): continue
    for m in re.finditer(r'"([a-z]{2,8}[a-z0-9]*(?:_[a-z0-9]+)+|(?:label|arm|pile|crank|town|mug|cat|disc|machine|player|glass)[a-z0-9_]*|key_[a-z_]+)"',open(f,errors='ignore').read()): seen.setdefault(m.group(1),set()).add(f.split('/')[-1])
pre=('sk_','ic_','it_','tr_','fx_','fig_','app_','st_','ks_','kx_','key_','ar_','tt_','cap_','lk_','gear_','crop_','sky_','sign_','help_','px_','pk_','label','arm','pile','crank','town','machine','player','glass','disc')
miss=[(n,sorted(v)) for n,v in sorted(seen.items()) if n.startswith(pre) and not there(n)]
print(len(seen),'names,',sum(there(n) for n in seen),'drawings; missing:'); [print(' ',n,*v) for n,v in miss]
