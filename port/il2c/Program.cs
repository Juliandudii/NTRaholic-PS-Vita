// il2c: translates the game's .NET DLLs (from the user's own copy) to C++.
// usage: il2c <Managed dir> <usage.json> <named calls dir> <RuntimeInitializeOnLoads.json> <rules.txt> <exports.txt> <out dir> [--scan]
using System.Text.Json; using Mono.Cecil;
var sw = System.Diagnostics.Stopwatch.StartNew(); W.Rules(args[4]); W.Load(args[0]); R.Alloc(W.TString); R.Alloc(W.TObject); R.Alloc(W.TType); R.Alloc(W.Arr(W.TObject)); R.Alloc(W.Arr(W.TString)); R.Need(W.TDelegate); R.Need(W.TException);
Exports.Load(args[5]);
var used = JsonDocument.Parse(File.ReadAllText(args[1])).RootElement; var seen = new HashSet<string>(); int nr = 0, un = 0;
foreach (var f in Directory.GetFiles(args[2], "*.json").OrderBy(x => x, StringComparer.Ordinal)) { var d = JsonDocument.Parse(File.ReadAllText(f)).RootElement; foreach (var e in d.GetProperty("events").EnumerateObject()) R.Name(e.Name); foreach (var c in d.GetProperty("calls").EnumerateArray()) { var tn = c[0].GetString(); var mn = c[1].GetString(); if (mn == "") continue; if (tn == "") { R.Name(mn); continue; } var p = tn.Split(','); var td = W.Find(p[0].Trim().Replace('+', '/')); if (td == null) { W.Warn("event target type " + tn); continue; } R.NameOn(W.Inst(td, TI.None), mn); R.Name(mn); } }
foreach (var n in new[] { "UnityEngine.GameObject", "UnityEngine.AudioSource", "UnityEngine.Animator", "UnityEngine.Behaviour", "UnityEngine.Playables.PlayableDirector" }) foreach (var m in new[] { "SetActive", "Play", "Stop", "Pause", "PlayDelayed", "set_enabled" }) { var td = W.Find(n); if (td.Methods.Any(x => x.Name == m && x.Parameters.Count <= 1)) R.NameOn(W.Inst(td, TI.None), m); }
foreach (var file in used.EnumerateObject()) foreach (var e in file.Value.EnumerateArray()) { var a = e[0].GetString(); var c = e[1].GetString(); if (!seen.Add(a + "|" + c)) continue; var t = W.Find(c, a); if (t == null) { un++; W.Warn("attached script not found: " + a + " " + c); continue; } if (W.Cut(t)) continue; nr++; R.Component(W.Inst(t, TI.None)); }
foreach (var e in JsonDocument.Parse(File.ReadAllText(args[3])).RootElement.GetProperty("root").EnumerateArray()) { var a = e.GetProperty("assemblyName").GetString(); var ns = e.GetProperty("nameSpace").GetString(); var t = W.Find((ns == "" ? "" : ns + ".") + e.GetProperty("className").GetString(), a); var m = t?.Methods.FirstOrDefault(x => x.Name == e.GetProperty("methodName").GetString()); if (m == null || W.Cut(t)) continue; var mi = W.MInst(m, W.Inst(t, TI.None), null); R.Cc(mi.Decl); R.Mark(mi); Exports.InitMethods.Add((mi, e.TryGetProperty("loadTypes", out var lt) ? lt.GetInt32() : 0)); }
R.Run();
Console.WriteLine($"root scripts {nr} (missing {un}); types {R.Types.Count}; allocated {R.Alloced.Count}; methods {R.Methods.Count}; natives {R.Natives.Count}; IL {R.Methods.Sum(m => m.Def.HasBody ? m.Def.Body.Instructions.Count : 0)}; {sw.ElapsedMilliseconds} ms");
if (args.Contains("--scan")) {
  foreach (var g in R.Methods.GroupBy(m => W.AsmOf(m.Def.DeclaringType)).OrderByDescending(g => g.Sum(m => m.Def.HasBody ? m.Def.Body.Instructions.Count : 0)).Take(24)) Console.WriteLine($"  {g.Key,-36} methods {g.Count(),6}  IL {g.Sum(m => m.Def.HasBody ? m.Def.Body.Instructions.Count : 0),8}");
  Console.WriteLine("largest namespaces / types:"); foreach (var g in R.Methods.GroupBy(m => { var d = m.Def.DeclaringType; while (d.DeclaringType != null) d = d.DeclaringType; return W.AsmOf(d) + " " + (d.Namespace == "" ? d.Name : d.Namespace); }).OrderByDescending(g => g.Sum(m => m.Def.HasBody ? m.Def.Body.Instructions.Count : 0)).Take(45)) Console.WriteLine($"  {g.Key,-70} methods {g.Count(),6}  IL {g.Sum(m => m.Def.HasBody ? m.Def.Body.Instructions.Count : 0),8}");
  File.WriteAllLines(Path.Combine(args[6], "natives.txt"), R.Natives.Select(m => W.AsmOf(m.Def.DeclaringType) + "\t" + m.C + "\t" + m.Def.FullName).OrderBy(x => x)); File.WriteAllLines(Path.Combine(args[6], "methods.txt"), R.Methods.Select(m => W.AsmOf(m.Def.DeclaringType) + "\t" + m.Key).OrderBy(x => x));
}
else if (args.Contains("--why")) { var pat = args[Array.IndexOf(args, "--why") + 1]; int k = 0; foreach (var m in R.Methods.Concat(R.Natives)) if (m.Key.Contains(pat)) { if (k++ > 5) break; Console.WriteLine("---"); for (var x = m; x != null; x = x.From) Console.WriteLine("  " + (x.Key.Length > 170 ? x.Key[..170] : x.Key)); } }
else Emit.All(args[6]);
File.WriteAllLines(Path.Combine(args[6], "warnings.txt"), W.Log); Console.WriteLine($"warnings {W.Log.Count}; done {sw.ElapsedMilliseconds} ms");

static class Exports {
  public static readonly List<(MI, int)> InitMethods = new(); public static readonly List<TI> Types = new(); public static readonly List<MI> Methods = new();
  // "type X" makes a class and its layout visible to the C++ side; "method X::Y" also keeps the method
  public static void Load(string file) { foreach (var raw in File.ReadLines(file)) { var l = raw.Split('#')[0].Trim(); if (l == "") continue; int sp = l.IndexOf(' '); var cmd = l[..sp]; var a = l[(sp + 1)..].Trim(); switch (cmd) {
        case "type": case "itype": { var t = W.Find(a.Replace('+', '/')); if (t == null) { W.Warn("export type " + a); break; } var ti = W.Inst(t, TI.None); Types.Add(ti); R.Need(ti); if (cmd == "type") { R.Alloc(ti); if (ti.IsVT) R.Alloc(W.Arr(ti)); R.Cc(ti); } break; }
        case "name": R.Name(a); break; // a method the native side calls by name
        case "reflect": { var t = W.Find(a.Replace('+', '/')); var ti = W.Inst(t, TI.None); Types.Add(ti); R.Alloc(ti); R.Cc(ti); if (R.DefCtor(ti) is MethodDefinition dc) R.Mark(W.MInst(dc, ti, null)); Emit.Reflect.Add(ti); foreach (var f in ti.Fields) R.Need(f.Type); break; }
        case "array": { var t = W.Find(a); var ti = W.Arr(W.Inst(t, TI.None)); R.Alloc(ti); Types.Add(ti); break; }
        case "method": { var p = a.Split("::"); var t = W.Find(p[0].Replace('+', '/')); if (t == null) { W.Warn("export " + a); break; } var n = p[1]; int cnt = -1; if (n.Contains('/')) { cnt = int.Parse(n.Split('/')[1]); n = n.Split('/')[0]; } bool any = false; foreach (var m in t.Methods) if (m.Name == n && !m.HasGenericParameters && (cnt < 0 || m.Parameters.Count == cnt)) { any = true; var mi = W.MInst(m, W.Inst(t, TI.None), null); R.Cc(mi.Decl); R.Mark(mi); Methods.Add(mi); } if (!any) W.Warn("export method " + a); break; }
        default: throw new Exception("export? " + raw); } } }
}

