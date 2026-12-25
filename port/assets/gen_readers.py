#!/usr/bin/env python3
"""Writes engine/unity_types.h/.cpp: C++ structs and readers for Unity's own classes, made from the type
trees of the Unity version the game was built with. Needs: pip install UnityPy. Contains no game data."""
import sys, os, re
from UnityPy.helpers.Tpk import get_typetree_node
from UnityPy.helpers.UnityVersion import UnityVersion
VER = "2020.3.25f1"
CLASSES = {1:'GameObject',4:'Transform',13:'InputManager',19:'Physics2DSettings',20:'Camera',21:'Material',23:'MeshRenderer',28:'Texture2D',33:'MeshFilter',43:'Mesh',48:'Shader',49:'TextAsset',50:'Rigidbody2D',58:'CircleCollider2D',60:'PolygonCollider2D',61:'BoxCollider2D',70:'CapsuleCollider2D',74:'AnimationClip',78:'TagManager',82:'AudioSource',83:'AudioClip',84:'RenderTexture',91:'AnimatorController',95:'Animator',96:'TrailRenderer',115:'MonoScript',128:'Font',141:'BuildSettings',147:'ResourceManager',198:'ParticleSystem',199:'ParticleSystemRenderer',212:'SpriteRenderer',213:'Sprite',222:'CanvasRenderer',223:'Canvas',224:'RectTransform',225:'CanvasGroup',320:'PlayableDirector',331:'SpriteMask'}
PRIM = {'SInt8':'int8_t','UInt8':'uint8_t','char':'uint8_t','SInt16':'int16_t','short':'int16_t','UInt16':'uint16_t','unsigned short':'uint16_t','SInt32':'int32_t','int':'int32_t','UInt32':'uint32_t','unsigned int':'uint32_t','Type*':'int32_t','SInt64':'int64_t','long long':'int64_t','UInt64':'uint64_t','unsigned long long':'uint64_t','FileSize':'uint64_t','float':'float','double':'double','bool':'bool'}
FIXED = {('Vector2f',2):'V2',('Vector3f',3):'V3',('float3',3):'V3',('Vector4f',4):'V4',('float4',4):'V4',('Quaternionf',4):'V4',('ColorRGBA',4):'V4',('Matrix4x4f',16):'M44'}
structs = {}; order = []; used = {}
def al(n): return bool((n.m_MetaFlag or 0) & 0x4000)
def san(s): s = re.sub(r'\W', '_', s); s = '_' + s if s[0].isdigit() else s; return s + '_' if s in ('int','float','default','class','struct','register','new','delete','template','typename','operator','private','public','union') else s
def typ(n):
    """returns (C++ type, read statement with %s for the target); alignment of the node itself included"""
    t, k, a = n.m_Type, n.m_Children, ' r.al();' if al(n) else ''
    if t == 'string': return 'std::string', 'rd(r, %s);'
    if t.startswith('PPtr<'): return 'PP', 'rd(r, %s);' + a
    if t in PRIM: return PRIM[t], 'rd(r, %s);' + a
    if t == 'TypelessData': return 'Blob', '%s = r.blob(); r.al();'
    if k and k[0].m_Type == 'Array': arr = k[0]
    elif t == 'Array': arr = n
    else: arr = None
    if arr is not None:
        et, es = typ(arr.m_Children[1]); post = ' r.al();' if al(arr) or al(n) else ''
        if et == 'uint8_t' and 'al()' not in es: return 'Blob', '%s = r.blob();' + post
        if et == 'bool' and 'al()' not in es: return 'std::vector<uint8_t>', '{ uint32_t n = r.count(); %s.assign(r.p, r.p + n); r.p += n; }' + post
        if et in ('int8_t','int16_t','uint16_t','int32_t','uint32_t','int64_t','uint64_t','float','double','V2','V3','V4','M44') and 'al()' not in es:
            return f'std::vector<{et}>', '{ uint32_t n = r.count(sizeof(' + et + ')); %s.resize(n); if (n) memcpy((void*)%s.data(), r.p, n * sizeof(' + et + ')); r.p += n * sizeof(' + et + '); }' + post
        return f'std::vector<{et}>', '{ uint32_t n = r.count(); %s.resize(n); for (auto& i : %s) { ' + es.replace('%s', 'i') + ' } }' + post
    if (t, len(k)) in FIXED and all(c.m_Type == 'float' for c in k): return FIXED[(t, len(k))], 'rd(r, %s);' + a
    return struct(n, None), 'rd(r, %s);' + a
def struct(n, name):
    f = []; s = []
    for c in n.m_Children:
        ct, cs = typ(c); m = san(c.m_Name); f.append(f'{ct} {m}{{}};'); s.append(cs.replace('%s', 'v.' + m))
    body = ' '.join(f); read = ' '.join(s); key = (body, read)
    if name is None:
        if n.m_Type == 'pair': return pair(f, s, key)
        if (n.m_Type, key) in structs: return structs[(n.m_Type, key)]
        name = 'T_' + san(n.m_Type); used[name] = used.get(name, 0) + 1
        if used[name] > 1: name += str(used[name])
        structs[(n.m_Type, key)] = name
    order.append((name, body, read)); return name
def pair(f, s, key):
    if ('pair', key) in structs: return structs[('pair', key)]
    used['T_pair'] = used.get('T_pair', 0) + 1; name = f"T_pair{used['T_pair']}"; structs[('pair', key)] = name; order.append((name, ' '.join(f), ' '.join(s))); return name
for cid, nm in CLASSES.items(): struct(get_typetree_node(cid, UnityVersion.from_str(VER)), 'U_' + nm)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")
with open(os.path.join(out, 'unity_types.h'), 'w') as h:
    h.write(f'// Made by assets/gen_readers.py from the type trees of Unity {VER}. Do not edit.\n#pragma once\n#include "reader.h"\n')
    for n, b, r in order: h.write(f'struct {n} {{ {b} }}; void rd(Rd& r, {n}& v);\n')
with open(os.path.join(out, 'unity_types.cpp'), 'w') as c:
    c.write('// Made by assets/gen_readers.py. Do not edit.\n#include "unity_types.h"\n')
    for n, b, r in order: c.write(f'void rd(Rd& r, {n}& v) {{ {r} }}\n')
print(len(order), 'structs')
