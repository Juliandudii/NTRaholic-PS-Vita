// Reference run of the stories with the original library under .NET; prints the same counters as rt_test.
using System; using System.IO; using System.Linq; using System.Collections.Generic; using Ink.Runtime;
long lines = 0, tags = 0, choices = 0, stories = 0, bad = 0, calls = 0; uint h = 2166136261;
foreach (var a in args.OrderBy(x => x, StringComparer.Ordinal)) { var s = File.ReadAllText(a); if (!s.Contains("\"inkVersion\"")) continue; stories++;
  try { var st = new Story(s); var seen = new HashSet<string>(); for (int p = 0; (p = s.IndexOf("\"x()\":\"", p, StringComparison.Ordinal)) >= 0;) { p += 7; var n = s.Substring(p, s.IndexOf('"', p) - p); if (seen.Add(n)) st.BindExternalFunctionGeneral(n, x => { calls += 1 + x.Length; return null; }); }
    uint h0 = 2166136261; long l0 = lines; int turns = 0; for (;;) { while (st.canContinue) { var l = st.Continue(); lines++; foreach (var c in l) h0 = unchecked((h0 ^ c) * 16777619); if (st.currentTags != null) tags += st.currentTags.Count; } var cc = st.currentChoices; if (cc == null || cc.Count == 0 || ++turns > 200) break; choices += cc.Count; st.ChooseChoiceIndex(turns % cc.Count); } h ^= h0; if (Environment.GetEnvironmentVariable("PER") != null) Console.WriteLine($"S {System.IO.Path.GetFileName(a)} {lines - l0} {h0:x8}"); }
  catch (Exception e) { bad++; if (bad < 6) Console.WriteLine($"{a}: {e.GetType().FullName}: {e.Message}"); } }
Console.WriteLine($"calls {calls}, stories {stories}, lines {lines}, tags {tags}, choices {choices}, text hash {h:x8}, failed {bad}");
