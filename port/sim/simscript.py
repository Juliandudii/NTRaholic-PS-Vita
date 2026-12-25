"""simscript.py <list for the Linux test program>: the same list as commands for the simulated console (SIM_BOT).

Prints two lines: the frame of the last command and the names of commands the simulated console doesn't know ("-" if there are none),
then the commands. `shot` and everything that only writes into the log of the Linux program is left out."""
import sys

QUIET = set("shot game treeall tree where parts noparts mem apps texts roots spots items dim boxes list near who draws overlaps layers quit".split())
SAME = set("load scene show hide pad stick state zoom ride goto walktest app more feat report life".split())

out, last, unknown = [], 0, set()
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    p = line.split("#")[0].split()
    if len(p) < 2 or not p[0].isdigit(): continue
    t, c, a = int(p[0]), p[1], p[2:]; last = max(last, t)
    if c in SAME: out.append((t, " ".join([c] + a)))
    elif c == "finger": out.append((t, "finger " + " ".join(a[1:])))  # the simulated console has one finger
    elif c in ("tap", "click", "down") and len(a) >= 2:
        out.append((t, "finger %d %d" % (float(a[0]), float(a[1]))))
        if c != "down": out.append((t + 4, "finger up"))
    elif c == "up": out.append((t, "finger up"))
    elif c == "bot" and a and a[0] == "rest": out.append((t, "rest " + " ".join(a[1:])))
    elif c == "bot" and a and a[0] not in ("items", "off"): out.append((t, " ".join(a)))
    elif c == "call": out.append((t, "call " + a[0] + ("/" + " ".join(a[1:]) if len(a) > 1 else "")))
    elif c not in QUIET: unknown.add(c)
print(last, " ".join(sorted(unknown)) or "-"); print(";".join("%d %s" % x for x in out))
