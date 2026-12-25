"""Draws the pages of the LiveArea manual (sce_sys/manual/001.png ...) in the look of the LiveArea pictures.

    pip install pillow numpy imagequant        (and node with playwright for the browser that draws the pages)
    python make_manual.py

Logo and hearts are cut out of art/livearea_sheet.png, the button symbols are those of the help page inside the game
(../art/vector.py), the letters are the port's own fonts. The console wants 960x544, 8-bit PNG with a palette."""
import base64, io, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "art")]
from PIL import Image
import make_livearea, vector

PINK, SOFT, WHITE = "#ff4fa3", "#ffb3d6", "#fff7fb"


def data(im):
    b = io.BytesIO(); im.save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def icon(name, size=44):
    return f'<svg class="i" viewBox="0 0 64 64" width="{size}" height="{size}">{vector.ICONS[name]}</svg>'


vector.ICONS.update({
    "l": '<path d="M12 45V31Q12 17 27 17H52V45Z" fill="none" stroke="#fff" stroke-width="3.6" stroke-linejoin="round"/><text x="33" y="40" font-size="22" style="fill:#fff">L</text>',
    "r": '<path d="M52 45V31Q52 17 37 17H12V45Z" fill="none" stroke="#fff" stroke-width="3.6" stroke-linejoin="round"/><text x="31" y="40" font-size="22" style="fill:#fff">R</text>',
    "touch": '<g fill="none" stroke="#fff" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"><path d="M25 58C18 50 13 43 10.500 38.500C8.500 34 14 31 17.500 35L23 41V17.500C23 11.500 31.500 11.500 31.500 17.500V32L45 34.500C50 35.500 52 38.500 51.500 43L49.500 58"/><path d="M15.500 21A12.500 12.500 0 1 1 39 21" opacity=".75"/></g>',
    "heart": f'<path d="M32 52C16 39 8 31 8 21.500C8 14 14 9.500 20 9.500C25.500 9.500 30 13 32 18C34 13 38.500 9.500 44 9.500C50 9.500 56 14 56 21.500C56 31 48 39 32 52Z" fill="{PINK}"/><path d="M31 18L27 27L35 32L30 44" fill="none" stroke="#3a0a22" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>',
    "pad_start": '<rect x="3" y="20" width="58" height="24" rx="12" fill="none" stroke="#fff" stroke-width="3"/><text x="32" y="37" font-size="14.500" style="fill:#fff">START</text>',
    "pad_select": '<rect x="1.500" y="20" width="61" height="24" rx="12" fill="none" stroke="#fff" stroke-width="3"/><text x="32" y="37" font-size="13.500" style="fill:#fff">SELECT</text>',
})


def console():  # a dark console with glowing pink lines
    body = "M268 372H832C965 372 1052 462 1052 590S965 808 832 808H268C135 808 48 718 48 590S135 372 268 372Z"
    sh = "M46 566C22 392 108 268 268 262H398Q424 262 424 290V430H150Z"
    lines = f'<g fill="#2b0a1b" stroke="{PINK}" stroke-width="9" stroke-linejoin="round"><path d="{sh}" fill="#7a1748"/><path d="{sh}" transform="translate(1100 0) scale(-1 1)" fill="#7a1748"/><path d="{body}"/></g>'
    keys = f'''<g stroke="{SOFT}" stroke-width="6" stroke-linejoin="round" fill="#4a1230"><path d="M127 500h38v38h38v38h-38v38h-38v-38h-38v-38h38z"/><circle cx="146" cy="688" r="37"/><circle cx="954" cy="688" r="37"/></g><circle cx="146" cy="686" r="21" fill="{SOFT}"/><circle cx="954" cy="686" r="21" fill="{SOFT}"/>
<g fill="none" stroke="{WHITE}" stroke-width="5">{"".join(f'<g transform="translate({x} {y})"><circle r="24" fill="#4a1230"/>{vector.sym(k, 24, 5)}</g>' for k, x, y in (("triangle", 954, 509), ("cross", 954, 605), ("square", 906, 557), ("circle", 1002, 557)))}</g>
<g fill="{SOFT}"><rect x="884" y="744" width="30" height="13" rx="6.500"/><rect x="926" y="735" width="30" height="13" rx="6.500"/></g>'''
    screen = f'''<rect x="240" y="402" width="620" height="372" rx="20" fill="#12040b" stroke="{PINK}" stroke-width="5"/>
<path d="M550 700C470 634 428 592 428 543C428 505 458 482 489 482C517 482 540 500 550 525C560 500 583 482 611 482C642 482 672 505 672 543C672 592 630 634 550 700Z" fill="url(#h)" stroke="{SOFT}" stroke-width="5"/><path d="M546 524L522 572L572 600L540 668" fill="none" stroke="#2b0a1b" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>'''
    txt = f'<text x="236" y="342" font-size="74" style="fill:{WHITE}">L</text><text x="864" y="342" font-size="74" style="fill:{WHITE}">R</text>'
    return f'''<svg viewBox="10 230 1080 610" width="372" height="210" style="overflow:visible"><defs><linearGradient id="h" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff86c4"/><stop offset="1" stop-color="#d3136f"/></linearGradient><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter></defs><g filter="url(#g)" opacity=".55">{lines}</g>{lines}{screen}{keys}{txt}</svg>'''


def page(title, inner, n, of):
    sheet = make_livearea.SHEET.crop((9, 9, 831, 475)).resize((960, 544), Image.LANCZOS)
    logo, hearts = data(sheet.crop((22, 10, 452, 172))), data(sheet.crop((0, 380, 215, 544)))
    font = "".join(f"@font-face{{font-family:Port;font-weight:{w};src:url(data:font/ttf;base64,{base64.b64encode(open(os.path.join(HERE, '..', 'fonts', f), 'rb').read()).decode()})}}" for w, f in ((400, "PortSans-Regular.ttf"), (700, "PortSans-Bold.ttf")))
    return f'''<!doctype html><meta charset="utf-8"><style>{font}
*{{box-sizing:border-box}}html,body{{margin:0;width:960px;height:544px;overflow:hidden}}
body{{font:400 20px/1.28 Port;color:{WHITE};background:radial-gradient(ellipse 210px 330px at -30px 190px,#c51d69 0,#7d1245 38%,transparent 100%),radial-gradient(ellipse 300px 200px at 1010px 590px,#8d1450 0,transparent 100%),linear-gradient(100deg,#3a0a20,#23060f 45%,#1c040d)}}
body:before{{content:"";position:absolute;inset:0;background:radial-gradient(circle,rgba(255,120,180,.16) 1px,transparent 1.500px) 0 0/7px 7px}}
.a{{position:absolute;mix-blend-mode:lighten}}.logo{{left:16px;top:8px;width:270px;-webkit-mask:linear-gradient(to right,transparent,#000 5%,#000 96%,transparent),linear-gradient(to top,transparent,#000 6%,#000 97%,transparent);-webkit-mask-composite:source-in}}.hearts{{left:0;bottom:0;-webkit-mask:linear-gradient(to right,#000 72%,transparent),linear-gradient(to top,#000 70%,transparent);-webkit-mask-composite:source-in}}
h1{{position:absolute;left:300px;right:36px;top:24px;margin:0;font:700 38px/1.2 Port;display:flex;align-items:center;gap:18px;justify-content:center}}h1:before,h1:after{{content:"";height:3px;flex:1;border-radius:2px;background:linear-gradient(90deg,transparent,{PINK})}}h1:after{{transform:scaleX(-1)}}
.r{{display:flex;align-items:center;gap:12px}}.i{{flex:none;filter:drop-shadow(0 0 4px rgba(255,120,190,.75))}}.i text,svg text{{font-family:Port;font-weight:700;text-anchor:middle}}b{{color:{SOFT}}}
.c{{background:rgba(24,4,14,.84);border:1.500px solid rgba(255,95,165,.55);border-radius:14px;padding:12px 18px}}.c h2{{margin:0 0 6px;font:700 23px/1.2 Port;color:{SOFT}}}
.n{{position:absolute;right:26px;bottom:12px;font-size:16px;color:{SOFT};opacity:.8}}</style><body><img class="a hearts" src="{hearts}"><img class="a logo" src="{logo}"><h1><span>{title}</span></h1>{inner}<div class="n">{n} / {of}</div>'''


def row(i, t, size=44):
    return f'<div class="r">{"".join(icon(k, size) for k in i.split())}<div>{t}</div></div>'


def controls():
    left = row("shoulders", "Zoom out and in,<br>scroll through lists") + row("dpad", "Jump from button<br>to button") + row("stickl", "Move the pointer") + row("pad_select", "Help")
    right = row("triangle", "Next line in stories") + row("circle", "Go back, close a window") + row("cross", "Select") + row("square", "Skip a story") + row("stickr", "Camera and lists") + row("pad_start", "Settings")
    return f'''<div style="position:absolute;left:34px;top:122px;width:250px;height:290px;display:flex;flex-direction:column;justify-content:space-between">{left}</div>
<div style="position:absolute;left:290px;top:152px">{console()}</div>
<div style="position:absolute;left:688px;top:112px;width:262px;height:308px;display:flex;flex-direction:column;justify-content:space-between">{right}</div>
<div class="c r" style="position:absolute;left:190px;right:34px;top:442px;padding:6px 20px;gap:16px">{icon("touch", 50)}<div><b>Touch:</b> tap to select, drag to move the camera, pinch to zoom. The pointer hides until you use a stick or a button again.</div></div>
<div style="position:absolute;left:210px;bottom:12px;font-size:16px;color:{SOFT};opacity:.9">On consoles that confirm with ○, the buttons ✕ and ○ change places.</div>'''.replace("○,", inline("circle") + ",").replace("✕ and ○", inline("cross") + " and " + inline("circle"))


def inline(k):
    return icon(k, 21).replace('class="i"', 'class="i" style="vertical-align:-5px"')


def games():
    def card(t, *rows): return f'<div class="c"><h2>{t}</h2><div style="display:flex;flex-direction:column;gap:4px">{"".join(rows)}</div></div>'
    return '<div style="position:absolute;left:34px;right:34px;top:112px;bottom:40px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:14px">' + \
        card("Delivery", row("cross", "Jump", 38), row("circle", "Speed up", 38), row("triangle", "Dash", 38)) + \
        card("Space battle", row("stickl dpad", "Fly", 38), row("cross", "Shoot; hold it to keep shooting", 38)) + \
        card("Left and right in turn", row("l r", "Press the side that the picture shows", 38), f'<div style="padding:4px 0 0 2px">{inline("cross")} and {inline("circle")} do the same, and so does tapping the left or right half of the screen.</div>') + \
        card("Everything else", row("dpad", "When arrows are shown", 38), row("l r", "In place of the mouse wheel", 38), row("touch", "Tap or stroke what you want to touch", 38)) + '</div>'


def tips():
    t = ["<b>Save</b> with the SAVE app on the phone. PC saves can't be used.", "<b>START</b> opens the settings, among them the <b>Pointer Speed</b>, 1 to 5.",
         "<b>SELECT</b> opens the game's help, " + inline("l") + " and " + inline("r") + " turn its pages.", inline("square") + " skips ahead in a story, " + inline("triangle") + " or a tap shows the next line.",
         "Your saves are in <b>ux0:data/ntraholic/save</b>. Copy them as a backup.", "Something went wrong? <b>log.txt</b> in ux0:data/ntraholic tells what happened."]
    return '<div style="position:absolute;left:78px;right:60px;top:116px;height:334px;display:flex;flex-direction:column;justify-content:space-between">' + "".join(f'<div class="r" style="gap:16px">{icon("heart", 34)}<div style="font-size:21px">{x}</div></div>' for x in t) + \
        f'</div><div style="position:absolute;left:230px;right:110px;bottom:14px;font-size:16px;line-height:1.3;color:{SOFT}">Unofficial fan port, for adults only. It needs the data of your own copy of the game and is not connected to the makers of the game or to Sony.</div>'


PAGES = [("Controls", controls), ("Minigames", games), ("Good to know", tips)]
JS = """const{chromium}=require('playwright'),fs=require('fs');(async()=>{const d=process.argv[2],b=await chromium.launch(),p=await b.newPage({viewport:{width:960,height:544}});
for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.html'))){await p.goto('file://'+d+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:d+'/'+f.replace('.html','.png')})}await b.close()})()"""


def main():
    with tempfile.TemporaryDirectory() as d:
        for i, (t, f) in enumerate(PAGES, 1): open(os.path.join(d, f"{i:03}.html"), "w", encoding="utf8").write(page(t, f(), i, len(PAGES)))
        subprocess.run(["node", "-", d], input=JS, text=True, check=True)
        for i in range(1, len(PAGES) + 1): make_livearea.save(Image.open(os.path.join(d, f"{i:03}.png")).convert("RGB"), f"manual/{i:03}.png", 256 << 10)


if __name__ == "__main__":
    main()
