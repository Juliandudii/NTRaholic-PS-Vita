// Type and method instances. Generics are fully expanded: every List<int>, List<string>, ... is its own TI.
using Mono.Cecil; using Mono.Cecil.Cil; using System.Text;

enum K { Void, I1, U1, I2, U2, I4, U4, I8, U8, R4, R8, N, O, V }

sealed class FI { public FieldDefinition Def; public TI Decl, Type; public string C; }

sealed class TI {
  public static readonly TI[] None = new TI[0];
  public string Key, Name, C; public TypeDefinition Def; public TI[] Args = None; public TI Elem, Under; public int Rank, Depth; public bool Vec, Ptr, Ref, MVar, IsVT, IsEnum, IsItf, Prim; public K Kind;
  public bool IsArr => Rank > 0; public bool IsO => Kind == K.O;
  public bool Open => Def != null && Def.HasGenericParameters && Args.Length == 0;
  public string FullName => Def?.FullName ?? Key;
  TI _base; bool _bd;
  public TI Base { get { if (!_bd) { _bd = true; if (IsArr) _base = W.TArray; else if (Def?.BaseType != null) _base = W.T(Def.BaseType, Args, null); } return _base; } }
  List<FI> _if, _sf;
  public List<FI> Fields { get { Fill(); return _if; } }
  public List<FI> Statics { get { Fill(); return _sf; } }
  void Fill() { if (_if != null) return; _if = new(); _sf = new(); if (Def == null || IsArr) return; var used = new HashSet<string>();
    foreach (var f in Def.Fields) { if (f.HasConstant || f.IsLiteral) continue; var c = "f_" + W.San(f.Name); while (!used.Add(c)) c += "_"; (f.IsStatic ? _sf : _if).Add(new FI { Def = f, Decl = this, Type = W.T(f.FieldType, Args, null), C = c }); } }
  public FI Field(FieldDefinition d) { foreach (var f in d.IsStatic ? Statics : Fields) if (f.Def == d) return f; return null; }
  bool? _hasRef; public bool HasRef { get { if (_hasRef == null) { _hasRef = false; _hasRef = IsO || (Kind == K.V && Fields.Any(f => f.Type.HasRef)); } return _hasRef.Value; } }
  // all interfaces, inherited ones included
  List<TI> _itfs; public List<TI> Itfs { get { if (_itfs != null) return _itfs; var l = new List<TI>(); var seen = new HashSet<TI>(); void Add(TI i) { if (i != null && seen.Add(i)) l.Add(i); }
      _itfs = l; if (Base != null) foreach (var i in Base.Itfs) Add(i);
      if (IsArr) { if (Vec) foreach (var n in W.ArrItfs) { var i = W.Inst(n, new[] { Elem }); Add(i); foreach (var j in i.Itfs) Add(j); } }
      else if (Def != null) foreach (var x in Def.Interfaces) { var i = W.T(x.InterfaceType, Args, null); Add(i); foreach (var j in i.Itfs) Add(j); }
      return l; } }
  public bool Lists(TI itf) { if (Def == null || IsArr) return false; foreach (var x in Def.Interfaces) { var i = W.T(x.InterfaceType, Args, null); if (i == itf || i.Itfs.Contains(itf)) return true; } return false; }
  public bool SubOf(TI b) { for (var t = this; t != null; t = t.Base) if (t == b) return true; return false; }
  // virtual slots
  public sealed class Slot { public MI Root, Impl; }
  List<Slot> _vt; public List<Slot> VT { get { if (_vt != null) return _vt; var l = new List<Slot>(); if (Base != null) foreach (var s in Base.VT) l.Add(new Slot { Root = s.Root, Impl = s.Impl }); _vt = l; if (Def == null || IsArr || IsItf) return l; int bn = l.Count;
      foreach (var m in Def.Methods) { if (!m.IsVirtual || m.IsStatic) continue; var mi = W.MInst(m, this, null);
        int at = -1; if (!m.IsNewSlot) for (int i = bn - 1; i >= 0; i--) if (l[i].Root.Def.Name == m.Name && W.SameSig(l[i].Root, mi)) { at = i; break; }
        if (at < 0) { mi.SlotNo = l.Count; l.Add(new Slot { Root = mi, Impl = mi }); } else { l[at].Impl = mi; mi.SlotNo = at; }
      }
      foreach (var m in Def.Methods) if (m.HasOverrides) foreach (var o in m.Overrides) { var od = W.T(o.DeclaringType, Args, null); if (od.IsItf) continue; var r = o.Resolve(); if (r == null) continue; for (int i = 0; i < l.Count; i++) if (l[i].Root.Def == r || l[i].Root.Def.Name == r.Name && W.SameSig(l[i].Root, W.MInst(r, od, null))) { l[i].Impl = W.MInst(m, this, null); break; } }
      return l; } }
  Dictionary<TI, MI[]> _im = new();
  public MI[] ItfImpl(TI itf) { if (_im.TryGetValue(itf, out var r)) return r; var ms = W.ItfMethods(itf); r = new MI[ms.Count]; _im[itf] = r;
    if (IsArr && Vec && itf.Args.Length == 1 && W.ArrItfs.Contains(itf.Def)) { for (int k = 0; k < r.Length; k++) r[k] = W.ArrImpl(this, itf, ms[k].Def); return r; }
    bool own = Lists(itf); MI[] bi = Base != null && Base.Itfs.Contains(itf) ? Base.ItfImpl(itf) : null;
    for (int k = 0; k < r.Length; k++) { MI f = null; var want = ms[k];
      if (own || bi == null) {
        if (Def != null && !IsArr) foreach (var m in Def.Methods) { if (!m.HasOverrides) continue; foreach (var o in m.Overrides) { if (o.Name != want.Def.Name) continue; if (W.T(o.DeclaringType, Args, null) != itf) continue; if (o.Resolve() == want.Def) { f = W.MInst(m, this, null); break; } } if (f != null) break; }
        if (f == null) for (var c = this; c != null && f == null; c = c.Base) { if (c.Def == null || c.IsArr) continue; foreach (var m in c.Def.Methods) if (m.IsVirtual && !m.IsStatic && m.Name == want.Def.Name && m.Parameters.Count == want.Def.Parameters.Count) { var mi = W.MInst(m, c, null); if (!W.SameSig(mi, want)) continue; f = mi; break; } if (f == null && c != this && bi != null && c.Lists(itf)) break; }
        if (f != null) f = Over(f);
      }
      if (f == null && bi != null && bi[k] != null) f = Over(bi[k]);
      r[k] = f; }
    return r; }
  MI Over(MI f) { if (f.Def == null || !f.Def.IsVirtual) return f; var d = f.Decl; _ = d.VT; int s = f.SlotNo; if (s < 0 || s >= VT.Count) return f; return d.VT[s].Impl == f ? VT[s].Impl : f; }
  public MethodDefinition Cctor { get { if (Def == null || IsArr || IsEnum) return null; if (!_cd) { _cd = true; foreach (var m in Def.Methods) if (m.IsConstructor && m.IsStatic) _cc = m; if (_cc != null && (W.Cut(Def) || W.EmptyBody(_cc))) _cc = null; } return _cc; } }
  MethodDefinition _cc; bool _cd;
  public bool BFI => Def.IsBeforeFieldInit;
  public override string ToString() => Key;
}

sealed class MI { public MethodDefinition Def; public TI Decl; public TI[] MA = TI.None; public string C, Key; public TI Ret; public TI[] P; public bool Static, Marked, Native; public int SlotNo = -1; public MI AliasOf, From;
  public bool TooDeep => Decl.Depth > 7 || MA.Any(a => a.Depth > 7);
  public override string ToString() => Key; }

// one copy of each assembly, found by its plain name
sealed class ByName : IAssemblyResolver { public string Dir;
  public AssemblyDefinition Get(string n) { if (W.Asm.TryGetValue(n, out var a)) return a; var f = Path.Combine(Dir, n + ".dll"); if (!File.Exists(f)) return null; try { a = AssemblyDefinition.ReadAssembly(f, new ReaderParameters(ReadingMode.Deferred) { AssemblyResolver = this }); } catch (Exception e) { W.Warn("cannot read " + n + ": " + e.Message); } W.Asm[n] = a; return a; }
  public AssemblyDefinition Resolve(AssemblyNameReference n) => Get(n.Name); public AssemblyDefinition Resolve(AssemblyNameReference n, ReaderParameters p) => Get(n.Name); public void Dispose() { } }

static class W {
  public static readonly Dictionary<string, AssemblyDefinition> Asm = new(); public static readonly List<string> Log = new();
  static readonly Dictionary<string, TI> tis = new(); static readonly Dictionary<TypeDefinition, string> tkeys = new(); static readonly HashSet<string> dup = new(); static readonly HashSet<string> warned = new();
  public static TI TObject, TArray, TString, TValueType, TEnum, TVoid, TInt32, TDelegate, TMDelegate, TException, TType; public static HashSet<TypeDefinition> ArrItfs = new();
  public static AssemblyDefinition Corlib => Asm["mscorlib"];
  static readonly Dictionary<string, (K, string)> prims = new() { ["System.Void"] = (K.Void, "void"), ["System.Boolean"] = (K.U1, "uint8_t"), ["System.Char"] = (K.U2, "uint16_t"), ["System.SByte"] = (K.I1, "int8_t"), ["System.Byte"] = (K.U1, "uint8_t"), ["System.Int16"] = (K.I2, "int16_t"), ["System.UInt16"] = (K.U2, "uint16_t"), ["System.Int32"] = (K.I4, "int32_t"), ["System.UInt32"] = (K.U4, "int32_t"), ["System.Int64"] = (K.I8, "int64_t"), ["System.UInt64"] = (K.U8, "int64_t"), ["System.Single"] = (K.R4, "float"), ["System.Double"] = (K.R8, "double"), ["System.IntPtr"] = (K.N, "intptr_t"), ["System.UIntPtr"] = (K.N, "intptr_t") };
  public static void Warn(string s) { if (warned.Add(s)) Log.Add(s); }
  public static string San(string s) { var b = new StringBuilder(s.Length); foreach (var c in s) b.Append(c < 128 && (char.IsLetterOrDigit(c) || c == '_') ? c : c < 128 ? '_' : ((int)c).ToString("x")[0] == 'z' ? '_' : 'u'); return b.ToString(); }
  public static string Hash(string s, int n = 6) { ulong h = 14695981039346656037; foreach (var c in s) { h ^= c; h *= 1099511628211; } h ^= h >> 32; var a = "abcdefghijklmnopqrstuvwxyz234567"; var r = new char[n]; for (int i = 0; i < n; i++) { r[i] = a[(int)(h & 31)]; h >>= 5; } return new string(r); }
  public static void Load(string dir) {
    var res = new ByName { Dir = dir };
    foreach (var f in Directory.GetFiles(dir, "*.dll").OrderBy(x => x, StringComparer.Ordinal)) res.Get(Path.GetFileNameWithoutExtension(f));
    var seen = new HashSet<string>(); foreach (var a in Asm.Values) foreach (var t in a.MainModule.GetTypes()) if (!seen.Add(San(t.FullName))) dup.Add(San(t.FullName));
    TypeDefinition S(string n) => Corlib.MainModule.GetType(n);
    TObject = Inst(S("System.Object"), TI.None); TValueType = Inst(S("System.ValueType"), TI.None); TArray = Inst(S("System.Array"), TI.None); TString = Inst(S("System.String"), TI.None); TEnum = Inst(S("System.Enum"), TI.None); TVoid = Inst(S("System.Void"), TI.None); TInt32 = Inst(S("System.Int32"), TI.None); TDelegate = Inst(S("System.Delegate"), TI.None); TMDelegate = Inst(S("System.MulticastDelegate"), TI.None); TException = Inst(S("System.Exception"), TI.None); TType = Inst(S("System.RuntimeType"), TI.None);
    foreach (var n in new[] { "IList`1", "ICollection`1", "IEnumerable`1", "IReadOnlyList`1", "IReadOnlyCollection`1" }) ArrItfs.Add(S("System.Collections.Generic." + n));
  }
  public static TypeDefinition Find(string full, string asm = null) { if (asm != null) return Asm.TryGetValue(asm, out var a) ? a.MainModule.GetType(full) : null; foreach (var x in Asm.Values) { var t = x.MainModule.GetType(full); if (t != null) return t; } return null; }
  public static string AsmOf(TypeDefinition d) => d.Module.Assembly.Name.Name;
  public static string DKey(TypeDefinition d) { if (!tkeys.TryGetValue(d, out var k)) tkeys[d] = k = AsmOf(d) + "|" + d.FullName; return k; }
  public static TI Inst(TypeDefinition d, TI[] args) {
    var key = DKey(d); if (args.Length > 0) key += "<" + string.Join(",", args.Select(a => a.Key)) + ">"; if (tis.TryGetValue(key, out var t)) return t;
    t = new TI { Key = key, Def = d, Args = args, Depth = args.Length == 0 ? 1 : 1 + args.Max(a => a.Depth), IsItf = d.IsInterface, IsVT = d.IsValueType && d.FullName != "System.Enum" }; tis[key] = t;
    var n = San(d.FullName); if (dup.Contains(n)) n += "_" + Hash(DKey(d), 4); if (args.Length > 0) n += "_" + San(Short(args[0])) + "_" + Hash(key); t.Name = n;
    if (d.Module.Assembly.Name.Name == "mscorlib" && prims.TryGetValue(d.FullName, out var p)) { t.Kind = p.Item1; t.C = p.Item2; t.Prim = true; return t; }
    if (d.IsEnum) { t.IsEnum = true; foreach (var f in d.Fields) if (!f.IsStatic) t.Under = T(f.FieldType, args, null); t.Kind = t.Under.Kind; t.C = t.Under.C; return t; }
    if (t.IsVT) { t.Kind = K.V; t.C = "V_" + n; } else { t.Kind = K.O; t.C = "Obj*"; } return t; }
  static string Short(TI t) { if (t.Elem != null) return Short(t.Elem) + "A"; var n = t.Def?.Name ?? "x"; return n.Length > 24 ? n[..24] : n; }
  static TI Wrap(TI e, string suf, Action<TI> set) { var key = e.Key + suf; if (tis.TryGetValue(key, out var t)) return t; t = new TI { Key = key, Elem = e, Depth = e.Depth, Kind = K.N, C = "intptr_t" }; set(t); t.Name = e.Name + San(suf).Replace('_', 'p'); tis[key] = t; return t; }
  public static TI Arr(TI e, int rank = 1, bool vec = true) => Wrap(e, rank == 1 && vec ? "[]" : "[" + rank + "]", t => { t.Rank = rank; t.Vec = vec && rank == 1; t.Kind = K.O; t.C = "Obj*"; t.Depth = e.Depth; t.Def = null; });
  public static TI PtrTo(TI e) => Wrap(e, "*", t => t.Ptr = true); public static TI RefTo(TI e) => Wrap(e, "&", t => t.Ref = true);
  public static TI T(TypeReference r, TI[] ta, TI[] ma) {
    switch (r) {
      case GenericParameter g: { var a = g.Type == GenericParameterType.Type ? ta : ma; if (a != null && g.Position < a.Length) return a[g.Position]; var key = (g.Type == GenericParameterType.Type ? "!" : "!!") + g.Position; if (!tis.TryGetValue(key, out var t)) tis[key] = t = new TI { Key = key, Name = "mvar" + g.Position, MVar = true, Kind = K.O, C = "Obj*", Depth = 1 }; return t; }
      case ArrayType a: return Arr(T(a.ElementType, ta, ma), a.Rank, a.IsVector);
      case ByReferenceType b: return RefTo(T(b.ElementType, ta, ma));
      case PointerType p: return PtrTo(T(p.ElementType, ta, ma));
      case PinnedType p: return T(p.ElementType, ta, ma);
      case RequiredModifierType p: return T(p.ElementType, ta, ma);
      case OptionalModifierType p: return T(p.ElementType, ta, ma);
      case FunctionPointerType: return Inst(Corlib.MainModule.GetType("System.IntPtr"), TI.None);
      case GenericInstanceType gi: { var d = Res(gi.ElementType); if (d == null) return TObject; var args = new TI[gi.GenericArguments.Count]; for (int i = 0; i < args.Length; i++) args[i] = T(gi.GenericArguments[i], ta, ma); return Inst(d, args); }
      default: { var d = Res(r); return d == null ? TObject : Inst(d, TI.None); }
    } }
  static readonly Dictionary<TypeReference, TypeDefinition> rc = new();
  static TypeDefinition Res(TypeReference r) { if (r is TypeDefinition td) return td; if (rc.TryGetValue(r, out var d)) return d; try { d = r.Resolve(); } catch { } if (d == null) Warn("unresolved type " + r.FullName + " in " + r.Scope?.Name); rc[r] = d; return d; }
  // methods
  static readonly Dictionary<(MethodDefinition, TI, string), MI> mis = new(); public static IEnumerable<MI> AllMethods => mis.Values;
  public static MI MInst(MethodDefinition d, TI decl, TI[] ma) {
    ma ??= TI.None; var mk = ma.Length == 0 ? "" : string.Join(",", ma.Select(a => a.Key)); if (mis.TryGetValue((d, decl, mk), out var m)) return m;
    m = new MI { Def = d, Decl = decl, MA = ma, Static = d.IsStatic }; mis[(d, decl, mk)] = m; var use = ma.Length == 0 && d.HasGenericParameters ? null : ma;
    m.Ret = T(d.ReturnType, decl.Args, use); m.P = new TI[d.Parameters.Count]; for (int i = 0; i < m.P.Length; i++) m.P[i] = T(d.Parameters[i].ParameterType, decl.Args, use);
    m.Key = decl.Key + "::" + d.Name + (ma.Length > 0 ? "<" + mk + ">" : d.HasGenericParameters ? "`" + d.GenericParameters.Count : "") + "(" + string.Join(",", m.P.Select(p => p.Key)) + ")" + m.Ret.Key;
    m.Native = IsNative(d); m.C = m.Native ? NativeName(m) : decl.Name + "__" + San(d.Name) + "_" + Hash(m.Key); return m; }
  static string NativeName(MI m) { var d = m.Def; int same = d.DeclaringType.Methods.Count(x => x.Name == d.Name); var n = m.Decl.Name + "_" + San(d.Name.TrimStart('.')); if (same > 1) foreach (var p in m.P) n += "_" + PN(p); if (m.MA.Length > 0) n += "_" + Hash(m.Key); return n; }
  static string PN(TI t) => t.Ref ? PN(t.Elem) + "R" : t.Ptr ? PN(t.Elem) + "P" : t.IsArr ? PN(t.Elem) + "A" : San(t.Def?.Name ?? t.Name);
  public static MI M(MethodReference r, TI[] ta, TI[] ma) {
    var gim = r as GenericInstanceMethod; var er = gim != null ? gim.ElementMethod : r; MethodDefinition d = null; if (er is MethodDefinition md) d = md; else if (!mrc.TryGetValue(er, out d)) { try { d = er.Resolve(); } catch { } if (d == null) Warn("unresolved method " + r.FullName); mrc[er] = d; }
    if (d == null) return null; var dt = T(r.DeclaringType, ta, ma); for (var x = dt; x != null; x = x.Base) if (x.Def == d.DeclaringType) { dt = x; break; }
    if (dt.Def != d.DeclaringType) { Warn("declaring type mismatch " + r.FullName); return null; }
    var a = TI.None; if (gim != null) { a = new TI[gim.GenericArguments.Count]; for (int i = 0; i < a.Length; i++) a[i] = T(gim.GenericArguments[i], ta, ma); }
    return MInst(d, dt, a); }
  static readonly Dictionary<MethodReference, MethodDefinition> mrc = new();
  public static FI F(FieldReference r, TI[] ta, TI[] ma) { FieldDefinition d = null; if (r is FieldDefinition fd) d = fd; else if (!frc.TryGetValue(r, out d)) { try { d = r.Resolve(); } catch { } if (d == null) Warn("unresolved field " + r.FullName); frc[r] = d; } if (d == null) return null; var dt = T(r.DeclaringType, ta, ma); for (var x = dt; x != null; x = x.Base) if (x.Def == d.DeclaringType) return x.Field(d); return null; }
  static readonly Dictionary<FieldReference, FieldDefinition> frc = new();
  public static bool SameSig(MI a, MI b) { if (a.P.Length != b.P.Length || a.Def.GenericParameters.Count != b.Def.GenericParameters.Count) return false; if (a.Ret != b.Ret) return false; for (int i = 0; i < a.P.Length; i++) if (a.P[i] != b.P[i]) return false; return true; }
  static readonly Dictionary<TI, List<MI>> im = new(); public static List<MI> ItfMethods(TI i) { if (!im.TryGetValue(i, out var l)) { im[i] = l = new(); foreach (var m in i.Def.Methods) if (m.IsVirtual && !m.IsStatic) { var mi = MInst(m, i, null); mi.SlotNo = l.Count; l.Add(mi); } } return l; }
  public static MI ArrImpl(TI arr, TI itf, MethodDefinition m) { var s = itf.Def.Name.Split('`')[0]; string n = s switch { "IList" => m.Name, "ICollection" => "ICollection_" + m.Name, "IEnumerable" => "IEnumerable_" + m.Name, "IReadOnlyList" => "IReadOnlyList_" + m.Name, _ => "IReadOnlyCollection_" + m.Name }; n = "InternalArray__" + n; foreach (var x in TArray.Def.Methods) if (x.Name == n) return MInst(x, TArray, x.HasGenericParameters ? new[] { arr.Elem } : null); Warn("no array method " + n); return null; }
  // which methods come from the native runtime (rules file)
  static readonly HashSet<string> cutT = new(), natM = new(), dropM = new(); static readonly List<string> cutP = new(); public static readonly Dictionary<string, string> Alias = new(), Asks = new(); static readonly Dictionary<TypeDefinition, bool> cc = new(); static readonly HashSet<string> keepT = new();
  public static void Rules(string file) { foreach (var raw in File.ReadLines(file)) { var l = raw.Split('#')[0].Trim(); if (l == "") continue; int sp = l.IndexOf(' '); var cmd = l[..sp]; var a = l[(sp + 1)..].Trim(); switch (cmd) { case "cut": if (a.EndsWith("*")) cutP.Add(a[..^1]); else cutT.Add(a); break; case "keep": keepT.Add(a); break; case "native": natM.Add(a); break; case "drop": dropM.Add(a); break; case "ask": case "alias": { var p = a.Split('='); (cmd == "ask" ? Asks : Alias)[p[0].Trim()] = p[1].Trim(); break; } default: throw new Exception("rule? " + raw); } } }
  public static bool Cut(TypeDefinition d) { if (cc.TryGetValue(d, out var b)) return b; var t = d; b = false; for (var x = d; x != null; x = x.DeclaringType) { if (keepT.Contains(x.FullName)) { cc[d] = false; return false; } if (cutT.Contains(x.FullName)) b = true; } if (!b) { var o = d; while (o.DeclaringType != null) o = o.DeclaringType; foreach (var p in cutP) if (o.FullName.StartsWith(p, StringComparison.Ordinal)) { b = true; break; } } if (d.BaseType?.FullName == "System.MulticastDelegate" || d.IsEnum) b = false; cc[d] = b; return b; }
  public static bool IsNative(MethodDefinition d) { if (d.IsInternalCall || d.IsPInvokeImpl) return true; if (natM.Contains(d.DeclaringType.FullName + "::" + d.Name)) return true; return Cut(d.DeclaringType) && !d.IsAbstract; }
  public static bool Dropped(MethodDefinition d) => dropM.Contains(d.DeclaringType.FullName + "::" + d.Name) || dropM.Contains(d.DeclaringType.FullName + "::*") || dropM.Contains(d.DeclaringType.FullName + "::" + d.Name + "(" + string.Join(",", d.Parameters.Select(p => p.ParameterType.FullName)) + ")");
  public static bool EmptyBody(MethodDefinition d) => d.HasBody && d.Body.Instructions.All(i => i.OpCode.Code is Code.Nop or Code.Ret);
  public static bool IsDelegate(TypeDefinition d) => d?.BaseType != null && d.BaseType.FullName == "System.MulticastDelegate";
  // can a value of type a be used as b (reference conversions and generic variance)?
  public static bool Assignable(TI a, TI b) { if (a == b || b == TObject && a.IsO) return true; if (!a.IsO || !b.IsO) return false; if (b.IsItf) { foreach (var i in a.IsItf ? a.Itfs.Prepend(a) : a.Itfs) if (i == b || Variant(i, b)) return true; return false; } if (a.IsArr && b.IsArr) return a.Rank == b.Rank && a.Vec == b.Vec && Assignable(a.Elem, b.Elem); return a.SubOf(b); }
  public static bool Variant(TI have, TI want) { if (have.Def != want.Def || have.Def == null || have.Args.Length == 0) return false; for (int i = 0; i < have.Args.Length; i++) { var h = have.Args[i]; var w = want.Args[i]; if (h == w) continue; if (!h.IsO || !w.IsO) return false; var g = have.Def.GenericParameters[i]; if (g.IsCovariant ? Assignable(h, w) : g.IsContravariant && Assignable(w, h)) continue; return false; } return true; }
}
