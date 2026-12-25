# Test tool: turns the port's Cg shaders into C++ functions for the simulated graphics chip, with the tables a shader compiler makes of their parameters.
#   shaders_cpu.py <port folder> <output.inc>
import re, subprocess, sys, tempfile, os
port, out = sys.argv[1:3]
with tempfile.TemporaryDirectory() as t:
    open(t + "/p.cpp", "w").write('#define __vita__\n#include "%s/engine/shaders.h"\n#include <cstdio>\nint main() { for (int i = 0; i < P_N; i++) printf("%%s%%c%%s%%c", vsrc[i], 1, fsrc[i], 1); }\n' % port)
    subprocess.check_call(["g++", "-w", "-o", t + "/p", t + "/p.cpp"]); src = subprocess.check_output([t + "/p"]).decode().split("\x01")[:-1]
o = ["// made by shaders_cpu.py"]; cases = {0: [], 1: []}; tables = []; seen = {}
for n, text in enumerate(src):
    stage, idx = n % 2, n // 2; m = re.search(r"(?:void|float4) main\((.*)\)( : COLOR)? \{(.*)\}\s*$", text, re.S); assert m, text; args, body = m.group(1), m.group(3); defs = text[:m.start()]
    if (stage, text) in seen: cases[stage].append((idx, seen[stage, text][0])); tables.append((stage, idx, seen[stage, text][1])); continue
    pars, call, sig = [], [], []; word = attr = unit = 0
    for a in args.split(","):
        a = a.strip(); sem = re.search(r":\s*(\w+)$", a); a = re.sub(r"\s*:\s*\w+$", "", a); w = a.split(); typ = [x for x in w if x.startswith(("float", "sampler"))][0]; name = w[-1]; k = {"float2": 2, "float3": 3, "float4": 4}.get(typ, 0)
        slot = {"POSITION": "o.pos", "TEXCOORD0": "o.v", "COLOR0": "o.k", "TEXCOORD1": "o.g"}.get(sem and sem.group(1)); used = re.search(r"\b%s\b" % name, body)
        if "out" in w: call.append(slot); sig.append("%s& %s" % (typ, name))
        elif "uniform" in w:
            sig.append("%s %s" % (typ, name))
            if typ == "sampler2D": call.append("T[%d]" % unit); used and pars.append((name, 2, 0, 1, 0, 1, unit)); unit += 1
            else: call.append("(U ? *(const float4*)(U + %d) : float4(0, 0, 0, 0))" % word); used and pars.append((name, 1, 0, k, 14, 1, word)); word += 4 if used else 0
        elif stage: call.append(slot); sig.append("%s %s" % (typ, name))
        else: call.append("cut%d(A[%d])" % (k, attr // 4)); sig.append("%s %s" % (typ, name)); pars.append((name, 0, 0, k, 0, 1, attr)); attr += 4
    f = "%s_%d" % ("fs" if stage else "vs", idx); o.append(re.sub(r"#define OUT.*\n", "", defs) + "static %s %s(%s) {%s}" % ("float4" if stage else "void", f, ", ".join(sig), body.replace("OUT(", "return (")))
    line = "%s(%s)" % (f, ", ".join(call)); seen[stage, text] = (line, pars); cases[stage].append((idx, line)); tables.append((stage, idx, pars))
res = ["#define rgb rgb_()", "#define xy xy_()", "#define zw zw_()", "#define xyz xyz_()", "#define discard return (g_kill = true, float4(0, 0, 0, 0))"] + o[1:] + ["#undef " + x for x in ("rgb", "xy", "zw", "xyz", "discard")]
res.append("static void run_vs(int n, const float4* A, const float* U, Var& o) { switch (n) { %s } }" % " ".join("case %d: %s; break;" % c for c in cases[0]))
res.append("static float4 run_fs(int n, const Var& o, const float* U, const Tex* T) { switch (n) { %s } return float4(1, 0, 1, 1); }" % " ".join("case %d: return %s;" % c for c in cases[1]))
res.append("struct ParT { const char* name; int cat, type, comps, box, arr, res; }; struct ShT { int stage, idx, n; ParT p[8]; }; static const ShT sht[] = {%s};" % ", ".join("{%d, %d, %d, {%s}}" % (s, i, len(p), ", ".join('{"%s", %d, %d, %d, %d, %d, %d}' % q for q in p)) for s, i, p in tables))
open(out, "w").write(o[0] + "\n" + "\n".join(res) + "\n")
