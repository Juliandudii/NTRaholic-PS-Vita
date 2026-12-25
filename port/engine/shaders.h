// The same small shaders twice: GLSL for the test build, Cg for the console.
#pragma once
enum Prog { P_TEX, P_CLIP, P_ALPHA, P_STRAIGHT, P_PMA, P_COPY, P_OVERLAY, P_SOFT, P_HUE, P_SDF, P_VIG, P_GRADE, P_L2D, P_L2DM, P_MASK, P_L2DC, P_MASKIN, P_N };
#ifdef __vita__
#define VS2(k_) "void main(float2 p, float2 t, float4 c, float4 out o : POSITION, float2 out v : TEXCOORD0, float4 out k : COLOR0, float2 out g : TEXCOORD1) { o = float4(p, 0.0f, 1.0f); v = t; k = " k_ "; g = p * 0.5f + 0.5f; }"
#define VSL2D "void main(float2 p, float2 t, uniform float4 xa, uniform float4 xb, uniform float4 mt, float4 out o : POSITION, float2 out v : TEXCOORD0, float2 out g : TEXCOORD1) { o = float4(dot(xa.xyz, float3(p, 1.0f)), dot(xb.xyz, float3(p, 1.0f)), 0.0f, 1.0f); v = t; g = p * mt.xy + mt.zw; }"
#define VSM "void main(float2 p, float2 t, uniform float4 xa, uniform float4 xb, float4 out o : POSITION, float2 out v : TEXCOORD0) { o = float4(dot(xa.xyz, float3(p, 1.0f)), dot(xb.xyz, float3(p, 1.0f)), 0.0f, 1.0f); v = t; }"
#define FSM(args, body) "#define OUT(x) return (x)\nfloat4 main(float2 v : TEXCOORD0, uniform sampler2D s" args ") : COLOR { " body " }"
#define FS(args, body) "#define OUT(x) return (x)\nfloat4 main(float2 v : TEXCOORD0, float4 k : COLOR0, float2 g : TEXCOORD1, uniform sampler2D s" args ") : COLOR { " body " }"
#define FSL(args, body) "#define OUT(x) return (x)\nfloat4 main(float2 v : TEXCOORD0, float2 g : TEXCOORD1, uniform sampler2D s" args ") : COLOR { " body " }"
#define GRAB ", uniform sampler2D b"
#define U4(n) ", uniform float4 " #n
#define SAMPLER(n) ", uniform sampler2D " #n
#else
#define VS2(k_) "attribute vec2 p; attribute vec2 t; attribute vec4 c; varying vec2 v; varying vec4 k; varying vec2 g; void main() { gl_Position = vec4(p, 0.0, 1.0); v = t; k = " k_ "; g = p * 0.5 + 0.5; }"
#define VSL2D "attribute vec2 p; attribute vec2 t; uniform vec4 xa; uniform vec4 xb; uniform vec4 mt; varying vec2 v; varying vec2 g; void main() { gl_Position = vec4(dot(xa.xyz, vec3(p, 1.0)), dot(xb.xyz, vec3(p, 1.0)), 0.0, 1.0); v = t; g = p * mt.xy + mt.zw; }"
#define PRE "precision highp float;\n#define float2 vec2\n#define float3 vec3\n#define float4 vec4\n#define tex2D texture2D\n#define lerp mix\n#define saturate(x) clamp(x, 0.0, 1.0)\n#define OUT(x) gl_FragColor = (x)\nuniform sampler2D s; varying vec2 v; varying vec2 g; "
#define FS(args, body) PRE "varying vec4 k; " args " void main() { " body " }"
#define FSL(args, body) PRE args " void main() { " body " }"
#define VSM "attribute vec2 p; attribute vec2 t; uniform vec4 xa; uniform vec4 xb; varying vec2 v; void main() { gl_Position = vec4(dot(xa.xyz, vec3(p, 1.0)), dot(xb.xyz, vec3(p, 1.0)), 0.0, 1.0); v = t; }"
#define FSM(args, body) "precision highp float;\n#define float2 vec2\n#define float4 vec4\n#define tex2D texture2D\n#define OUT(x) gl_FragColor = (x)\nuniform sampler2D s; varying vec2 v; " args " void main() { " body " }"
#define GRAB "uniform sampler2D b; "
#define U4(n) "uniform vec4 " #n "; "
#define SAMPLER(n) "uniform sampler2D " #n "; "
#endif
// Colours are multiplied by their alpha everywhere: in the pictures, in all results, and for the first four programs in the vertex colour, too.
#ifdef __vita__
#define VS2M VS2("float4(c.rgb * c.a, c.a)")
#else
#define VS2M VS2("vec4(c.rgb * c.a, c.a)")
#endif
#define VS2D VS2("c")
static const char* const vsrc[P_N] = {VS2M, VS2M, VS2M, VS2M, VS2D, VS2D, VS2D, VS2D, VS2D, VS2D, VS2D, VS2D, VSL2D, VSL2D, VSL2D, VSL2D, VSM};
static const char* const fsrc[P_N] = {
  /* P_TEX */ FS("", "OUT(tex2D(s, v) * k);"),
  /* P_CLIP */ FS(U4(u), "float4 q = tex2D(s, v) * k; if (q.a < u.x) discard; OUT(q);"),
  /* P_ALPHA: pictures without colours, like letters */ FS("", "OUT(k * tex2D(s, v).a);"),
  /* P_STRAIGHT: what another camera has drawn; the game multiplies it once more */ FS("", "float4 q = tex2D(s, v); OUT(float4(q.rgb * q.a, q.a) * k);"),
  /* P_PMA: the vertex colour is multiplied already */ FS("", "OUT(tex2D(s, v) * k);"),
  /* P_COPY */ FS("", "OUT(tex2D(s, v));"),
  /* P_OVERLAY */ FS(GRAB, "float4 q = tex2D(s, v); q = float4(q.rgb / max(q.a, 0.002), q.a) * k; float3 d = tex2D(b, g).rgb; float3 lo = q.rgb * d * 2.0; float3 hi = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - d) * 2.0 * (float3(1.0, 1.0, 1.0) - q.rgb); float3 r = lerp(lo, hi, step(float3(0.5, 0.5, 0.5), d)); OUT(float4(saturate(r) * q.a, q.a));"),
  /* P_SOFT */ FS(GRAB, "float4 q = tex2D(s, v); q = float4(q.rgb / max(q.a, 0.002), q.a) * k; float3 d = tex2D(b, g).rgb; float3 one = float3(1.0, 1.0, 1.0); float3 lo = d - d * (one - q.rgb * 2.0) * (one - d); float3 w = lerp(d * ((d * 16.0 - one * 12.0) * d + one * 4.0), sqrt(d) - d, step(float3(0.25, 0.25, 0.25), d)); float3 hi = d + (q.rgb * 2.0 - one) * w; float3 r = lerp(lo, hi, step(float3(0.5, 0.5, 0.5), q.rgb)); OUT(float4(saturate(r) * q.a, q.a));"),
  /* P_HUE */ FS(GRAB, "float4 q = tex2D(s, v); q = float4(q.rgb / max(q.a, 0.002), q.a) * k; float3 d = tex2D(b, g).rgb; float l = dot(d, float3(0.3, 0.59, 0.11)) - dot(q.rgb, float3(0.3, 0.59, 0.11)); float3 r = q.rgb + float3(l, l, l); OUT(float4(saturate(r) * q.a, q.a));"),
  // distance field text; u: scale, bias of the outer and inner edge, outline strength; oc: outline colour; w: shadow offset (uv), scale, bias; wc: shadow colour
  /* P_SDF */ FS(U4(u) U4(oc) U4(w) U4(wc), "float t = tex2D(s, v).a * u.x; float4 f = float4(k.rgb, 1.0); float4 e = lerp(f, float4(oc.rgb * oc.a, oc.a), u.w); float4 q = lerp(e, f, saturate(t - u.z)) * saturate(t - u.y); float h = saturate(tex2D(s, v - w.xy).a * w.z - w.w); q = q + float4(wc.rgb * wc.a, wc.a) * h * (1.0 - q.a); OUT(q * k.a);"),
  // darker screen edges, multiplied with the picture; u: strength, falloff, roundness, aspect; w: centre; wc: colour
  /* P_VIG */ FS(U4(u) U4(w) U4(wc), "float2 d = abs(v - w.xy) * u.x; d.x = d.x * u.w; d = pow(saturate(d), float2(u.z, u.z)); float f = pow(saturate(1.0 - dot(d, d)), u.y); float3 r = pow(lerp(wc.rgb, float3(1.0, 1.0, 1.0), f), float3(0.47, 0.47, 0.47)); OUT(float4(r, 1.0));"),
  // a little more contrast and saturation: close to what Unity's grade of the home scene does to the picture; u: strength
  /* P_GRADE */ FS(U4(u), "float3 d = tex2D(s, v).rgb; float3 l = d * d * (d * (d * -0.2369 + 0.4797) + 0.8094); float y = dot(l, float3(0.2126729, 0.7151522, 0.0721750)); l = l + (l - float3(y, y, y)) * 0.1786; OUT(float4(lerp(d, sqrt(saturate(l)), u.x), 1.0));"),
  /* P_L2D */ FSL(U4(u), "OUT(tex2D(s, v) * u);"),
  /* P_L2DM */ FSL(U4(u) U4(ch) U4(iv) SAMPLER(b), "float m = dot(tex2D(b, g), ch); m = iv.x + m * iv.y; OUT(tex2D(s, v) * u * m);"),
  /* P_MASK */ FSL(U4(ch) U4(u), "float2 i = step(u.xy, g) * step(g, u.zw); OUT(ch * (tex2D(s, v).a * i.x * i.y));"),
  /* P_L2DC: in full opacity */ FSL("", "OUT(tex2D(s, v));"),
  /* P_MASKIN: a mask that lies completely inside of its place */ FSM(U4(ch), "OUT(ch * tex2D(s, v).a);"),
};
