// Turns one method's IL into a C++ function. The evaluation stack is tracked at translation time:
// cheap expressions stay as text, everything that touches memory or can throw becomes a block-local temporary.
using Mono.Cecil; using Mono.Cecil.Cil; using System.Globalization; using System.Text;

sealed class SV { public string E; public K Kd; public TI T; public bool Tmp, NN, Cond; public long? Const; public int[] L = None; public MI Ftn; public bool FtnVirt; public TI Tok; public FieldDefinition TokF; public static readonly int[] None = new int[0]; }

// everything a piece of generated text refers to, so each output file can declare exactly what it uses
sealed class Deps { public readonly HashSet<TI> Layout = new(), TIs = new(), Stat = new(), Inv = new(); public readonly HashSet<MI> Fn = new(), Ub = new(), Sd = new(), Gvm = new(); public readonly Dictionary<string, string> Str = new(); public readonly Dictionary<string, byte[]> Rva = new();
  public void Add(Deps o) { Layout.UnionWith(o.Layout); TIs.UnionWith(o.TIs); Stat.UnionWith(o.Stat); Inv.UnionWith(o.Inv); Fn.UnionWith(o.Fn); Ub.UnionWith(o.Ub); Sd.UnionWith(o.Sd); Gvm.UnionWith(o.Gvm); foreach (var k in o.Str) Str[k.Key] = k.Value; foreach (var k in o.Rva) Rva[k.Key] = k.Value; } }

sealed class Body {
  readonly MI m; readonly TI[] ta, ma; readonly StringBuilder o = new(); public readonly Deps D = new(); List<SV> st = new(); int tn, cur; Mono.Cecil.Cil.MethodBody b; IList<Instruction> ins; Dictionary<Instruction, int> ix;
  readonly SortedSet<string> decls = new(StringComparer.Ordinal); bool[] adrL, adrA, starg; Dictionary<int, List<(K, TI)>> entry = new(); int ssa;
  sealed class Reg { public int S, E, Id, Order; public List<ExceptionHandler> H = new(); public bool Fin, Fault; public List<int> Leaves = new(); public string Ex => "ex" + Id; public string Fs => "fs" + Id; }
  List<Reg> regs = new();
  public Body(MI m) { this.m = m; ta = m.Decl.Args; ma = m.MA; }

  // ---- helpers shared with the emitter
  public static K SK(TI t) => t.Kind switch { K.I1 or K.U1 or K.I2 or K.U2 or K.I4 or K.U4 => K.I4, K.I8 or K.U8 => K.I8, var k => k };
  static string CTy(K k, TI t) => k switch { K.I4 => "int32_t", K.I8 => "int64_t", K.R4 => "float", K.R8 => "double", K.N => "intptr_t", K.O => "Obj*", _ => t.C };
  public string C(TI t) { if (t.Kind == K.V) D.Layout.Add(t); return t.C; }
  public string Ti(TI t) { R.Need(t); D.TIs.Add(t); return "&TI_" + t.Name; }
  public string Fn(MI x) { x = R.Real(x); D.Fn.Add(x); foreach (var p in x.P) C(p); C(x.Ret); return x.C; }
  public static string Sig(MI x) { var p = new List<string>(); if (!x.Static) p.Add(x.Decl.IsVT ? "intptr_t" : "Obj*"); foreach (var q in x.P) p.Add(q.C); return string.Join(",", p); }
  string FnPtr(MI x) { foreach (var p in x.P) C(p); return "(" + C(x.Ret) + "(*)(" + string.Join(",", x.P.Select(p => p.C).Prepend("Obj*")) + "))"; }
  string Obj(TI t, string e) { D.Layout.Add(t); return "((O_" + t.Name + "*)" + e + ")"; }
  static string Str(string s) { var r = new StringBuilder("u\""); bool hex = false; foreach (var c in s) { if (c is '"' or '\\') { r.Append('\\').Append(c); hex = false; } else if (c >= 32 && c < 127 && !(hex && Uri.IsHexDigit(c)) && c != '?') { r.Append(c); hex = false; } else if (c < 0xa0 || c >= 0xd800 && c < 0xe000) { r.Append("\\x").Append(((int)c).ToString("x")); hex = true; if (true) { r.Append("\" u\""); hex = false; } } else { r.Append("\\u").Append(((int)c).ToString("x4")); hex = false; } } return r.Append('"').ToString(); }
  public static string StrLit(string s) => Str(s);
  string LStr(string s) { var n = "LS_" + W.Hash(s, 12); D.Str[n] = s; return "((Obj*)&" + n + ")"; }

  // ---- stack
  void Push(string e, K k, TI t = null, int[] l = null, bool tmp = false, bool nn = false) => st.Add(new SV { E = e, Kd = k, T = k == K.V ? t : t, L = l ?? SV.None, Tmp = tmp, NN = nn });
  SV Pop() { if (st.Count == 0) throw new Exception("stack empty"); var v = st[^1]; st.RemoveAt(st.Count - 1); return v; }
  void S(string s) => o.Append("  ").Append(s).Append('\n');
  SV PushTmp(string e, K k, TI t = null, bool nn = false) { if (k == K.V) C(t); var n = "t" + tn++; S($"{CTy(k, t)} {n} = {e};"); var v = new SV { E = n, Kd = k, T = t, Tmp = true, NN = nn }; st.Add(v); return v; }
  SV Mat(SV v) { if (v.Tmp || v.Const != null) return v; var n = "t" + tn++; if (v.Kd == K.V) C(v.T); S($"{CTy(v.Kd, v.T)} {n} = {v.E};"); return new SV { E = n, Kd = v.Kd, T = v.T, Tmp = true, NN = v.NN, Ftn = v.Ftn, FtnVirt = v.FtnVirt, Tok = v.Tok, TokF = v.TokF }; }
  void Spill(int local) { for (int i = 0; i < st.Count; i++) if (Array.IndexOf(st[i].L, local) >= 0) st[i] = Mat(st[i]); }
  static int[] Un(SV a, SV b) => a.L.Length == 0 ? b.L : b.L.Length == 0 ? a.L : a.L.Union(b.L).ToArray();
  void PushE(string e, K k, SV a, SV b = null, TI t = null) { var v = new SV { E = e, Kd = k, T = t, L = b == null ? a.L : Un(a, b) }; if (e.Length > 110) v = Mat(v); st.Add(v); }
  public string Co(SV v, TI t) { // value as storage type t
    switch (t.Kind) { case K.O: return v.Kd == K.O ? v.E : v.Const == 0 ? "nullptr" : $"(Obj*)(intptr_t)({v.E})"; case K.V: C(t); if (v.Kd == K.V) { if (v.T != t && v.T.C != t.C) return $"RE<{t.C}>({v.E})"; return v.E; } return v.Const == 0 ? t.C + "{}" : $"RE<{t.C}>({v.E})"; case K.N: return v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E; case K.R4: return v.Kd == K.R8 ? $"(float)({v.E})" : v.E; case K.R8: return v.E; default: return v.Kd == K.O ? $"({t.C})(intptr_t)({v.E})" : v.Kd is K.R4 or K.R8 ? $"({t.C})({v.E})" : v.Kd == K.V ? $"RE<{t.C}>({v.E})" : v.E; } }
  string Kc(SV v, K k, TI t) => k switch { K.O => v.Kd == K.O ? v.E : $"(Obj*)(intptr_t)({v.E})", K.N => v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E, K.I4 or K.I8 => v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E, _ => v.E };
  string NN(SV v) => v.Kd == K.N ? $"NN((Obj*)({v.E}))" : v.NN ? v.E : $"NN({v.E})";
  static readonly TI[] prim = new TI[1];
  void PushLoad(string e, TI t) { var k = SK(t); PushTmp(e, k, t); }

  // rule "ask": the native function gets the same arguments and says whether the method shall run
  string Ask(string f) { var t = m.P.Select(p => C(p)).ToList(); if (!m.Static) t.Insert(0, "Obj*"); return $"  uint8_t {f}({string.Join(", ", t)}); if (!{f}({string.Join(", ", t.Select((_, i) => "a" + i))})) return{(m.Def.ReturnType.FullName == "System.Void" ? "" : " {}")};\n"; }

  // ---- entry point
  public string Run() {
    if (m.TooDeep) return "  not_supported(\"generic nesting\");\n" + Ret0(); if (W.Dropped(m.Def)) return Ret0();
    if (R.Comparer(m) is MI cc) return $"  Obj* o = NEW({Ti(cc.Decl)}); {Fn(cc)}(o); return o;\n";
    b = R.BodyOf(m.Def); if (b == null) return "  not_supported(\"no body\");\n" + Ret0(); ins = b.Instructions; ix = new(); for (int i = 0; i < ins.Count; i++) ix[ins[i]] = i; int n = ins.Count;
    adrL = new bool[b.Variables.Count]; adrA = new bool[m.P.Length + 1]; starg = new bool[m.P.Length + 1]; foreach (var i in ins) { if (i.OpCode.Code == Code.Ldloca) adrL[((VariableReference)i.Operand).Index] = true; if (i.OpCode.Code == Code.Ldarga) adrA[Arg(i)] = true; if (i.OpCode.Code == Code.Starg) starg[Arg(i)] = true; }
    // try regions
    foreach (var h in b.ExceptionHandlers) { int s = ix[h.TryStart], e = h.TryEnd == null ? n : ix[h.TryEnd]; bool ct = h.HandlerType is ExceptionHandlerType.Catch or ExceptionHandlerType.Filter; Reg r = ct ? regs.LastOrDefault(x => x.S == s && x.E == e && !x.Fin && !x.Fault && ReferenceEquals(x, regs.Last(y => y.S == s && y.E == e))) : null; if (r == null) regs.Add(r = new Reg { S = s, E = e, Id = regs.Count, Order = regs.Count, Fin = h.HandlerType == ExceptionHandlerType.Finally, Fault = h.HandlerType == ExceptionHandlerType.Fault }); r.H.Add(h); }
    // block starts and reachability
    var lead = new bool[n + 1]; lead[0] = true; void Ld(Instruction t) { if (t != null) lead[ix[t]] = true; }
    for (int i = 0; i < n; i++) { var x = ins[i]; if (x.Operand is Instruction t) { Ld(t); lead[i + 1] = true; } else if (x.Operand is Instruction[] ts) { foreach (var q in ts) Ld(q); lead[i + 1] = true; } else if (x.OpCode.FlowControl is FlowControl.Return or FlowControl.Throw or FlowControl.Branch) lead[i + 1] = true; }
    foreach (var h in b.ExceptionHandlers) { Ld(h.TryStart); Ld(h.TryEnd); Ld(h.HandlerStart); Ld(h.HandlerEnd); Ld(h.FilterStart); }
    var reach = new bool[n + 1]; var wk = new Stack<int>(); void Go(int i) { if (i < n && !reach[i]) { reach[i] = true; wk.Push(i); } } Go(0);
    while (wk.Count > 0) { int i = wk.Pop(); foreach (var r in regs) if (i >= r.S && i < r.E) foreach (var h in r.H) { Go(ix[h.HandlerStart]); if (h.FilterStart != null) Go(ix[h.FilterStart]); }
      for (; ; i++) { var x = ins[i]; if (x.Operand is Instruction t) Go(ix[t]); if (x.Operand is Instruction[] ts) foreach (var q in ts) Go(ix[q]); if (x.OpCode.FlowControl is FlowControl.Return or FlowControl.Throw or FlowControl.Branch) break; if (i + 1 >= n) break; if (lead[i + 1]) { Go(i + 1); break; } } }
    var open = new Stack<Reg>(); var hstart = new Dictionary<int, Reg>(); foreach (var r in regs) foreach (var h in r.H) { hstart[ix[h.HandlerStart]] = r; if (h.FilterStart != null) hstart[ix[h.FilterStart]] = r; }
    bool live = false; int blockStart = 0;
    for (int i = 0; i <= n; i++) {
      if (i == n || lead[i]) { if (live) { Fall(i); S("}"); live = false; } }
      while (open.Count > 0 && open.Peek().E == i) Close(open.Pop());
      if (i == n) break;
      if (lead[i]) { var rs = regs.Where(r => r.S == i).OrderByDescending(r => r.E).ThenByDescending(r => r.Order).ToList(); int k = 0; o.Append($"L{i}_{k++}:;\n"); foreach (var r in rs) { S("try {"); open.Push(r); o.Append($"L{i}_{k++}:;\n"); if (!r.Fin && !r.Fault) decls.Add($"Obj* {r.Ex} = nullptr;"); else { decls.Add($"Obj* {r.Ex} = nullptr;"); decls.Add($"int {r.Fs} = 0;"); } }
        if (!reach[i]) continue; live = true; S("{"); st = new();
        if (hstart.TryGetValue(i, out var hr) && !(hr.Fin || hr.Fault)) st.Add(new SV { E = hr.Ex, Kd = K.O, Tmp = true, NN = true });
        else if (!hstart.ContainsKey(i) && entry.TryGetValue(i, out var es)) for (int d = 0; d < es.Count; d++) PushTmp(SVar(d, es[d]), es[d].Item1, es[d].Item2); }
      if (!live) continue; cur = i; try { Ins(ins[i]); } catch (Exception e) { throw new Exception($"{m.Key} at IL_{ins[i].Offset:x4} {ins[i]}: {e.Message}", e); }
      if (ins[i].OpCode.FlowControl is FlowControl.Return or FlowControl.Throw or FlowControl.Branch) { S("}"); live = false; } }
    var hdr = new StringBuilder(); for (int i = 0; i < b.Variables.Count; i++) if (usedL.Contains(i)) { var t = W.T(b.Variables[i].VariableType, ta, ma); hdr.Append($"  {C(t)} l{i}{(t.Kind == K.V ? "{}" : t.IsO ? " = nullptr" : " = 0")};\n"); }
    foreach (var d in decls) hdr.Append("  ").Append(d).Append('\n'); hdr.Append(o); hdr.Append("  __builtin_unreachable();\n"); return (W.Asks.TryGetValue(m.Def.DeclaringType.FullName + "::" + m.Def.Name, out var ask) ? Ask(ask) : "") + hdr.ToString(); }
  string Ret0() => m.Ret.Kind == K.Void ? "  return;\n" : "  return {};\n";
  readonly HashSet<int> usedL = new();
  int Arg(Instruction i) { var p = (ParameterReference)i.Operand; return m.Static ? p.Index : p.Index < 0 ? 0 : p.Index + 1; } // arg 0 is "this" for instance methods
  TI ArgT(int a) => m.Static ? m.P[a] : a == 0 ? (m.Decl.IsVT ? W.RefTo(m.Decl) : m.Decl) : m.P[a - 1];
  string SVar(int d, (K, TI) k) { var n = "s" + d + (k.Item1 == K.V ? "v" + k.Item2.Name : k.Item1.ToString().ToLower()); if (k.Item1 == K.V) C(k.Item2); decls.Add($"{CTy(k.Item1, k.Item2)} {n}{(k.Item1 == K.V ? "{}" : k.Item1 == K.O ? " = nullptr" : " = 0")};"); return n; }
  void Save(int target) { if (st.Count == 0) { return; } if (!entry.TryGetValue(target, out var es)) { es = st.Select(v => (v.Kd, v.Kd == K.V ? v.T : null)).ToList(); entry[target] = es; } if (es.Count != st.Count) throw new Exception($"stack depth differs at branch target: {es.Count} and {st.Count}"); for (int d = 0; d < es.Count; d++) S($"{SVar(d, es[d])} = {Kc(st[d], es[d].Item1, es[d].Item2)};"); }
  void Fall(int next) { if (next < ins.Count) Save(next); }
  string Lab(int t) { int k = 0; foreach (var r in regs) if (r.S == t && cur >= r.S && cur < r.E) k++; return $"L{t}_{k}"; }
  void Leave(int from, int t) { Reg f = null; foreach (var r in regs) if (r.Fin && from >= r.S && from < r.E && !(t >= r.S && t < r.E) && (f == null || r.S > f.S || r.S == f.S && r.E < f.E || r.S == f.S && r.E == f.E && r.Order < f.Order)) f = r; if (f == null) { int k = 0; foreach (var r in regs) if (r.S == t && from >= r.S && from < r.E) k++; S($"goto L{t}_{k};"); return; } int at = f.Leaves.IndexOf(t); if (at < 0) { f.Leaves.Add(t); at = f.Leaves.Count - 1; } S($"{f.Fs} = {at + 1}; goto L{ix[f.H[0].HandlerStart]}_0;"); }
  void Close(Reg r) { S($"}} catch (ManagedEx& e_) {{ {r.Ex} = e_.obj; }}"); if (r.Fin || r.Fault) { S($"{r.Fs} = 0; goto L{ix[r.H[0].HandlerStart]}_0;"); return; } foreach (var h in r.H) { if (h.HandlerType == ExceptionHandlerType.Filter) { S($"goto L{ix[h.FilterStart]}_0;"); return; } var t = W.T(h.CatchType, ta, ma); if (t == W.TObject || t == W.TException) { S($"goto L{ix[h.HandlerStart]}_0;"); return; } S($"if (isinst_({r.Ex}, {Ti(t)})) goto L{ix[h.HandlerStart]}_0;"); } S($"rethrow_({r.Ex});"); }
  void Cc(TI t) { if (t.Cctor == null || t == m.Decl && (m.Def.IsConstructor && m.Def.IsStatic || !t.BFI)) return; S($"CC({Ti(t)[1..]});"); }

  // ---- arithmetic
  static K Bin(SV a, SV b) => a.Kd is K.R8 || b.Kd is K.R8 ? K.R8 : a.Kd == K.R4 || b.Kd == K.R4 ? K.R4 : a.Kd is K.N or K.O || b.Kd is K.N or K.O ? K.N : a.Kd == K.I8 || b.Kd == K.I8 ? K.I8 : K.I4;
  static string Num(SV v) => v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E; static string U(K k) => k switch { K.I4 => "(uint32_t)", K.I8 => "(uint64_t)", K.N => "(uintptr_t)", _ => "" };
  static string UN(SV v, K k) => v.Kd == K.O ? $"(uintptr_t)({v.E})" : k is K.R4 or K.R8 ? v.E : $"{U(k)}({v.E})";
  void Arith(string op, bool un = false) { var y = Pop(); var x = Pop(); var k = Bin(x, y); PushE($"({Num(x)} {op} {Num(y)})", k, x, y); }
  string Cmp(string op, SV x, SV y, bool un) { var k = Bin(x, y); if (k is K.R4 or K.R8) { if (!un || op is "==" or "!=") return $"({x.E} {op} {y.E})"; var inv = op switch { "<" => ">=", ">" => "<=", "<=" => ">", _ => "<" }; return $"!({x.E} {inv} {y.E})"; } if (x.Kd == K.O && y.Kd == K.O) return op is "==" or "!=" ? $"({x.E} {op} {y.E})" : $"((uintptr_t){x.E} {op} (uintptr_t){y.E})"; if (un && op is not ("==" or "!=")) return $"({UN(x, k)} {op} {UN(y, k)})"; return $"({Num(x)} {op} {Num(y)})"; }
  void PushCond(string e, SV x, SV y) { var v = new SV { E = e, Kd = K.I4, Cond = true, L = Un(x, y) }; if (e.Length > 110) v = Mat(v); st.Add(v); }
  void Br(string cond, Instruction t) { Save(ix[t]); S($"if ({cond}) goto {Lab(ix[t])};"); }
  void BrC(string op, bool un, Instruction t) { var y = Pop(); var x = Pop(); if (st.Count > 0) { x = Mat(x); y = Mat(y); } Br(Cmp(op, x, y, un), t); }
  void Conv(string ty, bool uns = false) { var v = Pop(); bool r = v.Kd is K.R4 or K.R8; var e = v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E; string s; K k; switch (ty) {
      case "i1": s = $"(int32_t)(int8_t){(r ? "f2i" : "")}({e})"; k = K.I4; break; case "u1": s = $"(int32_t)(uint8_t){(r ? "f2i" : "")}({e})"; k = K.I4; break; case "i2": s = $"(int32_t)(int16_t){(r ? "f2i" : "")}({e})"; k = K.I4; break; case "u2": s = $"(int32_t)(uint16_t){(r ? "f2i" : "")}({e})"; k = K.I4; break;
      case "i4": if (v.Kd == K.I4) { st.Add(v); return; } s = r ? $"f2i({e})" : $"(int32_t)({e})"; k = K.I4; break; case "u4": if (v.Kd == K.I4) { st.Add(v); return; } s = r ? $"f2u({e})" : $"(int32_t)({e})"; k = K.I4; break;
      case "i8": if (v.Kd == K.I8) { st.Add(v); return; } s = r ? $"f2l({e})" : $"(int64_t)({e})"; k = K.I8; break; case "u8": if (v.Kd == K.I8) { st.Add(v); return; } s = r ? $"f2ul({e})" : v.Kd == K.I4 ? $"(int64_t)(uint32_t)({e})" : $"(int64_t)(uintptr_t)({e})"; k = K.I8; break;
      case "i": if (v.Kd == K.N) { st.Add(v); return; } s = r ? $"(intptr_t)f2l({e})" : $"(intptr_t)({e})"; k = K.N; break; case "u": if (v.Kd == K.N) { st.Add(v); return; } s = r ? $"(intptr_t)f2ul({e})" : v.Kd == K.I4 ? $"(intptr_t)(uint32_t)({e})" : $"(intptr_t)({e})"; k = K.N; break;
      case "r4": if (v.Kd == K.R4) { st.Add(v); return; } s = $"(float)({e})"; k = K.R4; break; case "r8": s = $"(double)({e})"; k = K.R8; break; case "r.un": s = $"(double){(v.Kd == K.I4 ? "(uint32_t)" : v.Kd is K.I8 or K.N ? "(uint64_t)" : "")}({e})"; k = K.R8; break; default: throw new Exception("conv " + ty); }
    var nv = new SV { E = s, Kd = k, L = v.L, NN = v.NN }; if (v.Const is long c && !r) { long q = ty switch { "i1" => (sbyte)c, "u1" => (byte)c, "i2" => (short)c, "u2" => (ushort)c, "i4" => (int)c, "u4" => (int)c, "i8" or "i" => c, "u8" or "u" => v.Kd == K.I4 ? (uint)c : c, _ => long.MinValue + 1 }; if (q != long.MinValue + 1) { PushC(q, k); return; } } if (s.Length > 110) nv = Mat(nv); st.Add(nv); }
  void ConvOvf(string dty, K k, bool un) { var v = Pop(); var src = v.Kd == K.O ? $"(intptr_t)({v.E})" : v.E; if (un) src = U(v.Kd) + $"({src})"; PushTmp($"({CTy(k, null)})ovf<{dty}>({src})", k); }
  void PushC(long c, K k) => st.Add(new SV { E = k == K.I8 ? (c == long.MinValue ? "INT64_MIN" : c + "LL") : k == K.N ? $"(intptr_t){c}" : c == int.MinValue ? "INT32_MIN" : c < 0 ? $"({c})" : c.ToString(), Kd = k, Const = c });
  static string Flt(double d, bool f) { if (double.IsNaN(d)) return f ? "NANF" : "NAND"; if (double.IsInfinity(d)) return (d < 0 ? "-" : "") + (f ? "INFF" : "INFD"); var s = f ? ((float)d).ToString("R", CultureInfo.InvariantCulture) : d.ToString("R", CultureInfo.InvariantCulture); if (!s.Contains('.') && !s.Contains('E')) s += ".0"; s = f ? s + "f" : s; if (d == 0 && double.IsNegative(d)) s = f ? "-0.0f" : "-0.0"; return d < 0 || double.IsNegative(d) ? $"({s})" : s; }
  void DivRem(bool div, bool un) { var y = Pop(); var x = Pop(); var k = Bin(x, y); if (k is K.R4 or K.R8) { if (div) PushE($"({x.E} / {y.E})", k, x, y); else PushTmp($"{(k == K.R4 ? "fmodf" : "fmod")}({x.E}, {y.E})", k); return; } var ct = CTy(k, null); if (y.Const is long c && c != 0 && c != -1) { PushE(un ? $"({ct})({U(k)}({Num(x)}) {(div ? "/" : "%")} {U(k)}({Num(y)}))" : $"({Num(x)} {(div ? "/" : "%")} {Num(y)})", k, x, y); return; } PushTmp($"({ct}){(un ? "u" : "i")}{(div ? "div" : "rem")}<{ct}>({Num(x)}, {Num(y)})", k); }
  void Shift(string op, bool un) { var y = Pop(); var x = Pop(); var k = x.Kd == K.O ? K.N : x.Kd; var mask = k == K.I4 ? "31" : k == K.I8 ? "63" : "(sizeof(intptr_t)*8-1)"; var ct = CTy(k, null); var cnt = y.Const is long c ? (c & (k == K.I4 ? 31 : 63)).ToString() : $"(({Num(y)}) & {mask})"; PushE(op == "<<" ? $"({ct})({U(k)}({Num(x)}) << {cnt})" : un ? $"({ct})({U(k)}({Num(x)}) >> {cnt})" : $"({Num(x)} >> {cnt})", k, x, y); }
  void OvfOp(string op, bool un) { var y = Pop(); var x = Pop(); var k = Bin(x, y); var ct = CTy(k, null); PushTmp($"({ct}){op}_ovf<{(un ? "u" : "") + (k == K.I4 ? "int32_t" : k == K.I8 ? "int64_t" : "intptr_t")}>({Num(x)}, {Num(y)})", k); }

  // ---- memory
  void Ldind(string ct, K k, TI t = null) { var a = Pop(); PushTmp($"*({ct}*)({Num(a)})", k, t); }
  void Stind(TI t, string ct = null) { var v = Pop(); var a = Pop(); if (t != null) S($"*({C(t)}*)({Num(a)}) = {Co(v, t)};"); else S($"*({ct}*)({Num(a)}) = {(ct == "Obj*" ? Kc(v, K.O, null) : ct == "intptr_t" ? Kc(v, K.N, null) : v.Kd is K.R4 or K.R8 && ct.EndsWith("_t") ? $"({ct})({v.E})" : Num(v))};"); }
  string El(SV a, SV i, string ct) => $"*EL<{ct}>({Kc(a, K.O, null)}, {Num(i)})";
  void Ldelem(string ct, K k, TI t = null) { var i = Pop(); var a = Pop(); PushTmp(El(a, i, ct), k, t); }
  void Stelem(TI t, string ct) { var v = Pop(); var i = Pop(); var a = Pop(); S($"{El(a, i, t != null ? C(t) : ct)} = {(t != null ? Co(v, t) : ct == "Obj*" ? Kc(v, K.O, null) : ct == "intptr_t" ? Kc(v, K.N, null) : v.Kd is K.R4 or K.R8 && ct.EndsWith("_t") ? $"({ct})({v.E})" : Num(v))};"); }
  string FAdr(SV v, FI f) { if (v.Kd == K.O) return $"{Obj(f.Decl, NN(v))}->{f.C}"; D.Layout.Add(f.Decl); if (f.Decl.Prim) return $"*({f.Decl.C}*)({v.E})"; if (!f.Decl.IsVT) return $"((O_{f.Decl.Name}*)NN((Obj*)({v.E})))->{f.C}"; return $"((V_{f.Decl.Name}*)({v.E}))->{f.C}"; }
  FI Fld(Instruction i) { var f = W.F((FieldReference)i.Operand, ta, ma); if (f == null) throw new Exception("field"); C(f.Type); return f; }
  bool Rva(FI f, out string n) { n = null; if (f.Def.RVA == 0 || f.Def.InitialValue == null || f.Def.InitialValue.Length == 0) return false; n = "RVA_" + W.Hash(W.AsmOf(f.Def.DeclaringType) + f.Def.FullName, 10); D.Rva[n] = f.Def.InitialValue; return true; }

  // ---- calls
  void Result(string e, TI ret) { if (ret.Kind == K.Void) S(e + ";"); else { C(ret); PushTmp(e, SK(ret), ret); } }
  void DoCall(Instruction i, bool virt, TI con) {
    var r = (MethodReference)i.Operand;
    if (r.DeclaringType is ArrayType at) { ArrCall(r, W.T(at, ta, ma)); return; }
    var c = R.Resolve(r, virt, con, ta, ma); var raw = W.M(r, ta, ma);
    if (raw == null) { for (int k = 0; k < r.Parameters.Count + (r.HasThis ? 1 : 0); k++) Pop(); S("not_supported(\"missing method\");"); var rt = W.T(r.ReturnType, ta, ma); if (rt.Kind != K.Void) PushTmp($"ZV<{C(rt)}>()", SK(rt), rt); return; }
    int np = raw.P.Length; var a = new SV[np]; for (int k = np - 1; k >= 0; k--) a[k] = Pop(); SV th = raw.Static ? null : Pop();
    if (Intrinsic(raw, th, a)) return;
    if (c.Kind == CT.Missing) { S("not_supported(\"missing target\");"); if (raw.Ret.Kind != K.Void) PushTmp($"ZV<{C(raw.Ret)}>()", SK(raw.Ret), raw.Ret); return; }
    var x = c.M; var args = new List<string>(); for (int k = 0; k < np; k++) args.Add(Co(a[k], x.P[k])); string Join(string first) => string.Join(", ", first == null ? args : args.Prepend(first));
    if (c.Deref) th = new SV { E = Tmp1("Obj*", $"*(Obj**)({Num(th)})"), Kd = K.O, Tmp = true };
    if (x.Static) { Cc(x.Decl); Result($"{Fn(x)}({Join(null)})", x.Ret); return; }
    if (c.Kind == CT.Direct) { string t; if (c.Box) t = Boxed(c.Con, $"*({C(c.Con)}*)({Num(th)})"); else if (x.Decl.IsVT) t = th.Kd == K.V ? $"(intptr_t)&{Addressable(th)}" : th.Kd == K.O ? $"UNBOX_ADR({th.E}, {Ti(x.Decl)})" : Num(th); else t = virt ? NN(th) : Kc(th, K.O, null); if (x.Def.IsConstructor && !x.Decl.IsVT && x.Decl == W.TObject) { return; } Result($"{Fn(x)}({Join(t)})", x.Ret); return; }
    if (!th.Tmp) th = Mat(th); var ob = NN(th);
    if (c.Kind == CT.Deleg) { D.Inv.Add(x.Decl); foreach (var p in x.P) C(p); Result($"{x.Decl.Name}__Invoke({Join(th.E)})", x.Ret); return; }
    if (c.Kind == CT.Gvm) { D.Gvm.Add(x); foreach (var p in x.P) C(p); Result($"gvm_{x.C}({Join(ob)})", x.Ret); return; }
    if (R.Single(c) is (MI one, TI rt1)) { Result($"{(one.Decl.IsVT ? UbName(one) : Fn(one))}({Join(ob)})", x.Ret); return; }
    if (c.Kind == CT.Class) Result($"({FnPtr(x)}{ob}->klass->vt[{c.Slot}])({Join(th.E)})", x.Ret);
    else Result($"({FnPtr(x)}itf_({ob}, {Ti(x.Decl)})[{c.Slot}])({Join(th.E)})", x.Ret); }
  public string UbName(MI x) { x = R.Real(x); Fn(x); D.Ub.Add(x); return x.C + "__ub"; }
  string Tmp1(string ct, string e) { var n = "t" + tn++; S($"{ct} {n} = {e};"); return n; }
  string Addressable(SV v) { if (v.Tmp) return v.E; var n = "t" + tn++; C(v.T); S($"{v.T.C} {n} = {v.E};"); return n; }
  // Generic code asks "is it null?" for numbers too. The answer is no, and no object has to be made to find that out: the lists of the game do it for each comparison
  static bool OnlyNull(Instruction n) => n != null && (n.OpCode.Code is Code.Brtrue or Code.Brfalse || n.OpCode.Code == Code.Ldnull && n.Next?.OpCode.Code is Code.Ceq or Code.Cgt_Un);
  string Boxed(TI t, string val) { if (t.IsO) return val; if (t.Def?.FullName == "System.Nullable`1") { C(t); var u = t.Args[0]; var n = Tmp1(t.C, val); var hv = t.Fields.First(f => f.Type.Kind == K.U1 && f.Def.Name.ToLower().Contains("has")).C; var vf = t.Fields.First(f => f.C != hv).C; return $"({n}.{hv} ? BOX<{C(u)}>({Ti(u)}, {n}.{vf}) : nullptr)"; } return $"BOX<{C(t)}>({Ti(t)}, {val})"; }
  void ArrCall(MethodReference r, TI at) { int nd = at.Rank; var et = at.Elem; switch (r.Name) {
      case "Get": { var ix = PopN(nd); var a = Pop(); PushLoad($"*({C(et)}*)MD({a.E}, sizeof({C(et)}), {string.Join(", ", ix.Select(Num))})", et); break; }
      case "Set": { var v = Pop(); var ix = PopN(nd); var a = Pop(); S($"*({C(et)}*)MD({a.E}, sizeof({C(et)}), {string.Join(", ", ix.Select(Num))}) = {Co(v, et)};"); break; }
      case "Address": { var ix = PopN(nd); var a = Pop(); PushTmp($"(intptr_t)MD({a.E}, sizeof({C(et)}), {string.Join(", ", ix.Select(Num))})", K.N); break; }
      default: throw new Exception("array method " + r.Name); } }
  SV[] PopN(int n) { var a = new SV[n]; for (int k = n - 1; k >= 0; k--) a[k] = Pop(); return a; }

  bool Intrinsic(MI x, SV th, SV[] a) {
    var tn = x.Decl.Def.FullName; var n = x.Def.Name; if (tn[0] != 'S' && !tn.StartsWith("Internal.") && !tn.StartsWith("UnityEngine.Mathf") ) return false;
    switch (tn) {
      case "System.Type": if (n == "GetTypeFromHandle") { if (a[0].Tok != null) PushTmp($"type_of({Ti(a[0].Tok)})", K.O, null, true); else PushTmp($"type_of((TypeInfo*)({a[0].E}).{W.Inst(W.Corlib.MainModule.GetType("System.RuntimeTypeHandle"), TI.None).Fields[0].C})", K.O); return true; } return false;
      case "System.Object": if (n == ".ctor") return true; if (n == "ReferenceEquals") { PushCond($"({Kc(a[0], K.O, null)} == {Kc(a[1], K.O, null)})", a[0], a[1]); return true; } return false;
      case "System.Runtime.CompilerServices.RuntimeHelpers":
        if (n == "InitializeArray" && a[1].TokF != null) { var f = a[1].TokF; var nm = "RVA_" + W.Hash(W.AsmOf(f.DeclaringType) + f.FullName, 10); D.Rva[nm] = f.InitialValue; S($"init_array({a[0].E}, {nm}, {f.InitialValue.Length});"); return true; }
        if (n == "get_OffsetToStringData") { Push("(int32_t)STR_OFF", K.I4); return true; } if (n == "IsReferenceOrContainsReferences") { PushC(x.MA[0].HasRef ? 1 : 0, K.I4); return true; } if (n is "PrepareConstrainedRegions" or "EnsureSufficientExecutionStack") return true; return false;
      case "System.Activator": if (n == "CreateInstance" && x.MA.Length == 1 && x.P.Length == 0) { var t = x.MA[0]; if (!t.IsO) { PushTmp($"ZV<{C(t)}>()", SK(t), t); return true; } if (R.DefCtor(t) is MethodDefinition dc) { Cc(t); var v = Tmp1("Obj*", $"NEW({Ti(t)})"); S($"{Fn(W.MInst(dc, t, null))}({v});"); Push(v, K.O, null, null, true, true); return true; } S("not_supported(\"CreateInstance\");"); Push("nullptr", K.O); return true; } return false;
      case "System.Array": if (n == "GetGenericValueImpl") { var t = x.MA[0]; S($"*({C(t)}*)({Num(a[1])}) = *EL<{t.C}>({th.E}, {a[0].E});"); return true; } if (n == "SetGenericValueImpl") { var t = x.MA[0]; S($"*EL<{C(t)}>({th.E}, {a[0].E}) = *({t.C}*)({Num(a[1])});"); return true; } if (n is "UnsafeMov") { st.Add(a[0]); return true; } if (n is "get_Length") { PushTmp($"LEN({NN(th)})", K.I4); return true; } return false;
      case "System.Runtime.CompilerServices.JitHelpers": if (n == "UnsafeCast") { Push(a[0].E, K.O, null, a[0].L, a[0].Tmp); return true; } if (n is "UnsafeEnumCast" or "UnsafeEnumCastLong") { if (n == "UnsafeEnumCastLong") Push($"(int64_t)({a[0].E})", K.I8, null, a[0].L); else st.Add(a[0]); return true; } return false;
      case "System.Threading.Interlocked": if (x.MA.Length == 1 || true) { var t = x.Ret; var pt = x.P[0].Elem; if (n == "CompareExchange") { C(pt); var p = Tmp1("intptr_t", Num(a[0])); var old = PushOld(p, pt); S($"if ({old} == {Co(a[2], pt)}) *({pt.C}*){p} = {Co(a[1], pt)};"); return true; } if (n == "Exchange") { C(pt); var p = Tmp1("intptr_t", Num(a[0])); PushOld(p, pt); S($"*({pt.C}*){p} = {Co(a[1], pt)};"); return true; } if (n is "Increment" or "Decrement") { PushTmp($"{(n[0] == 'I' ? "++" : "--")}*({C(pt)}*)({Num(a[0])})", SK(pt), pt); return true; } if (n == "Add") { PushTmp($"*({C(pt)}*)({Num(a[0])}) += {a[1].E}", SK(pt), pt); return true; } if (n == "MemoryBarrier") return true; if (n == "Read") { PushTmp($"*(int64_t*)({Num(a[0])})", K.I8); return true; } } return false;
      case "System.Threading.Volatile": if (n == "Read") { var t = x.P[0].Elem; PushLoad($"*({C(t)}*)({Num(a[0])})", t); return true; } if (n == "Write") { var t = x.P[0].Elem; S($"*({C(t)}*)({Num(a[0])}) = {Co(a[1], t)};"); return true; } return false;
      case "System.Threading.Monitor": if (n is "Enter" or "Exit" or "TryEnter" or "ReliableEnter") { foreach (var q in a) if (q.Kd == K.N) S($"*(uint8_t*)({q.E}) = 1;"); if (x.Ret.Kind != K.Void) PushC(1, K.I4); return true; } return false;
      case "System.ByReference`1": { var f = x.Decl.Fields[0]; D.Layout.Add(x.Decl); if (n == ".ctor") { S($"((V_{x.Decl.Name}*)({Num(th)}))->{f.C} = {(f.Type.IsO ? "(Obj*)" : "")}{Num(a[0])};"); return true; } if (n == "get_Value") { PushTmp($"(intptr_t)((V_{x.Decl.Name}*)({Num(th)}))->{f.C}", K.N); return true; } return false; }
      case "System.Runtime.CompilerServices.Unsafe": case "Internal.Runtime.CompilerServices.Unsafe": return UnsafeOp(x, n, a);
      case "System.Math": { var f = n switch { "Sqrt" => "sqrt", "Sin" => "sin", "Cos" => "cos", "Tan" => "tan", "Asin" => "asin", "Acos" => "acos", "Atan" => "atan", "Atan2" => "atan2", "Pow" => "pow", "Exp" => "exp", "Log10" => "log10", "Floor" => "floor", "Ceiling" => "ceil", "Sinh" => "sinh", "Cosh" => "cosh", "Tanh" => "tanh", _ => null }; if (n == "Log" && a.Length == 1) f = "log"; if (n == "Abs" && x.P[0].Kind is K.R4 or K.R8 && n == "Abs") f = x.P[0].Kind == K.R4 ? "fabsf" : "fabs"; if (f == null || x.P.Any(p => p.Kind is not (K.R8 or K.R4))) return false; PushTmp($"{f}({string.Join(", ", a.Select(q => q.E))})", x.Ret.Kind); return true; }
    }
    return false; }
  string PushOld(string p, TI t) { PushLoad($"*({C(t)}*){p}", t); return st[^1].E; }
  bool UnsafeOp(MI x, string n, SV[] a) { TI t = x.MA.Length > 0 ? x.MA[0] : null; string Sz() => $"(intptr_t)sizeof({C(t)})"; switch (n) {
      case "As": if (x.MA.Length == 1) Push(a[0].E, K.O, null, a[0].L, a[0].Tmp); else Push(a[0].E, K.N, null, a[0].L, a[0].Tmp); return true;
      case "AsPointer": case "AsRef": Push(Num(a[0]), K.N, null, a[0].L, a[0].Tmp); return true;
      case "SizeOf": Push($"(int32_t)sizeof({C(t)})", K.I4); return true;
      case "Add": if (x.P[1].Kind == K.N || x.P[1].Kind == K.I4) { PushE($"({Num(a[0])} + (intptr_t)({Num(a[1])}) * {Sz()})", K.N, a[0], a[1]); return true; } return false;
      case "Subtract": PushE($"({Num(a[0])} - (intptr_t)({Num(a[1])}) * {Sz()})", K.N, a[0], a[1]); return true;
      case "AddByteOffset": PushE($"({Num(a[0])} + (intptr_t)({Num(a[1])}))", K.N, a[0], a[1]); return true;
      case "SubtractByteOffset": PushE($"({Num(a[0])} - (intptr_t)({Num(a[1])}))", K.N, a[0], a[1]); return true;
      case "ByteOffset": PushE($"({Num(a[1])} - {Num(a[0])})", K.N, a[0], a[1]); return true;
      case "AreSame": PushCond($"({Num(a[0])} == {Num(a[1])})", a[0], a[1]); return true;
      case "IsAddressLessThan": PushCond($"((uintptr_t)({Num(a[0])}) < (uintptr_t)({Num(a[1])}))", a[0], a[1]); return true; case "IsAddressGreaterThan": PushCond($"((uintptr_t)({Num(a[0])}) > (uintptr_t)({Num(a[1])}))", a[0], a[1]); return true;
      case "ReadUnaligned": case "Read": PushLoad($"RDU<{C(t)}>({Num(a[0])})", t); return true;
      case "WriteUnaligned": case "Write": S($"WRU<{C(t)}>({Num(a[0])}, {Co(a[1], t)});"); return true;
      case "CopyBlock": case "CopyBlockUnaligned": S($"memcpy((void*)({Num(a[0])}), (void*)({Num(a[1])}), (uint32_t)({a[2].E}));"); return true;
      case "InitBlock": case "InitBlockUnaligned": S($"memset((void*)({Num(a[0])}), {a[1].E}, (uint32_t)({a[2].E}));"); return true;
      default: return false; } }

  void NewObj(Instruction i) {
    var r = (MethodReference)i.Operand; if (r.DeclaringType is ArrayType at) { var t = W.T(at, ta, ma); var d = PopN(r.Parameters.Count); PushTmp($"new_md({Ti(t)}, {string.Join(", ", d.Select(Num))})", K.O, null, true); return; }
    var c = W.M(r, ta, ma); if (c == null) { PopN(r.Parameters.Count); S("not_supported(\"missing constructor\");"); Push("nullptr", K.O); return; } var a = PopN(c.P.Length);
    if (W.IsDelegate(c.Decl.Def)) { var f = a[1]; string fp; var tgt = Kc(a[0], K.O, null); if (f.Ftn != null && !f.FtnVirt) { var x = R.Real(f.Ftn); int dp = c.Decl.Def.Methods.First(q => q.Name == "Invoke").Parameters.Count; if (x.Static && x.P.Length == dp) { Fn(x); D.Sd.Add(x); fp = x.C + "__sd"; } else if (!x.Static && x.Decl.IsVT) fp = UbName(x); else fp = Fn(x); fp = "(void*)" + fp; } else fp = $"(void*)({f.E})"; PushTmp($"new_delegate({Ti(c.Decl)}, {tgt}, {fp})", K.O, null, true); return; }
    Cc(c.Decl); var x2 = c.Decl == W.TString ? R.StringCtor(c) : R.Real(c); if (x2 == null) { S("not_supported(\"string constructor\");"); Push("nullptr", K.O); return; } var args = new List<string>(); for (int k = 0; k < a.Length; k++) args.Add(Co(a[k], x2.P[k]));
    if (c.Decl == W.TString) { PushTmp($"{Fn(x2)}({string.Join(", ", args.Prepend("nullptr"))})", K.O, null, true); return; }
    if (c.Decl.IsVT) { var k = SK(c.Decl); var v = "t" + tn++; S($"{C(c.Decl)} {v}{{}}; {Fn(x2)}({string.Join(", ", args.Prepend($"(intptr_t)&{v}"))});"); st.Add(new SV { E = v, Kd = k, T = c.Decl, Tmp = true }); return; }
    var ob = Tmp1("Obj*", $"NEW({Ti(c.Decl)})"); if (c.Decl != W.TObject) S($"{Fn(x2)}({string.Join(", ", args.Prepend(ob))});"); st.Add(new SV { E = ob, Kd = K.O, Tmp = true, NN = true }); }

  TI prefix;
  void Ins(Instruction i) {
    var con = prefix; prefix = null; TI TOp() => W.T((TypeReference)i.Operand, ta, ma);
    switch (i.OpCode.Code) {
      case Code.Nop: case Code.Break: case Code.Volatile: case Code.Unaligned: case Code.Tail: case Code.Readonly: case Code.No: prefix = con; break;
      case Code.Constrained: prefix = TOp(); break;
      case Code.Ldarg: { int a = Arg(i); var t = ArgT(a); var k = SK(t); if (adrA[a]) PushTmp("a" + a, k, t); else Push("a" + a, k, t, starg[a] ? new[] { -1 - a } : null, !starg[a], a == 0 && !m.Static && !m.Decl.IsVT && !starg[0]); break; }
      case Code.Starg: { int a = Arg(i); var v = Pop(); Spill(-1 - a); S($"a{a} = {Co(v, ArgT(a))};"); break; }
      case Code.Ldarga: Push("(intptr_t)&a" + Arg(i), K.N, null, null, true); break;
      case Code.Ldloc: { int n = ((VariableReference)i.Operand).Index; usedL.Add(n); var t = W.T(b.Variables[n].VariableType, ta, ma); var k = SK(t); if (adrL[n]) PushTmp("l" + n, k, t); else Push("l" + n, k, t, new[] { n }); break; }
      case Code.Stloc: { int n = ((VariableReference)i.Operand).Index; usedL.Add(n); var t = W.T(b.Variables[n].VariableType, ta, ma); var v = Pop(); Spill(n); S($"l{n} = {Co(v, t)};"); break; }
      case Code.Ldloca: { int n = ((VariableReference)i.Operand).Index; usedL.Add(n); Push("(intptr_t)&l" + n, K.N, null, null, true); break; }
      case Code.Ldnull: st.Add(new SV { E = "nullptr", Kd = K.O, Tmp = true, Const = 0 }); break;
      case Code.Ldc_I4: PushC((int)i.Operand, K.I4); break; case Code.Ldc_I8: PushC((long)i.Operand, K.I8); break;
      case Code.Ldc_R4: Push(Flt((float)i.Operand, true), K.R4, null, null, true); break; case Code.Ldc_R8: Push(Flt((double)i.Operand, false), K.R8, null, null, true); break;
      case Code.Ldstr: Push(LStr((string)i.Operand), K.O, null, null, true, true); break;
      case Code.Dup: { var v = Mat(Pop()); st.Add(v); st.Add(v); break; }
      case Code.Pop: { Pop(); break; }
      case Code.Call: DoCall(i, false, null); break; case Code.Callvirt: DoCall(i, true, con); break; case Code.Newobj: NewObj(i); break;
      case Code.Calli: { S("not_supported(\"calli\");"); var cs = (CallSite)i.Operand; Pop(); PopN(cs.Parameters.Count + (cs.HasThis ? 1 : 0)); var rt = W.T(cs.ReturnType, ta, ma); if (rt.Kind != K.Void) PushTmp($"ZV<{C(rt)}>()", SK(rt), rt); break; }
      case Code.Ret: if (m.Ret.Kind == K.Void) S("return;"); else S($"return {Co(Pop(), m.Ret)};"); break;
      case Code.Br: Save(ix[(Instruction)i.Operand]); S($"goto {Lab(ix[(Instruction)i.Operand])};"); break;
      case Code.Leave: st.Clear(); Leave(cur, ix[(Instruction)i.Operand]); break;
      case Code.Brtrue: { var v = Pop(); if (st.Count > 0) v = Mat(v); Br(v.E, (Instruction)i.Operand); break; } case Code.Brfalse: { var v = Pop(); if (st.Count > 0) v = Mat(v); Br("!(" + v.E + ")", (Instruction)i.Operand); break; }
      case Code.Beq: BrC("==", false, (Instruction)i.Operand); break; case Code.Bne_Un: BrC("!=", true, (Instruction)i.Operand); break; case Code.Bge: BrC(">=", false, (Instruction)i.Operand); break; case Code.Bge_Un: BrC(">=", true, (Instruction)i.Operand); break; case Code.Bgt: BrC(">", false, (Instruction)i.Operand); break; case Code.Bgt_Un: BrC(">", true, (Instruction)i.Operand); break; case Code.Ble: BrC("<=", false, (Instruction)i.Operand); break; case Code.Ble_Un: BrC("<=", true, (Instruction)i.Operand); break; case Code.Blt: BrC("<", false, (Instruction)i.Operand); break; case Code.Blt_Un: BrC("<", true, (Instruction)i.Operand); break;
      case Code.Switch: { var v = Pop(); if (st.Count > 0) v = Mat(v); var ts = (Instruction[])i.Operand; foreach (var t in ts.Distinct()) Save(ix[t]); var sb = new StringBuilder($"switch ((uint32_t)({v.E})) {{ "); for (int k = 0; k < ts.Length; k++) sb.Append($"case {k}: goto {Lab(ix[ts[k]])}; "); S(sb.Append("default: break; }").ToString()); break; }
      case Code.Add: Arith("+"); break; case Code.Sub: Arith("-"); break; case Code.Mul: Arith("*"); break; case Code.And: Arith("&"); break; case Code.Or: Arith("|"); break; case Code.Xor: Arith("^"); break;
      case Code.Div: DivRem(true, false); break; case Code.Div_Un: DivRem(true, true); break; case Code.Rem: DivRem(false, false); break; case Code.Rem_Un: DivRem(false, true); break;
      case Code.Shl: Shift("<<", false); break; case Code.Shr: Shift(">>", false); break; case Code.Shr_Un: Shift(">>", true); break;
      case Code.Add_Ovf: OvfOp("add", false); break; case Code.Add_Ovf_Un: OvfOp("add", true); break; case Code.Sub_Ovf: OvfOp("sub", false); break; case Code.Sub_Ovf_Un: OvfOp("sub", true); break; case Code.Mul_Ovf: OvfOp("mul", false); break; case Code.Mul_Ovf_Un: OvfOp("mul", true); break;
      case Code.Neg: { var v = Pop(); PushE($"(-{Num(v)})", v.Kd, v); break; } case Code.Not: { var v = Pop(); PushE($"(~{Num(v)})", v.Kd, v); break; }
      case Code.Ceq: { var y = Pop(); var x = Pop(); if (x.Cond && y.Const == 0) PushCond($"!{x.E}", x, y); else PushCond(Cmp("==", x, y, false), x, y); break; }
      case Code.Cgt: { var y = Pop(); var x = Pop(); PushCond(Cmp(">", x, y, false), x, y); break; } case Code.Cgt_Un: { var y = Pop(); var x = Pop(); PushCond(y.Const == 0 && y.Kd == K.O ? $"({x.E} != nullptr)" : Cmp(">", x, y, true), x, y); break; }
      case Code.Clt: { var y = Pop(); var x = Pop(); PushCond(Cmp("<", x, y, false), x, y); break; } case Code.Clt_Un: { var y = Pop(); var x = Pop(); PushCond(Cmp("<", x, y, true), x, y); break; }
      case Code.Conv_I1: Conv("i1"); break; case Code.Conv_U1: Conv("u1"); break; case Code.Conv_I2: Conv("i2"); break; case Code.Conv_U2: Conv("u2"); break; case Code.Conv_I4: Conv("i4"); break; case Code.Conv_U4: Conv("u4"); break; case Code.Conv_I8: Conv("i8"); break; case Code.Conv_U8: Conv("u8"); break; case Code.Conv_I: Conv("i"); break; case Code.Conv_U: Conv("u"); break; case Code.Conv_R4: Conv("r4"); break; case Code.Conv_R8: Conv("r8"); break; case Code.Conv_R_Un: Conv("r.un"); break;
      case Code.Conv_Ovf_I1: ConvOvf("int8_t", K.I4, false); break; case Code.Conv_Ovf_U1: ConvOvf("uint8_t", K.I4, false); break; case Code.Conv_Ovf_I2: ConvOvf("int16_t", K.I4, false); break; case Code.Conv_Ovf_U2: ConvOvf("uint16_t", K.I4, false); break; case Code.Conv_Ovf_I4: ConvOvf("int32_t", K.I4, false); break; case Code.Conv_Ovf_U4: ConvOvf("uint32_t", K.I4, false); break; case Code.Conv_Ovf_I8: ConvOvf("int64_t", K.I8, false); break; case Code.Conv_Ovf_U8: ConvOvf("uint64_t", K.I8, false); break; case Code.Conv_Ovf_I: ConvOvf("intptr_t", K.N, false); break; case Code.Conv_Ovf_U: ConvOvf("uintptr_t", K.N, false); break;
      case Code.Conv_Ovf_I1_Un: ConvOvf("int8_t", K.I4, true); break; case Code.Conv_Ovf_U1_Un: ConvOvf("uint8_t", K.I4, true); break; case Code.Conv_Ovf_I2_Un: ConvOvf("int16_t", K.I4, true); break; case Code.Conv_Ovf_U2_Un: ConvOvf("uint16_t", K.I4, true); break; case Code.Conv_Ovf_I4_Un: ConvOvf("int32_t", K.I4, true); break; case Code.Conv_Ovf_U4_Un: ConvOvf("uint32_t", K.I4, true); break; case Code.Conv_Ovf_I8_Un: ConvOvf("int64_t", K.I8, true); break; case Code.Conv_Ovf_U8_Un: ConvOvf("uint64_t", K.I8, true); break; case Code.Conv_Ovf_I_Un: ConvOvf("intptr_t", K.N, true); break; case Code.Conv_Ovf_U_Un: ConvOvf("uintptr_t", K.N, true); break;
      case Code.Ckfinite: break;
      case Code.Ldind_I1: Ldind("int8_t", K.I4); break; case Code.Ldind_U1: Ldind("uint8_t", K.I4); break; case Code.Ldind_I2: Ldind("int16_t", K.I4); break; case Code.Ldind_U2: Ldind("uint16_t", K.I4); break; case Code.Ldind_I4: case Code.Ldind_U4: Ldind("int32_t", K.I4); break; case Code.Ldind_I8: Ldind("int64_t", K.I8); break; case Code.Ldind_I: Ldind("intptr_t", K.N); break; case Code.Ldind_R4: Ldind("float", K.R4); break; case Code.Ldind_R8: Ldind("double", K.R8); break; case Code.Ldind_Ref: Ldind("Obj*", K.O); break;
      case Code.Stind_I1: Stind(null, "int8_t"); break; case Code.Stind_I2: Stind(null, "int16_t"); break; case Code.Stind_I4: Stind(null, "int32_t"); break; case Code.Stind_I8: Stind(null, "int64_t"); break; case Code.Stind_I: Stind(null, "intptr_t"); break; case Code.Stind_R4: Stind(null, "float"); break; case Code.Stind_R8: Stind(null, "double"); break; case Code.Stind_Ref: Stind(null, "Obj*"); break;
      case Code.Ldobj: { var t = TOp(); Ldind(C(t), SK(t), t); break; } case Code.Stobj: Stind(TOp()); break; case Code.Cpobj: { var t = TOp(); var s = Pop(); var d = Pop(); S($"*({C(t)}*)({Num(d)}) = *({t.C}*)({Num(s)});"); break; }
      case Code.Initobj: { var t = TOp(); var a = Pop(); S($"*({C(t)}*)({Num(a)}) = {(t.IsO ? "nullptr" : t.C + "{}")};"); break; }
      case Code.Ldfld: { var f = Fld(i); var v = Pop(); if (f.Def.IsStatic) { Cc(f.Decl); D.Stat.Add(f.Decl); PushLoad($"SF_{f.Decl.Name}.{f.C}", f.Type); break; } if (v.Kd == K.V) { D.Layout.Add(f.Decl); Push($"{(v.Tmp || v.L.Length > 0 ? v.E : "(" + v.E + ")")}.{f.C}", SK(f.Type), f.Type, v.L, v.Tmp); } else if (f.Decl.Prim && v.Kd != K.N) st.Add(v); else PushLoad(FAdr(v, f), f.Type); break; }
      case Code.Ldflda: { var f = Fld(i); var v = Pop(); if (v.Kd == K.V) { var e = Addressable(v); D.Layout.Add(f.Decl); Push($"(intptr_t)&{e}.{f.C}", K.N, null, null, true); } else PushTmp($"(intptr_t)&{FAdr(v, f)}", K.N); break; }
      case Code.Stfld: { var f = Fld(i); var v = Pop(); var a = Pop(); S($"{FAdr(a, f)} = {Co(v, f.Type)};"); break; }
      case Code.Ldsfld: { var f = Fld(i); if (Rva(f, out var rn)) { PushLoad($"*({C(f.Type)}*){rn}", f.Type); break; } Cc(f.Decl); D.Stat.Add(f.Decl); PushLoad($"SF_{f.Decl.Name}.{f.C}", f.Type); break; }
      case Code.Ldsflda: { var f = Fld(i); if (Rva(f, out var rn)) { Push($"(intptr_t){rn}", K.N, null, null, true); break; } Cc(f.Decl); D.Stat.Add(f.Decl); Push($"(intptr_t)&SF_{f.Decl.Name}.{f.C}", K.N, null, null, true); break; }
      case Code.Stsfld: { var f = Fld(i); var v = Pop(); Cc(f.Decl); D.Stat.Add(f.Decl); S($"SF_{f.Decl.Name}.{f.C} = {Co(v, f.Type)};"); break; }
      case Code.Ldlen: { var a = Pop(); PushTmp($"LEN({NN(a)})", K.I4); break; }
      case Code.Newarr: { var t = TOp(); var n = Pop(); PushTmp($"new_arr({Ti(W.Arr(t))}, {Num(n)})", K.O, null, true); break; }
      case Code.Ldelema: { var t = TOp(); var x = Pop(); var a = Pop(); PushTmp($"(intptr_t)EL<{C(t)}>({Kc(a, K.O, null)}, {Num(x)})", K.N); break; }
      case Code.Ldelem_I1: Ldelem("int8_t", K.I4); break; case Code.Ldelem_U1: Ldelem("uint8_t", K.I4); break; case Code.Ldelem_I2: Ldelem("int16_t", K.I4); break; case Code.Ldelem_U2: Ldelem("uint16_t", K.I4); break; case Code.Ldelem_I4: case Code.Ldelem_U4: Ldelem("int32_t", K.I4); break; case Code.Ldelem_I8: Ldelem("int64_t", K.I8); break; case Code.Ldelem_I: Ldelem("intptr_t", K.N); break; case Code.Ldelem_R4: Ldelem("float", K.R4); break; case Code.Ldelem_R8: Ldelem("double", K.R8); break; case Code.Ldelem_Ref: Ldelem("Obj*", K.O); break; case Code.Ldelem_Any: { var t = TOp(); Ldelem(C(t), SK(t), t); break; }
      case Code.Stelem_I1: Stelem(null, "int8_t"); break; case Code.Stelem_I2: Stelem(null, "int16_t"); break; case Code.Stelem_I4: Stelem(null, "int32_t"); break; case Code.Stelem_I8: Stelem(null, "int64_t"); break; case Code.Stelem_I: Stelem(null, "intptr_t"); break; case Code.Stelem_R4: Stelem(null, "float"); break; case Code.Stelem_R8: Stelem(null, "double"); break; case Code.Stelem_Ref: Stelem(null, "Obj*"); break; case Code.Stelem_Any: Stelem(TOp(), null); break;
      case Code.Box: { var t = TOp(); if (t.IsO) break; var v = Pop(); if (t.Def?.FullName != "System.Nullable`1" && OnlyNull(i.Next)) { Push("((Obj*)1)", K.O, null, null, true); break; } PushTmp(Boxed(t, Co(v, t)), K.O, null, t.Def?.FullName != "System.Nullable`1"); break; }
      case Code.Unbox: { var t = TOp(); var v = Pop(); PushTmp($"UNBOX_ADR({v.E}, {Ti(t)})", K.N); break; }
      case Code.Unbox_Any: { var t = TOp(); var v = Pop(); if (t.IsO) { Cast(t, v); break; } if (t.Def?.FullName == "System.Nullable`1") { var u = t.Args[0]; var n = "t" + tn++; var hv = t.Fields.First(f => f.Type.Kind == K.U1 && f.Def.Name.ToLower().Contains("has")).C; var vf = t.Fields.First(f => f.C != hv).C; S($"{C(t)} {n}{{}}; if ({v.E}) {{ {n}.{hv} = 1; {n}.{vf} = *({C(u)}*)UNBOX_ADR({v.E}, {Ti(u)}); }}"); st.Add(new SV { E = n, Kd = K.V, T = t, Tmp = true }); break; } PushLoad($"*({C(t)}*)UNBOX_ADR({v.E}, {Ti(t)})", t); break; }
      case Code.Castclass: Cast(TOp(), Pop()); break;
      case Code.Isinst: { var t = TOp(); var v = Pop(); PushTmp($"isinst_({v.E}, {Ti(t.Def?.FullName == "System.Nullable`1" ? t.Args[0] : t)})", K.O); break; }
      case Code.Ldtoken: { if (i.Operand is TypeReference tr) { var t = W.T(tr, ta, ma); var h = W.Inst(W.Corlib.MainModule.GetType("System.RuntimeTypeHandle"), TI.None); st.Add(new SV { E = $"{C(h)}{{(intptr_t){Ti(t)}}}", Kd = K.V, T = h, Tok = t, Tmp = true }); } else if (i.Operand is FieldReference fr) { var f = W.F(fr, ta, ma); var h = W.Inst(W.Corlib.MainModule.GetType("System.RuntimeFieldHandle"), TI.None); st.Add(new SV { E = $"{C(h)}{{}}", Kd = K.V, T = h, TokF = f.Def, Tmp = true }); } else { var h = W.Inst(W.Corlib.MainModule.GetType("System.RuntimeMethodHandle"), TI.None); st.Add(new SV { E = $"{C(h)}{{}}", Kd = K.V, T = h, Tmp = true }); } break; }
      case Code.Ldftn: { var x = R.Real(W.M((MethodReference)i.Operand, ta, ma)); st.Add(new SV { E = $"(intptr_t){Fn(x)}", Kd = K.N, Tmp = true, Ftn = x }); break; }
      case Code.Ldvirtftn: { var v = Pop(); var c = R.Resolve((MethodReference)i.Operand, true, null, ta, ma); string e; if (c.Kind == CT.Direct) { st.Add(new SV { E = $"(intptr_t){Fn(c.M)}", Kd = K.N, Tmp = true, Ftn = c.M }); break; } if (c.Kind == CT.Itf) e = $"(intptr_t)itf_({NN(v)}, {Ti(c.M.Decl)})[{c.Slot}]"; else if (c.Kind == CT.Class) e = $"(intptr_t){NN(v)}->klass->vt[{c.Slot}]"; else throw new Exception("ldvirtftn " + c.Kind); PushTmp(e, K.N); st[^1].FtnVirt = true; st[^1].Ftn = c.M; break; }
      case Code.Throw: S($"throw_({Pop().E});"); break;
      case Code.Rethrow: { Reg f = null; foreach (var r in regs) foreach (var h in r.H) if (cur >= ix[h.HandlerStart] && cur < (h.HandlerEnd == null ? ins.Count : ix[h.HandlerEnd]) && (f == null || ix[h.HandlerStart] > ix[f.H[0].HandlerStart])) f = r; S($"rethrow_({f.Ex});"); break; }
      case Code.Endfinally: { Reg f = null; foreach (var r in regs) if ((r.Fin || r.Fault) && cur >= ix[r.H[0].HandlerStart] && cur < (r.H[0].HandlerEnd == null ? ins.Count : ix[r.H[0].HandlerEnd]) && (f == null || ix[r.H[0].HandlerStart] > ix[f.H[0].HandlerStart])) f = r; S($"if ({f.Fs} == 0) rethrow_({f.Ex});"); for (int k = 0; k < f.Leaves.Count; k++) { S($"if ({f.Fs} == {k + 1}) {{"); Leave(ix[f.H[0].HandlerStart], f.Leaves[k]); S("}"); } S("__builtin_unreachable();"); break; }
      case Code.Endfilter: { var v = Pop(); var r = regs.First(x => x.H.Any(h => h.FilterStart != null && cur >= ix[h.FilterStart] && cur < ix[h.HandlerStart])); int hi = r.H.FindIndex(h => h.FilterStart != null && cur >= ix[h.FilterStart] && cur < ix[h.HandlerStart]); S($"if ({v.E}) goto L{ix[r.H[hi].HandlerStart]}_0;"); for (int k = hi + 1; k < r.H.Count; k++) { var h = r.H[k]; if (h.FilterStart != null) { S($"goto L{ix[h.FilterStart]}_0;"); break; } S($"if (isinst_({r.Ex}, {Ti(W.T(h.CatchType, ta, ma))})) goto L{ix[h.HandlerStart]}_0;"); } S($"rethrow_({r.Ex});"); break; }
      case Code.Sizeof: Push($"(int32_t)sizeof({C(TOp())})", K.I4, null, null, true); break;
      case Code.Localloc: { var n = Pop(); var v = Tmp1("intptr_t", $"(intptr_t)__builtin_alloca_with_align(({Num(n)}) + 1, 64)"); if (b.InitLocals) S($"memset((void*){v}, 0, {Num(n)});"); Push(v, K.N, null, null, true); break; }
      case Code.Cpblk: { var n = Pop(); var s = Pop(); var d = Pop(); S($"memcpy((void*)({Num(d)}), (void*)({Num(s)}), {Num(n)});"); break; } case Code.Initblk: { var n = Pop(); var v = Pop(); var d = Pop(); S($"memset((void*)({Num(d)}), {Num(v)}, {Num(n)});"); break; }
      case Code.Mkrefany: case Code.Refanyval: case Code.Refanytype: case Code.Arglist: S("not_supported(\"typed reference\");"); if (i.OpCode.Code != Code.Arglist) Pop(); PushC(0, K.N); break;
      default: throw new Exception("opcode " + i.OpCode); } }
  void Cast(TI t, SV v) { if (t == W.TObject || v.Kd != K.O) { st.Add(v); return; } PushTmp($"castclass_({v.E}, {Ti(t)})", K.O, null, v.NN); }
}
