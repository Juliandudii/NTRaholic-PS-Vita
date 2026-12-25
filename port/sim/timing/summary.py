"""summary.py <processor.tsv> <pixels.txt> <from> <to> [lines]: what the pictures cost, in milliseconds. 60 pictures a second leave 16.67 for each of the two chips; they work side by side.

Processor: cycles of the main thread at 444 MHz.
Graphics chip (an SGX543MP4+): every layer counts with the area it covers. A pixel costs reads of pictures and instructions, both taken high from the shaders in
engine/shaders.h. The chip does 8 reads and 16 instructions in each cycle at 222 MHz; the one that takes longer decides."""
import sys

MS = 444e3
KIND = ["tex", "clip", "alpha", "straight", "pma", "copy", "overlay", "soft", "hue", "sdf", "vig", "grade", "l2d", "l2dm", "mask", "l2dc", "maskin", "clear", "stencil"]   # the programs of engine/shaders.h, then clearing and the masks for cut-off areas
READS = [1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 0, 1, 1, 2, 1, 1, 1, 0, 0]
WORK = [6, 7, 5, 7, 6, 3, 20, 34, 18, 16, 24, 18, 6, 9, 8, 3, 5, 2, 1]


def processor(path, lines):
    pictures, parts = [], []
    for l in open(path):
        c = l.rstrip("\n").split("\t")
        if l[0] == "F":
            pictures.append([float(x) for x in c[1:]])
        elif l[0] in "PS":
            parts.append([float(x) for x in c[1:8]] + [c[8]])
    t = sorted(p[1] / MS for p in pictures); n = len(t)
    print(f"Processor: {n} pictures, average {sum(t) / n:.2f} ms, 95 of 100 below {t[min(n - 1, int(.95 * n))]:.2f}, slowest {t[-1]:.2f} ms; {sum(p[2] for p in pictures) / n / 1e6:.2f} million instructions each")
    for title, k in (("with everything they call", 1), ("on their own", 2)):
        if lines:
            print(f"  functions that take longest, {title}:")
        for p in sorted(parts, key=lambda p: -p[k])[:lines]:
            print(f"  {p[k] / 444:9.1f} us {p[0]:9.2f} calls  {p[7][:110]}")


def chip(path, count):
    rows = []
    for l in open(path).read().split("\n")[-count - 21:-21]:       # the program runs 20 pictures longer
        v = [int(x) for x in l.split()]
        if len(v) == 24:
            p = v[1:20]; reads = sum(a * b for a, b in zip(p, READS)) / 1776e3; work = sum(a * b for a, b in zip(p, WORK)) / 3552e3
            rows.append((max(reads, work), reads, work, v[21], v[22], p))
    if not rows:
        return
    w = max(rows); print(f"Graphics chip: average {sum(r[0] for r in rows) / len(rows):.1f} ms, heaviest picture {w[0]:.1f} ms (reads {w[1]:.1f}, instructions {w[2]:.1f}), {w[3]} corners, {w[4]} draws")
    print("  its layers, in full screens: " + ", ".join(f"{k} {n / (960 * 544):.1f}" for k, n in zip(KIND, w[5]) if n > 26000))


if __name__ == "__main__":
    a = sys.argv; processor(a[1], int(a[5]) if len(a) > 5 else 0); chip(a[2], int(a[4]) - int(a[3]))
