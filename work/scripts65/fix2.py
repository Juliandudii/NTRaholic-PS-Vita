P='/home/user/ntraholic-vita-port/port/art/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:70]); open(P+f,'w').write(s.replace(a,b))
sub('toys.py','"cat_tail": (90, 130,','"cat_tail": (90, 134,')
sub('toys.py','leaf(44, 122, 52, 22, -62) + leaf(56, 122, 52, 22, 62) + leaf(48, 120, 60, 22, -26)','leaf(44, 122, 44, 21, -58) + leaf(56, 122, 44, 21, 58) + leaf(48, 120, 60, 22, -26)')
sub('toys.py','leaf(47, 128, 40, 18, -58) + leaf(53, 128, 40, 18, 58)','leaf(47, 126, 40, 17, -56) + leaf(53, 126, 40, 17, 56)')
s=open(P+'skin.py').read()
i=s.index('"app_garage": tile('); j=s.index('SCOOT)',i)+6
s=s[:i]+'"app_gear": tile("#3B74B5", "#7FA8D6", "#D5E6FB", HELMET)'+s[j:]
k=s.index('TILES.update({"app_weather"')
s=s[:k]+'sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import toys  # the courier\'s helmet is drawn there\nHELMET = f\'<g transform="translate(5.600 5) scale(.475)" stroke="{toys.O}" stroke-width="3.400" stroke-linejoin="round" stroke-linecap="round">{toys.GEAR["gear_helmet"]}</g>\'\n'+s[k:]
open(P+'skin.py','w').write(s)
sub('make_pack.py','import brush, skin','import brush, skin, toys')
sub('make_pack.py','*skin.JOBS)]','*skin.JOBS, *toys.JOBS)]')
sub('make_pack.py','subprocess.run([sys.executable, "-I", os.path.join(HERE, "skin.py"), tmp], check=True)','subprocess.run([sys.executable, "-I", os.path.join(HERE, "skin.py"), tmp], check=True); subprocess.run([sys.executable, "-I", os.path.join(HERE, "toys.py"), tmp], check=True)')
