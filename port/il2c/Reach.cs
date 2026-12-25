// Finds every method, type and virtual slot that can run, starting from the scripts the game's data attaches.
using Mono.Cecil; using Mono.Cecil.Cil; using Mono.Cecil.Rocks; using System.Text.Json;

enum CT { Direct, Class, Itf, Gvm, Deleg, Missing }
struct Call { public CT Kind; public MI M; public int Slot; public TI Recv, Con; public bool Box, Deref; }

static class R {
  static MI cur; static readonly Queue<MI> work = new(); public static readonly List<MI> Methods = new(); public static readonly HashSet<MI> Natives = new();
  public static readonly HashSet<TI> Alloced = new(), Types = new(); public static readonly HashSet<TI> Components = new(); public static readonly HashSet<TI> SerTypes = new();
  static readonly Dictionary<TI, List<TI>> subs = new(); static readonly Dictionary<MI, HashSet<TI>> slotRecv = new(); static readonly Dictionary<TypeDefinition, List<(TI T, TI I)>> impls = new(); static readonly Dictionary<TypeDefinition, HashSet<MI>> itfCalled = new();
  public static readonly Dictionary<MI, HashSet<TI>> GvmCalls = new(); public static readonly Dictionary<TI, Dictionary<string, MI>> ByName = new(); static readonly HashSet<string> named = new(); static readonly HashSet<TI> byNameTypes = new();
  public static readonly HashSet<TI> CctorTypes = new();
  public static readonly string[] Messages = "Awake Start OnEnable OnDisable OnDestroy Update LateUpdate FixedUpdate OnApplicationQuit OnApplicationPause OnApplicationFocus OnTriggerEnter2D OnTriggerExit2D OnTriggerStay2D OnCollisionEnter2D OnCollisionExit2D OnCollisionStay2D OnBecameVisible OnBecameInvisible OnPreCull OnPreRender OnPostRender OnRenderObject OnWillRenderObject OnAnimatorMove OnTransformParentChanged OnTransformChildrenChanged OnRectTransformDimensionsChange OnCanvasGroupChanged OnCanvasHierarchyChanged OnDidApplyAnimationProperties OnBeforeTransformParentChanged OnMouseDown OnMouseUp OnMouseEnter OnMouseExit OnMouseOver OnMouseDrag OnMouseUpAsButton".Split(' ');
  static readonly HashSet<string> nameCallers = new() { "Invoke", "InvokeRepeating", "StartCoroutine", "SendMessage", "SendMessageUpwards", "BroadcastMessage" };

  public static void Need(TI t) { if (t == null || t.MVar || !Types.Add(t)) return; if (t.Base != null) Need(t.Base); if (t.Elem != null) Need(t.Elem); foreach (var a in t.Args) Need(a); if (t.Under != null) Need(t.Under); }
  public static MI Real(MI m) { if (m.AliasOf != null) return m.AliasOf; if (W.Alias.Count > 0 && W.Alias.TryGetValue(m.Def.DeclaringType.FullName + "::" + m.Def.Name, out var a)) { var p = a.Split("::"); var t = W.Find(p[0]); var d = t?.Methods.FirstOrDefault(x => x.Name == p[1] && x.Parameters.Count == m.Def.Parameters.Count); if (d == null) throw new Exception("alias target " + a); return m.AliasOf = W.MInst(d, t == m.Decl.Def ? m.Decl : W.Inst(t, m.Decl.Args.Length == t.GenericParameters.Count ? m.Decl.Args : TI.None), m.MA); } return m; }
  public static void Mark(MI m) { if (m == null) return; m = Real(m); if (m.Marked) return; m.Marked = true; m.From = cur; if (m.Def.IsAbstract) return; if (m.Native) { if (!(m.MA.Length > 0 && m.Decl.Def.FullName is "System.Array" or "System.Threading.Interlocked" && m.Def.Name is "GetGenericValueImpl" or "SetGenericValueImpl" or "CompareExchange" or "Exchange")) Natives.Add(m); return; } if (W.IsDelegate(m.Decl.Def)) return; Methods.Add(m); work.Enqueue(m); }
  public static void Cc(TI t) { var c = t.Cctor; if (c == null || !CctorTypes.Add(t)) return; Mark(W.MInst(c, t, null)); }
  public static void Alloc(TI t) {
    if (t == null || t.Kind == K.Void || !Alloced.Add(t)) return; Need(t); if (t.IsItf) return;
    for (var b = t; b != null; b = b.Base) { if (!subs.TryGetValue(b, out var l)) subs[b] = l = new(); l.Add(t); }
    foreach (var s in t.VT) if (slotRecv.TryGetValue(s.Root, out var rs)) foreach (var r in rs) if (t.SubOf(r)) { Mark(s.Impl); break; }
    foreach (var i in t.Itfs) { if (!impls.TryGetValue(i.Def, out var l)) impls[i.Def] = l = new(); l.Add((t, i)); if (itfCalled.TryGetValue(i.Def, out var cs)) foreach (var c in cs.ToArray()) if (Match(t, i, c.Decl)) Mark(ImplOf(t, i, c)); }
    foreach (var g in GvmCalls.Keys.ToArray()) if (GvmImpl(t, g) is MI im) Mark(im); }
  public static bool Match(TI t, TI have, TI want) => have == want || W.Variant(have, want) || t.IsArr && have.Def == want.Def && have.Args.Length == 1 && have.Args[0].IsO && want.Args[0].IsO && W.Assignable(have.Args[0], want.Args[0]) || t.IsArr && t.Vec && have.Def == want.Def && have.Args.Length == 1 && SameInt(have.Args[0], want.Args[0]);
  public static bool SameInt(TI a, TI b) { static K N(TI t) => t.Kind switch { K.U1 => K.I1, K.U2 => K.I2, K.U4 => K.I4, K.U8 => K.I8, var k => k }; return a.Kind != K.O && a.Kind != K.V && (a.IsEnum || b.IsEnum) && N(a) == N(b); }
  static MI ImplOf(TI t, TI i, MI c) { var r = t.ItfImpl(i); return c.SlotNo < r.Length ? r[c.SlotNo] : null; }
  static void CallClass(MI m) { _ = m.Decl.VT; var root = m.Decl.VT[m.SlotNo].Root; if (!slotRecv.TryGetValue(root, out var rs)) slotRecv[root] = rs = new(); if (!rs.Add(m.Decl)) return; if (subs.TryGetValue(m.Decl, out var l)) foreach (var t in l.ToArray()) Mark(t.VT[m.SlotNo].Impl); }
  static void CallItf(MI m) { _ = W.ItfMethods(m.Decl); if (!itfCalled.TryGetValue(m.Decl.Def, out var s)) itfCalled[m.Decl.Def] = s = new(); if (!s.Add(m)) return; if (impls.TryGetValue(m.Decl.Def, out var l)) foreach (var (t, i) in l.ToArray()) if (Match(t, i, m.Decl)) Mark(ImplOf(t, i, m)); }
  public static MI GvmImpl(TI t, MI g) { var gd = W.MInst(g.Def, g.Decl, null); MI f = null; if (g.Decl.IsItf) { _ = W.ItfMethods(g.Decl); foreach (var i in t.Itfs) if (Match(t, i, g.Decl)) { f = ImplOf(t, i, gd); break; } } else if (t.SubOf(g.Decl)) { _ = g.Decl.VT; f = t.VT[gd.SlotNo].Impl; } return f == null ? null : W.MInst(f.Def, f.Decl, g.MA); }
  static void CallGvm(MI m) { if (!GvmCalls.TryGetValue(m, out var s)) { GvmCalls[m] = new(); foreach (var t in Alloced.ToArray()) if (!t.IsItf && GvmImpl(t, m) is MI im) Mark(im); } }
  // every implementation a virtual call can reach; used to turn single-target calls into direct ones
  public static (MI m, TI recv)? Single(Call c) { MI one = null; TI rt = null; if (c.Kind == CT.Class) { if (!subs.TryGetValue(c.M.Decl, out var l)) return null; foreach (var t in l) { var i = Real(t.VT[c.Slot].Impl); if (one == null) { one = i; rt = t; } else if (one != i) return null; } } else if (c.Kind == CT.Itf) { if (!impls.TryGetValue(c.M.Decl.Def, out var l)) return null; foreach (var (t, i) in l) if (Match(t, i, c.M.Decl)) { var x = ImplOf(t, i, c.M); if (x == null) return null; x = Real(x); if (one == null) { one = x; rt = t; } else if (one != x) return null; } } return one == null ? null : (one, rt); }

  public static Call Resolve(MethodReference r, bool virt, TI con, TI[] ta, TI[] ma) {
    var m = W.M(r, ta, ma); if (m == null) return new Call { Kind = CT.Missing }; m = Real(m); var c = new Call { M = m, Kind = CT.Direct, Recv = m.Decl };
    if (W.IsDelegate(m.Decl.Def) && m.Def.Name == "Invoke") { c.Kind = CT.Deleg; return c; }
    if (!virt) return c;
    if (con != null) {
      if (con.IsO) c.Deref = true; else {
        if (!m.Def.IsVirtual) { c.Box = true; c.Con = con; return c; }
        MI f = null; if (m.Decl.IsItf) { _ = W.ItfMethods(m.Decl); int k = W.MInst(m.Def, m.Decl, null).SlotNo; foreach (var i in con.Itfs) if (i == m.Decl) f = con.ItfImpl(i)[k]; if (f == null) foreach (var i in con.Itfs) if (W.Variant(i, m.Decl)) f = con.ItfImpl(i)[k]; } else { _ = m.Decl.VT; int k = W.MInst(m.Def, m.Decl, null).SlotNo; if (k >= 0 && k < con.VT.Count) f = con.VT[k].Impl; }
        if (f == null) { W.Warn("constrained call " + con.Key + " -> " + m.Key); return new Call { Kind = CT.Missing }; }
        if (m.MA.Length > 0) f = W.MInst(f.Def, f.Decl, m.MA); f = Real(f); c.M = f; c.Con = con; c.Box = f.Decl != con; return c; } }
    if (!m.Def.IsVirtual || (m.Def.IsFinal || m.Decl.Def != null && m.Decl.Def.IsSealed) && !m.Def.IsAbstract && !m.Decl.IsItf) return c;
    if (m.MA.Length > 0) { c.Kind = CT.Gvm; return c; }
    if (m.Decl.IsItf) { _ = W.ItfMethods(m.Decl); c.Kind = CT.Itf; c.Slot = m.SlotNo; } else { _ = m.Decl.VT; c.Kind = CT.Class; c.Slot = m.SlotNo; if (c.Slot < 0) { c.Kind = CT.Direct; } }
    return c; }
  static void MarkCall(Call c) { switch (c.Kind) { case CT.Direct: if (c.Box) Alloc(c.Con); if ((c.M.Static || c.M.Def.IsConstructor) && !c.M.Decl.IsArr) Cc(c.M.Decl); Mark(c.M); break; case CT.Class: CallClass(c.M); break; case CT.Itf: CallItf(c.M); break; case CT.Gvm: CallGvm(c.M); break; case CT.Deleg: Need(c.M.Decl); break; } }

  static readonly HashSet<MethodDefinition> simplified = new();
  public static Mono.Cecil.Cil.MethodBody BodyOf(MethodDefinition d) { if (!d.HasBody) return null; if (simplified.Add(d)) d.Body.SimplifyMacros(); return d.Body; }
  // replacements for methods that pick a generic class through reflection
  public static MI Comparer(MI m) { var n = m.Decl.Def?.FullName; if (m.Def.Name != "CreateComparer" || n != "System.Collections.Generic.EqualityComparer`1" && n != "System.Collections.Generic.Comparer`1") return null; bool eq = n.Contains("Equality"); var t = m.Decl.Args[0]; var ml = W.Corlib.MainModule; TI G(string s, TI a) => W.Inst(ml.GetType("System.Collections.Generic." + s), a == null ? TI.None : new[] { a }); var want = W.Inst(ml.GetType(eq ? "System.IEquatable`1" : "System.IComparable`1"), new[] { t }); TI r;
    if (eq && t.Def?.FullName == "System.Byte") r = G("ByteEqualityComparer", null); else if (t.Itfs.Contains(want)) r = G(eq ? "GenericEqualityComparer`1" : "GenericComparer`1", t);
    else if (t.Def?.FullName == "System.Nullable`1" && t.Args[0].Itfs.Contains(W.Inst(want.Def, new[] { t.Args[0] }))) r = G(eq ? "NullableEqualityComparer`1" : "NullableComparer`1", t.Args[0]);
    else if (eq && t.IsEnum) r = G(t.Kind switch { K.I2 => "ShortEnumEqualityComparer`1", K.I1 => "SByteEnumEqualityComparer`1", K.I8 or K.U8 => "LongEnumEqualityComparer`1", _ => "EnumEqualityComparer`1" }, t); else r = G(eq ? "ObjectEqualityComparer`1" : "ObjectComparer`1", t);
    return W.MInst(r.Def.Methods.First(x => x.IsConstructor && !x.IsStatic && x.Parameters.Count == 0), r, null); }
  public static MethodDefinition DefCtor(TI t) => t.Def?.Methods.FirstOrDefault(x => x.IsConstructor && !x.IsStatic && x.Parameters.Count == 0);
  static void Scan(MI m) {
    if (m.TooDeep) { W.Warn("generic nesting too deep: " + m.Def.FullName); return; } if (W.Dropped(m.Def)) return;
    if (Comparer(m) is MI cc) { Alloc(cc.Decl); Mark(cc); return; }
    var b = BodyOf(m.Def); if (b == null) return; var ta = m.Decl.Args; var ma = m.MA; TI con = null; bool names = false; List<string> strs = null;
    foreach (var h in b.ExceptionHandlers) if (h.CatchType != null) Need(W.T(h.CatchType, ta, ma));
    foreach (var i in b.Instructions) { switch (i.OpCode.Code) {
      case Code.Constrained: con = W.T((TypeReference)i.Operand, ta, ma); continue;
      case Code.Call: case Code.Callvirt: { var r = (MethodReference)i.Operand; if (r.DeclaringType is ArrayType) break;
          if (r is GenericInstanceMethod gi) { var ga = W.T(gi.GenericArguments[0], ta, ma); if (r.Name == "CreateInstance" && r.DeclaringType.FullName == "System.Activator") { if (DefCtor(ga) is MethodDefinition dc && !ga.IsVT) { Alloc(ga); Cc(ga); Mark(W.MInst(dc, ga, null)); } if (ga.IsO) Alloc(ga); break; } if (r.Name is "AddComponent" or "CreateInstance" or "AddOrGetComponent" or "GetOrAddComponent" && ga.IsO) Component(ga); Need(ga); }
          if (nameCallers.Contains(r.Name)) names = true; MarkCall(Resolve(r, i.OpCode.Code == Code.Callvirt, con, ta, ma)); break; }
      case Code.Newobj: { var r = (MethodReference)i.Operand; if (r.DeclaringType is ArrayType at) { Alloc(W.T(at, ta, ma)); break; } var c = W.M(r, ta, ma); if (c == null) break; if (c.Decl == W.TString) { Mark(StringCtor(c)); break; } if (!c.Decl.IsVT) Alloc(c.Decl); Cc(c.Decl); if (!W.IsDelegate(c.Decl.Def)) Mark(c); break; }
      case Code.Ldftn: { var c = W.M((MethodReference)i.Operand, ta, ma); if (c != null) { if (c.Static) Cc(c.Decl); Mark(c); } break; }
      case Code.Ldvirtftn: MarkCall(Resolve((MethodReference)i.Operand, true, null, ta, ma)); break;
      case Code.Newarr: Alloc(W.Arr(W.T((TypeReference)i.Operand, ta, ma))); break;
      case Code.Box: { var t = W.T((TypeReference)i.Operand, ta, ma); if (!t.IsO) Alloc(t.Def?.FullName == "System.Nullable`1" ? t.Args[0] : t); break; }
      case Code.Castclass: case Code.Isinst: case Code.Unbox: case Code.Unbox_Any: Need(W.T((TypeReference)i.Operand, ta, ma)); break;
      case Code.Ldtoken: if (i.Operand is TypeReference tr) { var tt = W.T(tr, ta, ma); Need(tt); if (tt.Def != null && !tt.Open && !tt.IsArr && !tt.Def.IsAbstract && IsMB(tt)) Component(tt); } break;
      case Code.Ldsfld: case Code.Ldsflda: case Code.Stsfld: { var f = W.F((FieldReference)i.Operand, ta, ma); if (f != null) Cc(f.Decl); break; }
      case Code.Ldstr: (strs ??= new()).Add((string)i.Operand); break;
    } con = null; }
    if (names && strs != null) foreach (var s in strs) Name(s); }
  public static MI StringCtor(MI c) { foreach (var x in W.TString.Def.Methods) if (x.Name == "CreateString" && !x.IsStatic && x.Parameters.Count == c.P.Length) { var y = W.MInst(x, W.TString, null); if (y.P.SequenceEqual(c.P)) return y; } foreach (var x in W.TString.Def.Methods) if (x.Name is "CreateString" or "Ctor" && x.Parameters.Count == c.P.Length) { var y = W.MInst(x, W.TString, null); if (y.P.Select(p => p.Key).SequenceEqual(c.P.Select(p => p.Key))) return y; } W.Warn("no string constructor " + c.Key); return null; }
  static bool IsMB(TI t) { for (var b = t; b != null; b = b.Base) if (b.Def?.FullName is "UnityEngine.MonoBehaviour" or "UnityEngine.ScriptableObject") return true; return false; }
  static bool IsUObj(TI t) { for (var b = t; b != null; b = b.Base) if (b.Def?.FullName == "UnityEngine.Object") return true; return false; }
  static void Add(TI t, string n) { if (!ByName.TryGetValue(t, out var d)) ByName[t] = d = new(); if (d.ContainsKey(n)) return; for (var b = t; b?.Def != null; b = b.Base) { if (b.Def.FullName is "UnityEngine.MonoBehaviour" or "UnityEngine.ScriptableObject" && IsMB(t)) break; var m = b.Def.Methods.Where(x => x.Name == n && !x.HasGenericParameters && x.Parameters.Count <= 1).OrderBy(x => x.Parameters.Count).FirstOrDefault(); if (m == null) continue; var mi = W.MInst(m, b, null); if (m.IsVirtual) { _ = b.VT; if (mi.SlotNo >= 0) mi = t.VT[mi.SlotNo].Impl; } d[n] = mi; Mark(mi); return; } }
  public static void Name(string s) { if (!named.Add(s)) return; foreach (var t in Components.Concat(byNameTypes).ToArray()) Add(t, s); }
  public static void NameOn(TI t, string s) { Need(t); Add(t, s); }
  public static void NamedType(TI t) { byNameTypes.Add(t); }
  public static void Component(TI t) { if (t == null || t.IsItf || !Components.Add(t)) return; Alloc(t); Cc(t); if (!IsMB(t)) return; if (DefCtor(t) is MethodDefinition c) { if (!t.Def.IsAbstract) Mark(W.MInst(c, t, null)); } foreach (var s in Messages) Add(t, s); foreach (var s in named.ToArray()) Add(t, s); SerFields(t); foreach (var a in t.Def.CustomAttributes) if (a.AttributeType.Name == "RequireComponent") foreach (var x in a.ConstructorArguments) if (x.Value is TypeReference r) Component(W.T(r, TI.None, null)); }
  public sealed class SF { public FI F; public string Kind; public TI Type; } // one serialized field
  static readonly Dictionary<TI, List<SF>> sf = new();
  static readonly Dictionary<string, string> builtin = new() { ["UnityEngine.Vector2"] = "F2", ["UnityEngine.Vector3"] = "F3", ["UnityEngine.Vector4"] = "F4", ["UnityEngine.Quaternion"] = "F4", ["UnityEngine.Color"] = "F4", ["UnityEngine.Rect"] = "F4", ["UnityEngine.Bounds"] = "F6", ["UnityEngine.Matrix4x4"] = "F16", ["UnityEngine.Color32"] = "I4", ["UnityEngine.LayerMask"] = "I4", ["UnityEngine.Vector2Int"] = "F2", ["UnityEngine.Vector3Int"] = "F3", ["UnityEngine.RectInt"] = "F4", ["UnityEngine.BoundsInt"] = "F6", ["UnityEngine.AnimationCurve"] = "CURVE", ["UnityEngine.Gradient"] = "GRAD", ["UnityEngine.RectOffset"] = "ROFF", ["UnityEngine.GUIStyle"] = "STYLE" };
  static string SerKind(TI t, bool elem) { if (t.IsEnum) return t.Kind.ToString(); switch (t.Def?.FullName) { case "System.String": return "STR"; case "System.Boolean": case "System.Byte": case "System.SByte": case "System.Int16": case "System.UInt16": case "System.Char": case "System.Int32": case "System.UInt32": case "System.Int64": case "System.UInt64": case "System.Single": case "System.Double": return t.Kind.ToString(); }
    if (t.Def != null && builtin.TryGetValue(t.Def.FullName, out var b)) return b; if (t.IsArr) return !elem && t.Vec && SerKind(t.Elem, true) is string e && e != null ? "ARR" : null; if (t.Def?.FullName == "System.Collections.Generic.List`1") return !elem && SerKind(t.Args[0], true) != null ? "LIST" : null;
    if (t.Def == null || t.IsItf || t.Kind != K.O && t.Kind != K.V) return null; if (IsUObj(t)) return "PPTR"; var a = W.AsmOf(t.Def); if (a is "mscorlib" or "netstandard" or "System" || a.StartsWith("System.") || W.IsDelegate(t.Def)) return null; if (!t.Def.IsSerializable || t.Def.IsAbstract && !t.IsVT) return null; return "CLASS"; }
  public static List<SF> SerFields(TI t) { if (sf.TryGetValue(t, out var l)) return l; sf[t] = l = new(); if (t.Def == null) return l; if (t.Base != null && t.Base.Def.FullName is not ("UnityEngine.MonoBehaviour" or "UnityEngine.ScriptableObject" or "System.Object" or "System.ValueType" or "UnityEngine.Object")) l.AddRange(SerFields(t.Base)); SerTypes.Add(t); Need(t);
    foreach (var f in t.Fields) { var d = f.Def; if (d.IsInitOnly || d.IsNotSerialized || d.IsStatic) continue; bool sr = d.CustomAttributes.Any(a => a.AttributeType.Name == "SerializeReference"); if (!d.IsPublic && !sr && !d.CustomAttributes.Any(a => a.AttributeType.Name == "SerializeField")) continue; if (d.CustomAttributes.Any(a => a.AttributeType.Name == "FixedBufferAttribute")) { W.Warn("fixed buffer field " + d.FullName); continue; } var k = SerKind(f.Type, false); if (k == null) continue; l.Add(new SF { F = f, Kind = k, Type = f.Type }); SerNeed(f.Type); }
    return l; }
  public static string ElemKind(TI t) => SerKind(t, true);
  static void SerNeed(TI t) { Need(t); if (t.IsArr) { Alloc(t); SerNeed(t.Elem); return; } if (t.Def?.FullName == "System.Collections.Generic.List`1") { Alloc(t); Alloc(W.Arr(t.Args[0])); Mark(W.MInst(DefCtor(t), t, null)); Cc(t); SerNeed(t.Args[0]); return; } var k = SerKind(t, true); if (k == "CLASS") { if (!t.IsVT) { Alloc(t); Cc(t); if (DefCtor(t) is MethodDefinition c) Mark(W.MInst(c, t, null)); } foreach (var s in new[] { "OnAfterDeserialize", "OnBeforeSerialize" }) if (t.Itfs.Any(i => i.Def.Name == "ISerializationCallbackReceiver")) Add(t, s); SerFields(t); } else if (k is "CURVE" or "GRAD" or "ROFF") Alloc(t); }
  public static void Run() { while (work.Count > 0) { var m = work.Dequeue(); cur = m; try { Scan(m); } catch (Exception e) { throw new Exception("scan " + m.Key, e); } } }
}
