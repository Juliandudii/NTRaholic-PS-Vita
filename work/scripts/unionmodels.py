import json,sys
from collections import Counter
S=sys.argv[1]; t=Counter(); n=0
for f in ('level0','level2','level7','resources.assets'):
    d=json.load(open(f'{S}/l2dparts_{f}.json')); n+=d['models']; dr=d['per']['Drawables']; me=d['comp']['Drawables']['CubismDrawable']; tot=d['objects']
    disp=sum(d['comp'][g].get(k,0) for g in('Parameters','Parts') for k in('CubismDisplayInfoParameterName','CubismDisplayInfoPartName'))
    print(f,'models',d['models'],'drawables',me,'| objects under Drawables + their meshes',dr+me,f'= {100*(dr+me)/tot:.0f}% of {tot} | editor-only name labels',disp)
print('models',n)
