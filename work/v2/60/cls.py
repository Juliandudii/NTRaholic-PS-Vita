import sys,struct,collections
def u32(b,o): return struct.unpack_from('>I',b,o)[0]
D='/tmp/claude-0/s/686048721286/scratchpad/vdata/'
b=open(D+'resources.assets','rb').read(); ms=u32(b,20); base=struct.unpack_from('>Q',b,32)[0]; p=48
def cstr():
    global p
    e=b.index(b'\0',p); s=b[p:e]; p=e+1; return s
cstr(); p+=4; p+=1; nt=struct.unpack_from('<i',b,p)[0]; p+=4; T=[]
for i in range(nt):
    c=struct.unpack_from('<i',b,p)[0]; p+=4+1+2
    if c==114: p+=16
    p+=16; T.append(c)
no=struct.unpack_from('<i',b,p)[0]; p+=4; C=collections.Counter(); N=collections.Counter()
for i in range(no):
    p=(p-48+3)//4*4+48 if False else (p+3)&~3
    pid,off,size,ty=struct.unpack_from('<qqIi',b,p); p+=24; C[T[ty]]+=size; N[T[ty]]+=1
names={1:'GameObject',4:'Transform',28:'Texture2D',43:'Mesh',49:'TextAsset',74:'AnimationClip',83:'AudioClip',91:'AnimatorController',95:'Animator',114:'MonoBehaviour',128:'Font',213:'Sprite',21:'Material',48:'Shader',212:'SpriteRenderer',222:'CanvasRenderer',224:'RectTransform'}
print(no,'objects')
for c,s in C.most_common(14): print('%-20s %6d %10d'%(names.get(c,c),N[c],s))
