# Compare the figures written in the documents with values recomputed from the data tables.
import csv,json,re,sys,os
O,S=sys.argv[1:3]; R=lambda n:list(csv.DictReader(open(f'{O}/data/{n}',encoding='utf-8')))
D={f:open(f'{O}/{f}',encoding='utf-8').read() for f in('README.md','ANALYSIS.md','PLAN.md','DOCS.md')}
t=R('textures.csv');sc=R('scenes.csv');m=R('live2d_models.csv');a=R('audio.csv');b=R('build_pins.csv');ic=R('engine_calls.csv');ni=R('native_imports.csv')
mb=lambda rs,c:sum(int(r[c]) for r in rs)/1e6
f=lambda x:f'{x:,.0f}'
fail=0
def need(doc,text,why=''):
    global fail
    ok=text in D[doc]; fail+=not ok
    if not ok: print('MISSING in',doc,':',text,'|',why)
tot=mb(t,'pc_bytes'); vit=mb(t,'vita_bytes')
need('ANALYSIS.md',f'{len(t):,} textures, {f(tot)} MB'); need('ANALYSIS.md',f'{vit:.0f} MB in all'); need('README.md',f'about {vit:.0f} MB'); need('README.md',f'{tot/1000:.2f} GB')
for k,n in(('RGBA32','RGBA32, uncompressed'),('RGB24','RGB24, uncompressed'),('DXT5','DXT5'),('DXT1','DXT1'),('Alpha8','Alpha8 (fonts)'),('BC7','BC7')):
    r=[x for x in t if x['format']==k]; need('ANALYSIS.md',f'| {n} | {len(r):,} | {f(mb(r,"pc_bytes"))} MB |')
unc=sum(mb([x for x in t if x['format']==k],'pc_bytes') for k in('RGBA32','RGB24')); need('ANALYSIS.md',f'{100*unc/tot:.0f}% of the data is uncompressed')
c=[r for r in t if r['clear_share']!='']; w=lambda r:int(r['width'])*int(r['height'])
need('ANALYSIS.md',f"{100*sum(float(r['clear_share'])*w(r) for r in c)/sum(map(w,c)):.0f}% of all pixels")
pot=lambda x:x&(x-1)==0
need('ANALYSIS.md',f"{sum(not(pot(int(r['width'])) and pot(int(r['height']))) for r in t):,} textures don't have power-of-two sides")
assert sum(max(int(r['width']),int(r['height']))>4096 for r in t)==4; need('ANALYSIS.md','Four are larger'); need('ANALYSIS.md',f"{sum(r['filter']=='point' for r in t)} textures are pixel art"); need('ANALYSIS.md',f"is {max(int(r['pc_bytes']) for r in t)/1e6:.0f} MB by itself")
need('ANALYSIS.md',f'one twelfth'); assert 11.5<tot/vit<12.5
for r in sc:
    o=int(r['objects']); need('ANALYSIS.md',f"{o:,}",r['scene']); need('ANALYSIS.md',f"{100*int(r['inactive_objects'])/o:.0f}%",r['scene'])
    if r['textures_referenced_pc_mb']: need('ANALYSIS.md',f"{f(float(r['textures_referenced_pc_mb']))} MB",r['scene'])
    pc,v=float(r['textures_active_pc_mb']),float(r['textures_active_and_animated_vita_mb']); g=lambda x:f'{x:.0f}' if x>=.95 else f'{x:.1f}'
    if r['index'] not in '6': need('ANALYSIS.md',f'{g(pc)} → {g(v)} MB',r['scene'])
    if float(r['sprite_coverage_screens']): need('ANALYSIS.md',r['sprite_coverage_screens'],r['scene'])
h=sc[2]; need('PLAN.md',f"{float(h['textures_active_and_animated_vita_mb']):.0f} MB of textures in use at load"); need('PLAN.md',f"{float(h['textures_on_any_renderer_vita_mb']):.0f} MB, so rarely"); need('PLAN.md',h['sprite_coverage_screens']+' full-screen layers')
need('PLAN.md','8–11 ms'); assert (round(13.8*.58),round(13.8*.79))==(8,11)
g=lambda c:(min(float(r[c]) for r in m),max(float(r[c]) for r in m))
need('ANALYSIS.md','%.0f–%.0f drawable meshes'%g('drawables')); lo,hi=g('vertices'); need('ANALYSIS.md',f'{round(lo,-2):,.0f}–{round(hi,-2):,.0f} vertices'); need('ANALYSIS.md','%.0f–%.0f meshes that are clipped'%g('masked_drawables')); need('ANALYSIS.md','%.0f–%.0f textures'%g('textures')); print('parameters in csv',g('parameters'))
need('ANALYSIS.md','0.7–1.4 ms'); assert (round(min(float(r['est_core_ms_low']) for r in m),1),round(min(float(r['est_core_ms_high']) for r in m),1))==(.7,1.4)
need('ANALYSIS.md','4.1–8.4 ms'); assert (round(g('est_core_ms_low')[1],1),round(g('est_core_ms_high')[1],1))==(4.1,8.4)
need('PLAN.md','1–7.5 ms'); print('submit',g('est_draw_submit_ms'),'median core',sorted(float(r['est_core_ms_low']) for r in m)[9],sorted(float(r['est_core_ms_high']) for r in m)[9])
need('ANALYSIS.md',f"{len(a):,} clips, {sum(float(r['seconds']) for r in a)/3600:.1f} hours, {mb(a,'bytes'):.0f} MB"); need('ANALYSIS.md',f"{sum(r['load_type']=='decompress_on_load' for r in a):,} are set to unpack"); need('ANALYSIS.md','about 1.7 GB'); assert 1.65<sum(float(r['seconds'])*int(r['channels'])*int(r['hz'])*2 for r in a)/1e9<1.75
need('ANALYSIS.md',f"{len(b)} files, {sum(int(r['bytes']) for r in b)/1e9:.2f} GB"); need('ANALYSIS.md',f'{len(ic)} different Unity engine calls'); need('ANALYSIS.md',f'{len(ni)} native functions')
from collections import Counter
k=Counter(r['library'] for r in ni); need('ANALYSIS.md',f"{k['Live2DCubismCore']} to the Live2D core and {k['steam_api64']} to Steam")
gl=open(O+'/data/glyphs.txt',encoding='utf-8').read().rstrip('\n'); need('ANALYSIS.md',f'{len(gl):,} different characters'); need('README.md',f'{len(gl):,} characters')
for fn,pre in(('level2','45,718 | 22,975 (50%)'),('level7','15,672 | 7,201 (46%)'),('resources.assets','56,910 | 30,696 (54%)'),('level0','2,655 | 1,164 (44%)')):
    d=json.load(open(f'{S}/l2dparts_{fn}.json')); n=d['per']['Drawables']+d['comp']['Drawables']['CubismDrawable']; assert f"{d['objects']:,} | {n:,} ({100*n/d['objects']:.0f}%)"==pre,(fn,n); need('ANALYSIS.md',pre)
need('PLAN.md','3515f0050b7f7a40cfc8f534a92b42d847a6c9d8d46d018b1e47eaec5bebc733'); assert any(r['sha256'].startswith('3515f0050b7f7a40') and r['path'].endswith('Managed/Assembly-CSharp.dll') for r in b)
js=re.search(r'```json\n(.*?)```',D['PLAN.md'],re.S).group(1); json.loads(js); print('manifest excerpt is valid JSON')
print('load yardstick s',45718*44.4/115945,45718*13.9/42033,23000*44.4/115945,23000*13.9/42033)
print('card GB',(vit*.167+193+113)/1000,(vit+193+113)/1000,'packed',vit*.167)
# ADDED CHECKS: physics rigs, fonts, handlers in attached scripts, file count
import glob
P=[x for q in glob.glob(S+'/l2dphys_*.json') for x in json.load(open(q))]
need('ANALYSIS.md',f'{len(P)} of the 64 models'); need('PLAN.md',f'{len(P)} models use it'); need('ANALYSIS.md',f'up to {max(x[0] for x in P)} chains and {max(x[3] for x in P)} points')
U=[json.load(open(q)) for q in glob.glob(S+'/fontuse_*.json')]; need('ANALYSIS.md',f"**{sum(v for d in U for k,v in d['fonts'].items() if 'default resources' in k):,} of the text fields"); need('ANALYSIS.md',f"{sum(d['n'] for d in U):,} text fields")
att={l.strip() for l in open(S+'/attached.txt') if l.strip()}; H=Counter()
for d,_,fs in os.walk(S+'/src/Assembly-CSharp'):
    for x in fs:
        if x[:-3] in att and d.endswith('Assembly-CSharp'):
            q=open(os.path.join(d,x),encoding='utf-8',errors='replace').read()
            for k,r in(('press',r'void\s+OnMouse(?:Down|Up|UpAsButton)\s*\('),('hover',r'void\s+OnMouse(?:Enter|Exit)\s*\('),('ui',r'void\s+OnPointerEnter\s*\('),('cur',r'Cursor\.SetCursor\s*\('),('find',r'FindObjectOfType(?:<[^>]*>)?\s*\(')): H[k]+=len(re.findall(r,q))
need('ANALYSIS.md',f"{H['press']} press and release handlers"); need('ANALYSIS.md',f"{H['hover']} enter and exit handlers on scene objects, {H['ui']} interface scripts, {H['cur']} places"); need('PLAN.md',f"Cursor pictures, {H['cur']} places"); need('ANALYSIS.md',f"{H['find']} `FindObjectOfType` sites")
print('handlers',dict(H))
print('FAILED' if fail else 'all figures match',fail)
