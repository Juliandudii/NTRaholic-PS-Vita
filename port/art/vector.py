"""The drawings with smooth lines: a cartoon console, a flat pink one, glowing buttons and the icons of the help page, as SVG.

All of this is the port's own artwork, made to match the look of the pictures it stands in for. `python vector.py out` writes
the SVG files; render.js turns them into PNGs with a browser."""
import os, sys

INK, RED, RED2, BLUE, BLUE2 = "#101014", "#c65657", "#9c1c21", "#65b5de", "#2a7fc6"


def mirror(s):
    return f'<g transform="translate(1100 0) scale(-1 1)">{s}</g>'


# ---- the console in the style of the cartoon mouse: light grey, thin black lines, red for the left and blue for the right button
def cartoon(state):  # 0: both waiting, 1: press L, 2: press R
    body = "M268 372H832C965 372 1052 462 1052 590S965 808 832 808H268C135 808 48 718 48 590S135 372 268 372Z"
    shoulder = "M46 566C22 392 108 268 268 262H398Q424 262 424 290V430H150Z"
    on, off = {0: ("#c65657", "#65b5de"), 1: ("url(#redDown)", "#d9d9d9"), 2: ("#d9d9d9", "url(#blueDown)")}[state]
    lt, rt = {0: ("#fff", "#fff"), 1: ("#fff", "#8d8f95"), 2: ("#8d8f95", "#fff")}[state]
    def marks(c): return f'<g fill="{c}"><path d="M66 148l96 74-20 20z"/><circle cx="176" cy="256" r="11"/><path d="M168 70l52 104-26 10z"/><circle cx="222" cy="206" r="11"/><path d="M286 40l12 112-27 2z"/><circle cx="288" cy="184" r="11"/></g>'
    big = {0: f'<text x="406" y="672" fill="#e0696a">L</text><text x="694" y="672" fill="#73c4ec">R</text><g stroke="#f4f4f4" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M510 566h80m-24-24l24 24-24 24"/><path d="M590 626h-80m24-24l-24 24 24 24"/></g>',
           1: '<text x="550" y="684" fill="#ff7071" style="font-size:270px">L</text>', 2: '<text x="550" y="684" fill="#6fcbff" style="font-size:270px">R</text>'}[state]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 1100"><defs>
<linearGradient id="redDown" x1="0" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#7f1217"/><stop offset=".45" stop-color="#a5262b"/><stop offset=".46" stop-color="#b43a3d"/><stop offset="1" stop-color="#c65657"/></linearGradient>
<linearGradient id="blueDown" x1="1" y1="0" x2=".5" y2="1"><stop offset="0" stop-color="#1a62ab"/><stop offset=".45" stop-color="#2a7fc6"/><stop offset=".46" stop-color="#459ad6"/><stop offset="1" stop-color="#65b5de"/></linearGradient>
<linearGradient id="shell" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e4e7e4"/><stop offset=".5" stop-color="#d6dbd6"/><stop offset="1" stop-color="#cfd0d0"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a3d49"/><stop offset=".42" stop-color="#2b2d37"/><stop offset=".43" stop-color="#20222a"/><stop offset="1" stop-color="#191b21"/></linearGradient></defs>
<style>text{{font-family:PortSans,sans-serif;font-weight:700;text-anchor:middle;font-size:220px}}.s{{font-size:84px}}</style>
{marks("#c65657") if state == 1 else mirror(marks("#65b5de")) if state == 2 else ""}
<g stroke="{INK}" stroke-width="9" stroke-linejoin="round"><path d="{shoulder}" fill="{on}"/>{mirror(f'<path d="{shoulder}" fill="{off}"/>')}<path d="{body}" fill="url(#shell)"/></g>
<text class="s" x="272" y="350" fill="{lt}">L</text><text class="s" x="828" y="350" fill="{rt}">R</text>
<path d="M54 640C78 742 152 803 268 803H832C948 803 1022 742 1046 640C1014 722 944 770 832 770H268C156 770 86 722 54 640Z" fill="#b5b2b5"/>
<path d="M432 372V384H668V372" fill="none" stroke="#8b8d92" stroke-width="5"/>
<rect x="240" y="402" width="620" height="372" rx="20" fill="#c3c5c6" stroke="{INK}" stroke-width="6"/><rect x="262" y="422" width="576" height="332" rx="8" fill="url(#glass)" stroke="{INK}" stroke-width="5"/>{big}
<path d="M112 486C126 440 168 410 222 404C240 403 240 421 224 427C182 440 158 466 147 501C140 520 106 512 112 486Z" fill="#fff"/><path d="M880 783C925 776 962 757 985 730C991 723 1000 730 995 739C974 770 930 791 884 795C874 795 871 785 880 783Z" fill="#fff" opacity=".8"/>
<g stroke="{INK}" stroke-width="6" stroke-linejoin="round"><path d="M127 500h38v38h38v38h-38v38h-38v-38h-38v-38h38z" fill="#f1f3f1"/><circle cx="146" cy="688" r="37" fill="#8f9297"/><circle cx="954" cy="688" r="37" fill="#8f9297"/></g><circle cx="146" cy="683" r="23" fill="#c2c4c8"/><circle cx="954" cy="683" r="23" fill="#c2c4c8"/>
<g stroke="{INK}" stroke-width="5"><circle cx="954" cy="511" r="23" fill="#6fc7a5"/><circle cx="954" cy="603" r="23" fill="#6d9be0"/><circle cx="908" cy="557" r="23" fill="#dc8fc0"/><circle cx="1000" cy="557" r="23" fill="#e2706f"/></g></svg>'''


# ---- the flat pink one; it must look right when the game mirrors it, so there are no letters on it
def pink(down):
    a = "#ff5b98" if down else "#fff"
    sh = "M11 126C5 90 24 66 56 66H72Q79 66 79 73V104H30Z"
    marks = '<g stroke="#fff" stroke-width="17" stroke-linecap="round"><path id="a" d="M16 46l7 10M36 33l4 12M58 27l1 12"/></g><g stroke="#ff5b98" stroke-width="10" stroke-linecap="round"><path d="M16 46l7 10M36 33l4 12M58 27l1 12"/></g>' if down else ""
    body = '<rect x="10" y="84" width="160" height="88" rx="42"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 209">{marks}
<g fill="#fff" stroke="#fff" stroke-width="11" stroke-linejoin="round"><path d="{sh}"/><path d="{sh}" transform="translate(180 0) scale(-1 1)"/>{body}</g>
<g stroke="#fe7e8d" stroke-width="5" stroke-linejoin="round"><path d="{sh}" fill="{a}"/><path d="{sh}" transform="translate(180 0) scale(-1 1)" fill="#fff"/></g>
<g fill="#fff" stroke="#fff" stroke-width="6">{body}</g><g fill="#fe7e8d">{body}</g>
<rect x="49" y="98" width="82" height="58" rx="6" fill="#fff"/><path d="M90 146C76 135 68 128 68 119C68 112 73 108 78 108C83 108 88 111 90 116C92 111 97 108 102 108C107 108 112 112 112 119C112 128 104 135 90 146Z" fill="#fe7e8d"/>
<g fill="#fff"><circle cx="30" cy="114" r="7"/><circle cx="150" cy="114" r="7"/><circle cx="31" cy="140" r="9"/><circle cx="149" cy="140" r="9"/></g></svg>'''


# ---- white glowing buttons
def sym(kind, r, w):  # the four symbols around 0,0
    k = r * .47
    return {"cross": f'<path d="M{-k} {-k}L{k} {k}M{k} {-k}L{-k} {k}"/>', "circle": f'<circle r="{r * .5}"/>', "square": f'<rect x="{-k}" y="{-k}" width="{2 * k}" height="{2 * k}"/>',
            "triangle": f'<path d="M0 {-r * .58}L{r * .55} {r * .37}H{-r * .55}Z"/>'}[kind]


def button(kind, x, y, r, w):
    return f'<g transform="translate({x} {y})" fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"><circle r="{r}"/>{sym(kind, r, w)}</g>'


def glow(w, h, inner, blur=2.2, alpha=.82):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{blur}"/></filter></defs><style>text{{font-family:PortSans,sans-serif;font-weight:700;text-anchor:middle}}</style><g filter="url(#b)" opacity=".55">{inner}</g><g opacity="{alpha}">{inner}</g></svg>'


def sign(kind):  # the signs along the delivery route, 77x88, with the small "press" lines at the upper left
    return glow(77, 88, button(kind, 43.5, 51, 27, 6.5) + '<g stroke="#fff" stroke-width="5.5" stroke-linecap="round"><path d="M10.5 37.5l-6-2.5M18 23l-5-6.5M31 14.5l-2.2-7.5"/></g>')


# for players who use the touch screen: a tapping hand and the gauge of the round button "faster" (outlines from Phosphor Icons, MIT licence)
TAP = "M228,156v36c0,13.85-1.63,26.52-4.58,35.68a12,12,0,1,1-22.84-7.36c2.14-6.65,3.42-17.24,3.42-28.32V156a8,8,0,0,0-16,0v4a12,12,0,0,1-24,0V140a8,8,0,0,0-16,0v12a12,12,0,0,1-24,0V84a8,8,0,0,0-16,0V192a12,12,0,0,1-22.18,6.34l-18.68-30-.21-.34A8,8,0,0,0,53,175.92L78.27,217.8a12,12,0,0,1-20.56,12.39l-25.31-42-.12-.2A32,32,0,0,1,84,150.83V84a32,32,0,0,1,64,0v25a32,32,0,0,1,36.78,17A32,32,0,0,1,228,156ZM56,96A12,12,0,0,0,68,84a48,48,0,0,1,96,0,12,12,0,0,0,24,0A72,72,0,0,0,44,84,12,12,0,0,0,56,96Z"
GAUGE = "M240,152v24a16,16,0,0,1-16,16H115.93a4,4,0,0,1-3.24-6.35L174.27,101a8.21,8.21,0,0,0-1.37-11.3,8,8,0,0,0-11.37,1.61l-72,99.06A4,4,0,0,1,86.25,192H32a16,16,0,0,1-16-16V153.13c0-1.79,0-3.57.13-5.33a4,4,0,0,1,4-3.8H48a8,8,0,0,0,8-8.53A8.17,8.17,0,0,0,47.73,128H23.92a4,4,0,0,1-3.87-5c12-43.84,49.66-77.13,95.52-82.28a4,4,0,0,1,4.43,4V72a8,8,0,0,0,8.53,8A8.17,8.17,0,0,0,136,71.73V44.67a4,4,0,0,1,4.43-4A112.18,112.18,0,0,1,236.23,123a4,4,0,0,1-3.88,5H208.27a8.17,8.17,0,0,0-8.25,7.47,8,8,0,0,0,8,8.53h27.92a4,4,0,0,1,4,3.86C240,149.23,240,150.61,240,152Z"
def sign_touch(path): return glow(77, 88, f'<path transform="translate(4 12) scale(.285)" d="{path}" fill="#fff"/>')


# ---- icons of the help page, 64x64
def arrows(d, s):
    return "".join(f'<path transform="rotate({a})" d="M0 {-d - s}l{s} {s}h{-2 * s}z" fill="#fff" stroke="none"/>' for a in (0, 90, 180, 270))


def stick(letter):
    return f'<g transform="translate(32 32)"><circle r="19.5" fill="none" stroke="#fff" stroke-width="3"/><circle r="13.5" fill="#fff"/><text y="7" font-size="19" style="fill:#262626">{letter}</text>{arrows(23.6, 4.4)}</g>'


ICONS = {
    "cross": button("cross", 32, 32, 21, 4.2), "circle": button("circle", 32, 32, 21, 4.2), "square": button("square", 32, 32, 21, 4.2), "triangle": button("triangle", 32, 32, 21, 4.2),
    "stickl": stick("L"), "stickr": stick("R"),
    "dpad": '<g transform="translate(32 32)"><path d="M-8.5 -24h17v15.500h15.500v17h-15.500v15.500h-17v-15.500h-15.500v-17h15.500z" fill="none" stroke="#fff" stroke-width="3.4" stroke-linejoin="round"/>' + arrows(12.6, 5) + '</g>',
    "shoulders": '<g fill="none" stroke="#fff" stroke-width="3.2" stroke-linejoin="round"><path d="M4 42V32Q4 21 16 21H29V42Z"/><path d="M60 42V32Q60 21 48 21H35V42Z"/></g><text x="17.500" y="38" font-size="16" style="fill:#fff">L</text><text x="46.500" y="38" font-size="16" style="fill:#fff">R</text>',
    "story": button("square", 16.5, 32, 13, 3) + button("triangle", 47.5, 32, 13, 3),
    "start": '<g fill="none" stroke="#fff" stroke-width="2.800"><rect x="4" y="11" width="56" height="18" rx="9"/><rect x="4" y="35" width="56" height="18" rx="9"/></g><text x="32" y="24" font-size="11.500" style="fill:#fff">START</text><text x="32" y="48" font-size="11.500" style="fill:#fff">SELECT</text>',
}

JOBS = {}  # name: (svg, width, height)
for i, n in enumerate(("console", "console_l", "console_r")): JOBS[n] = (cartoon(i), 360, 360)
for i, n in enumerate(("pink", "pink_down")): JOBS[n] = (pink(i), 180, 209)
for k in ("cross", "circle"): JOBS["sign_" + k] = (sign(k), 77, 88)
JOBS["sign_tap"] = (sign_touch(TAP), 77, 88); JOBS["sign_fast"] = (sign_touch(GAUGE), 77, 88)
for k, s in ICONS.items(): JOBS["help_" + k] = (glow(64, 64, s, 1.6, .9), 64, 64)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "jobs.txt"), "w") as f:
        for n, (s, w, h) in JOBS.items():
            open(os.path.join(out, n + ".svg"), "w").write(s); f.write(f"{n} {w} {h}\n")
    print(len(JOBS), "drawings")
