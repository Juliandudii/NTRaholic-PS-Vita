import csv,json,os,re,sys
from collections import Counter
S,O=sys.argv[1:3]; J=lambda n:json.load(open(f'{S}/{n}'))
def out(n,head,rows):
    with open(f'{O}/data/{n}','w',newline='',encoding='utf-8') as f: csv.writer(f).writerows([head]+rows)
    print(n,len(rows))
T={(r['file'].lower(),int(r['path_id'])):r for r in csv.DictReader(open(f'{O}/data/textures.csv'))}
names=['menu','nightmarket','home scene_ryunosuke','balcony','switch_scene','delivery','galaxy_battle','hot_spring']
share={0:(2655,1642,1,775),1:(4752,0,0,4106),2:(45718,34022,25,44003),3:(877,0,0,632),4:(508,0,0,441),5:(2113,0,0,1904),6:(598,0,0,390),7:(15672,10025,6,14522)}
objs={3:877,4:508,5:2113,6:598}
cover={0:('0.0',0),1:('3.3',1),2:('13.8',6),3:('4.6',1),4:('0.0',0),5:('0.0',0),6:('0.0',0),7:('6.0',1)}
sc=[];st=[]
for i,n in enumerate(names):
    w=J(f'ws_{i}.json'); K=lambda x:{(a.lower(),b) for a,b in w[x]}&set(T)
    act,an,ren,scr=K('active'),K('anim_active'),K('rendered'),K('script')
    try: P=[(a.lower(),b) for a,b in J(f'preload_{i}.json')]
    except Exception: P=[]
    pre=set(P)&set(T); mb=lambda s,c:round(sum(int(T[k][c]) for k in s)/1e6,1)
    o=share.get(i,(objs.get(i,''),0,0,''))
    sc.append([i,n,o[0],o[1],o[2],o[3],w['gos'],w['active_gos'],len(pre) or '',mb(pre,'pc_bytes') if pre else '',mb(act,'pc_bytes'),mb(act|an,'vita_bytes'),mb(ren|an,'vita_bytes'),mb(pre,'vita_bytes') if pre else '',cover[i][0],cover[i][1]])
    for k in sorted(act|an|ren|scr|pre):
        u='active' if k in act else 'animated' if k in an else 'inactive_renderer' if k in ren else 'script_field' if k in scr else 'indirect'
        st.append([i,T[k]['file'],k[1],u,T[k]['vita_bytes']])
out('scenes.csv','index scene objects live2d_objects live2d_models inactive_objects gameobjects gameobjects_active_on_load textures_referenced textures_referenced_pc_mb textures_active_pc_mb textures_active_and_animated_vita_mb textures_on_any_renderer_vita_mb textures_referenced_vita_mb sprite_coverage_screens near_full_screen_layers'.split(),sc)
out('scene_textures.csv','scene file path_id use vita_bytes'.split(),st)
M=J('moccost.json')
rows=[]
for m in M:
    sub=round((m['meshes']+m['masked'])*0.022,2)
    rows.append([re.match(r'(\d+)',m['file']).group(1),m['canvas'][0],m['canvas'][1],m['textures'],m['meshes'],m['verts'],m['tris'],m['masked'],m['params'],m['deformers'],m['ms_lo'],m['ms_hi'],sub])
out('live2d_models.csv','resources_path_id canvas_width canvas_height textures drawables vertices triangles masked_drawables parameters deformers est_core_ms_low est_core_ms_high est_draw_submit_ms'.split(),rows)
A=J('audio.json'); F={0:'PCM',1:'Vorbis',2:'ADPCM'}; L={0:'decompress_on_load',1:'compressed_in_memory',2:'streaming'}
rows=[[k.split('|')[0],k.split('|')[1],round(v['len'],2),v['ch'],v['hz'],v['size'],F.get(v['fmt'],v['fmt']),L.get(v['load'],v['load']),v['src']] for k,v in sorted(A.items(),key=lambda x:(x[0].split('|')[0],int(x[0].split('|')[1])))]
out('audio.csv','file path_id seconds channels hz bytes format load_type source'.split(),rows)
print('  audio check: clips',len(rows),'hours',round(sum(r[2] for r in rows)/3600,2),'MB',round(sum(r[5] for r in rows)/1e6,1),Counter((r[6],r[7]) for r in rows),'over 30 s:',sum(r[2]>30 for r in rows),'PCM16 MB',round(sum(r[2]*r[3]*r[4]*2 for r in rows)/1e6))
D=J('shaders.json'); info={s['name']:s for s in D['shaders']}
plan={'Live2D Cubism/Unlit':'write in Cg (plain, masked, inverted mask; blend factors come from the material)','Live2D Cubism/Mask':'write in Cg; also needs the mask pass rewritten without CommandBuffer','builtin:unity_builtin_extra:10753':'Sprites/Default: built into Radical','builtin:unity_builtin_extra:10757':'Sprites/Mask: built into Radical','Spine/Skeleton':'write in Cg (straight and premultiplied alpha)','builtin:unity default resources:10101':'GUI/Text Shader (dynamic fonts): built into Radical','Legacy Shaders/Particles/Alpha Blended Premultiply':'built into Radical','Legacy Shaders/Particles/Additive':'built into Radical','Mobile/Unlit (Supports Lightmap)':'one object: write in Cg or swap to Unlit/Texture','TextMeshPro/Distance Field':'built into Radical (bevel not drawn)','TextMeshPro/Mobile/Distance Field':'built into Radical','TextMeshPro/Sprite':'built into Radical'}
rows=[]
for n,(a,b,kw) in sorted(D['use'].items(),key=lambda x:(-x[1][1],-x[1][0])):
    rows.append([n,a,b,'yes' if info.get(n,{}).get('grab') else 'no',' / '.join(sorted(k for k in kw if k)),plan.get(n,'not among Radical\'s built-ins: check whether anything visible uses it')])
rows.append(['PluginMaster/PsBlendModeSimple','created at run time',326,'no','','write in Cg with fixed blend states (normal, multiply, screen, add)'])
rows.append(['PluginMaster/PsBlendModeAccurate','created at run time',18,'yes','','no screen grab on the Vita: approximate 8 overlay, 4 soft light, 6 colour layers'])
rows.append(['UI/Default','built-in','all UI images','no','','built into Radical'])
rows.append(['Hidden/PostProcessing/* (22 shaders)','created at run time','','no','','replace the package at port level: vignette quad, home colour grading, bloom and grain dropped'])
out('shaders.csv','shader materials renderers screen_grab keywords plan'.split(),rows)
out('engine_calls.csv',['module','internal_call'],[l.rstrip('\n').split('\t') for l in open(S+'/closure_out/icalls.tsv')])
rows=[]
for l in open(S+'/closure_out/pinvokes.tsv'):
    a,b=l.strip().split('!'); rows.append([a,b,'open Cubism Core replacement' if a.startswith('Live2D') else 'stub, keep the playtime counter locally'])
out('native_imports.csv','library function plan'.split(),rows)
