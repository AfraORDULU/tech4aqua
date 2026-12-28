"""İki kapak seçeneği (50 x 70 cm).
1: Chaves fotoğrafı tam sayfa, başlık koyu gökyüzünün üzerinde.
2: 522 numuneden oluşan büyük bir su damlası (her nokta bir numune)."""
import base64, pathlib, random
from PIL import Image, ImageOps
import matplotlib.path as mpath

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
W, H = 1417.5, 1984.5
FOOT = 150

ImageOps.exif_transpose(Image.open("/mnt/user-data/uploads/489b99eb-image.jpg")).convert("RGB").save(D / "kapak_chaves.jpg", quality=92)


def page(svg, name):
    html = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Kapak</title><style>
@page {{ size: 500mm 700mm; margin: 0 }} html,body {{ margin:0; width:{W}pt; height:{H}pt; overflow:hidden }}
</style></head><body>{svg}</body></html>'''
    (D / f"{name}.html").write_text(html)


def footer(light=True):
    return f'''<rect x="0" y="{H-FOOT}" width="{W}" height="{FOOT}" fill="#ffffff"/>
<rect x="0" y="{H-FOOT}" width="{W}" height="6" fill="#f26b4f"/>
<image href="data:image/png;base64,{b64('logo.png')}" x="90" y="{H-112}" height="66" width="317"/>
<text x="{W-90}" y="{H-94}" font-size="25" font-weight="700" fill="#0e3a52" text-anchor="end">Afra ORDULU · Nilüfer ÖDEN</text>
<text x="{W-90}" y="{H-60}" font-size="22" fill="#3d4e5a" text-anchor="end">Danışman: Doç. Dr. Muhammet Emin ŞAHİN</text>
<text x="{W-90}" y="{H-28}" font-size="18" fill="#3d4e5a" text-anchor="end">Bilgisayar Mühendisliği Bölümü · BIL 4102 Bitirme Projesi · 29 Aralık 2026</text>'''


# ---------------------------------------------------------------- seçenek 1
svg1 = f'''<svg viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#071c2b" stop-opacity=".75"/><stop offset=".46" stop-color="#071c2b" stop-opacity="0"/>
<stop offset=".72" stop-color="#071c2b" stop-opacity="0"/><stop offset="1" stop-color="#071c2b" stop-opacity=".65"/></linearGradient></defs>
<image href="data:image/jpeg;base64,{b64('kapak_chaves.jpg')}" x="0" y="0" width="{W}" height="{H-FOOT}" preserveAspectRatio="xMidYMid slice"/>
<rect width="{W}" height="{H-FOOT}" fill="url(#g)"/>
<rect x="90" y="110" width="90" height="8" fill="#f26b4f"/>
<text x="90" y="210" font-size="84" font-weight="700" fill="#ffffff">İçme Suyunda</text>
<text x="90" y="305" font-size="84" font-weight="700" fill="#ffffff">Koliform Riskinin</text>
<text x="90" y="400" font-size="84" font-weight="700" fill="#ffffff">Makine Öğrenmesiyle Tahmini</text>
<text x="90" y="480" font-size="52" font-weight="700" fill="#ffb199">ve Numune Alma Politikasının Etkisi</text>
<g font-size="26" fill="#ffffff">
<text x="90" y="{H-FOOT-150}" font-size="70" font-weight="700">522</text><text x="90" y="{H-FOOT-112}">numune</text>
<text x="360" y="{H-FOOT-150}" font-size="70" font-weight="700">72</text><text x="360" y="{H-FOOT-112}">dağıtım bölgesi</text>
<text x="660" y="{H-FOOT-150}" font-size="70" font-weight="700">3</text><text x="660" y="{H-FOOT-112}">belediye, kuzey Portekiz</text>
<text x="1010" y="{H-FOOT-150}" font-size="70" font-weight="700">18</text><text x="1010" y="{H-FOOT-112}">yıl (2008–2025)</text>
</g>
<text x="{W-90}" y="{H-FOOT-30}" font-size="16" fill="#ffffff" fill-opacity=".85" text-anchor="end">Tâmega Nehri, Chaves · Fotoğraf: Vitor Oliveira (Portuguese_eyes), CC BY-SA 2.0, Wikimedia Commons</text>
{footer()}
</svg>'''
page(svg1, "kapak_1")

# ---------------------------------------------------------------- seçenek 2
cx, top, cy, r = 708.75, 560, 1290, 400
pts = [(cx, top)]
def cubic(p0, p1, p2, p3, n=40):
    out = []
    for i in range(1, n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out
import math
pts += cubic((cx, top), (cx+140, top+260), (cx+r, cy-330), (cx+r, cy))
pts += [(cx + r*math.cos(a), cy + r*math.sin(a)) for a in [i*math.pi/60 for i in range(1, 61)]]
pts += cubic((cx-r, cy), (cx-r, cy-330), (cx-140, top+260), (cx, top))
poly = mpath.Path(pts)
drop_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"

def grid(step):
    out = []
    yy = top + step * 0.9
    row = 0
    while yy < cy + r:
        off = (row % 2) * step / 2
        xx = cx - r
        while xx < cx + r:
            if poly.contains_point((xx + off, yy), radius=-step * 0.6):
                out.append((xx + off, yy))
            xx += step
        yy += step * 0.87; row += 1
    return out
step = 30.0
while len(grid(step + 0.2)) >= 522:
    step += 0.2
cand = grid(step)
# 522 nokta: aday fazlaysa merkeze en uzak olanlar atılır
cand.sort(key=lambda p: (p[0] - cx) ** 2 + ((p[1] - cy) * 0.8) ** 2)
sel = cand[:522]
rnd = random.Random(11)
bad = set(rnd.sample(range(len(sel)), 82))
dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{step*0.36:.1f}" fill="{"#f26b4f" if i in bad else "#0aa5b8"}" fill-opacity="{1 if i in bad else .85}"/>' for i, (x, y) in enumerate(sel))
print("aday", len(cand), "seçilen", len(sel))

svg2 = f'''<svg viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">
<rect width="{W}" height="{H}" fill="#f4f9fa"/>
<circle cx="{W-120}" cy="140" r="380" fill="#dff2f4"/>
<circle cx="80" cy="{H-420}" r="300" fill="#fde9e2"/>
<text x="90" y="170" font-size="80" font-weight="700" fill="#0e3a52">İçme Suyunda Koliform Riskinin</text>
<text x="90" y="262" font-size="80" font-weight="700" fill="#0e3a52">Makine Öğrenmesiyle Tahmini</text>
<text x="90" y="345" font-size="54" font-weight="700" fill="#f26b4f">ve Numune Alma Politikasının Etkisi</text>
<rect x="90" y="385" width="110" height="7" fill="#0aa5b8"/>
<path d="{drop_d}" fill="#ffffff" stroke="#cfe6ea" stroke-width="3"/>
{dots}
<g transform="translate(1140 760)">
<circle cx="0" cy="0" r="12" fill="#0aa5b8"/><text x="24" y="9" font-size="26" fill="#0e3a52">uygun numune</text>
<circle cx="0" cy="48" r="12" fill="#f26b4f"/><text x="24" y="57" font-size="26" fill="#0e3a52">uygunsuz numune</text>
</g>
<text x="{cx}" y="{cy+r+80}" font-size="30" fill="#0e3a52" text-anchor="middle"><tspan font-weight="700">522 numune, 82 uygunsuz.</tspan> Her nokta, Portekiz'in kuzeyindeki 72 dağıtım</text>
<text x="{cx}" y="{cy+r+120}" font-size="30" fill="#0e3a52" text-anchor="middle">bölgesinden alınmış bir içme suyu numunesi (2008–2025).</text>
{footer()}
</svg>'''
page(svg2, "kapak_2")
print("ok")
