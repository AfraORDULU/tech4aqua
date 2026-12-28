"""Kapak 3: akan su (baraj gölü) bandından bir damla kopar, büyür; büyük damlanın
içinde suyun ölçülen bileşenleri, yanında veri setindeki parametreler."""
import base64, pathlib, math, random
from PIL import Image, ImageOps, ImageEnhance

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
W, H = 1417.5, 1984.5
FOOT = 150

src = ImageOps.exif_transpose(Image.open("/mnt/user-data/uploads/a98587ca-image.jpg")).convert("RGB")
w, h = src.size
src.crop((0, int(h * .02), w, int(h * .78))).save(D / "k3_band.jpg", quality=90)          # göl bandı
zoom = src.crop((int(w * .60), int(h * .565), int(w * .93), int(h * .70)))                   # damla içi: yakın su
ImageEnhance.Brightness(zoom).enhance(1.15).save(D / "k3_zoom.jpg", quality=90)

C_N, C_T, C_O = "#0e3a52", "#0aa5b8", "#f26b4f"
C_W, C_L = "#ffffff", "#9eeaf3"


def drop_path(cx, top, cy, r):
    return (f"M{cx},{top} C{cx+r*0.36},{top+(cy-top)*0.36} {cx+r},{cy-r*0.78} {cx+r},{cy} "
            f"A{r},{r} 0 0 1 {cx-r},{cy} C{cx-r},{cy-r*0.78} {cx-r*0.36},{top+(cy-top)*0.36} {cx},{top}Z")


# büyük damla
BX, BTOP, BCY, BR = 500, 935, 1370, 285
big = drop_path(BX, BTOP, BCY, BR)

# damlanın içindeki temsili parçacıklar (bakteri çubukları ve küçük daireler)
rnd = random.Random(4)
parts = ""
for _ in range(46):
    a = rnd.uniform(0, 2 * math.pi); rr = BR * 0.82 * math.sqrt(rnd.random())
    x = BX + rr * math.cos(a); y = BCY - 40 + rr * math.sin(a) * 0.95
    kind = rnd.random()
    if kind < .28:
        ang = rnd.uniform(0, 180)
        parts += f'<rect x="{x-11:.1f}" y="{y-4.5:.1f}" width="22" height="9" rx="4.5" fill="{C_O}" fill-opacity=".9" transform="rotate({ang:.0f} {x:.1f} {y:.1f})"/>'
    elif kind < .62:
        parts += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(4,8):.1f}" fill="#ffffff" fill-opacity=".85"/>'
    else:
        parts += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(3,6):.1f}" fill="{C_T}" fill-opacity=".9" stroke="#fff" stroke-width="1.2"/>'

# veri setindeki parametreler (ölçüm sayıları ham veriden)
PARAMS = [
    ("Koliform bakteri", "548 ölçüm · tahmin edilen", "#ffb39f", True),
    ("Serbest klor", "1482 ölçüm · modelin girdisi", C_L, True),
    ("E. coli", "428 ölçüm", C_W, False),
    ("pH", "188 ölçüm", C_W, False),
    ("Mangan", "186 ölçüm", C_W, False),
    ("Demir", "165 ölçüm", C_W, False),
    ("Bulanıklık", "156 ölçüm", C_W, False),
    ("İletkenlik", "132 ölçüm", C_W, False),
]
LX, LY0, LSTEP = 960, 1370 - 3.5 * 80, 80


def labels():
    s = ""
    for i, (t, d, c, hl) in enumerate(PARAMS):
        y = LY0 + i * LSTEP
        # damla kenarındaki bağlantı noktası
        ang = math.radians(-62 + i * 16)
        ex = BX + BR * math.cos(ang) * 0.98
        ey = BCY + BR * math.sin(ang) * 0.98 - 20
        s += f'<path d="M{ex:.1f},{ey:.1f} C{ex+120:.1f},{ey:.1f} {LX-120},{y} {LX-14},{y}" fill="none" stroke="{c}" stroke-opacity="{1 if hl else .45}" stroke-width="{3 if hl else 2}"/>'
        s += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="{c}"/>'
        s += f'<circle cx="{LX}" cy="{y}" r="{11 if hl else 8}" fill="{c}"/>'
        s += f'<text x="{LX+26}" y="{y+2}" font-size="{33 if hl else 28}" font-weight="700" fill="#ffffff">{t}</text>'
        s += f'<text x="{LX+26}" y="{y+30}" font-size="20" fill="{c if hl else "#d5f2f6"}">{d}</text>'
    return s


# kopup büyüyen damlalar: göl bandının alt kenarından büyük damlaya
fall_svg = (f'<path d="M{BX-34},826 C{BX-30},846 {BX-6},880 {BX},{BTOP+18} C{BX+6},880 {BX+30},846 {BX+34},826 Z" fill="#1d5f8a" fill-opacity=".9"/>'
            f'<path d="M{BX-34},826 C{BX-30},846 {BX-6},880 {BX},{BTOP+18} C{BX+6},880 {BX+30},846 {BX+34},826 Z" fill="none" stroke="{C_T}" stroke-width="3"/>')

svg = f'''<svg viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" xmlns="http://www.w3.org/2000/svg" font-family="Inter, Liberation Sans">
<defs>
<clipPath id="band"><path d="M0 395 C{W*.25} 360 {W*.5} 420 {W*.75} 385 S{W*.95} 370 {W} 390 V820 C{W*.8} 860 {W*.55} 790 {W*.3} 840 C{W*.18} 862 {W*.08} 850 0 832 Z"/></clipPath>
<clipPath id="bd"><path d="{big}"/></clipPath>
<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d7f1f4"/><stop offset=".4" stop-color="#bfe8ee"/></linearGradient>
<linearGradient id="deep" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#11a2b5"/><stop offset=".55" stop-color="#0b7f98"/><stop offset="1" stop-color="#0a6a8a"/></linearGradient>
<radialGradient id="gl" cx=".38" cy=".62" r=".7"><stop offset="0" stop-color="#ffffff" stop-opacity=".35"/><stop offset="1" stop-color="#0e3a52" stop-opacity=".25"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#pg)"/>
<path d="M0 760 V{H} H{W} V760 Z" fill="url(#deep)"/>
<g fill="none" stroke="#ffffff" stroke-opacity=".10" stroke-width="2">{"".join(f'<path d="M0 {950+k*70} C{W*.25} {920+k*70} {W*.5} {990+k*70} {W*.75} {950+k*70} S{W*.95} {930+k*70} {W} {955+k*70}"/>' for k in range(13))}</g>
<text x="90" y="150" font-size="76" font-weight="800" font-family="Montserrat" fill="{C_N}">İçme Suyunda Koliform Riskinin</text>
<text x="90" y="240" font-size="76" font-weight="800" font-family="Montserrat" fill="{C_N}">Makine Öğrenmesiyle Tahmini</text>
<text x="90" y="320" font-size="52" font-weight="800" font-family="Montserrat" fill="{C_O}">ve Numune Alma Politikasının Etkisi</text>
{fall_svg}
<image href="data:image/jpeg;base64,{b64('k3_band.jpg')}" x="0" y="340" width="{W}" height="540" preserveAspectRatio="xMidYMid slice" clip-path="url(#band)"/>
<path d="M0 832 C{W*.08} 850 {W*.18} 862 {W*.3} 840 C{W*.55} 790 {W*.8} 860 {W} 820" fill="none" stroke="{C_T}" stroke-width="7"/>
<path d="{big}" fill="#06485e" transform="translate(16 20)" opacity=".35"/>
<image href="data:image/jpeg;base64,{b64('k3_zoom.jpg')}" x="{BX-BR}" y="{BTOP}" width="{2*BR}" height="{BCY+BR-BTOP}" preserveAspectRatio="xMidYMid slice" clip-path="url(#bd)"/>
<path d="{big}" fill="url(#gl)"/>
<g clip-path="url(#bd)">{parts}</g>
<path d="{big}" fill="none" stroke="#ffffff" stroke-width="9"/>
<path d="M{BX-BR*0.55},{BCY-BR*0.35} C{BX-BR*0.62},{BCY-BR*0.05} {BX-BR*0.55},{BCY+BR*0.2} {BX-BR*0.4},{BCY+BR*0.38}" fill="none" stroke="#ffffff" stroke-opacity=".55" stroke-width="12" stroke-linecap="round"/>
{labels()}
<text x="{LX}" y="{LY0 + len(PARAMS)*LSTEP - 14}" font-size="21" fill="#d5f2f6">Veri setinde 75 farklı parametre ölçülmüş.</text>
<text x="{LX}" y="{LY0 + len(PARAMS)*LSTEP + 12}" font-size="21" fill="#d5f2f6">Damla içindeki parçacıklar temsilidir.</text>
<text x="90" y="{H-FOOT-40}" font-size="26" fill="#ffffff"><tspan font-weight="700">522 numune · 72 dağıtım bölgesi · 2008–2025</tspan> · Chaves, Montalegre ve Boticas, Portekiz</text>
<rect x="0" y="{H-FOOT}" width="{W}" height="{FOOT}" fill="#ffffff"/>
<rect x="0" y="{H-FOOT}" width="{W}" height="6" fill="{C_O}"/>
<image href="data:image/png;base64,{b64('logo.png')}" x="90" y="{H-112}" height="66" width="317"/>
<text x="{W-90}" y="{H-96}" font-size="25" font-weight="700" fill="{C_N}" text-anchor="end">Afra ORDULU · Nilüfer ÖDEN</text>
<text x="{W-90}" y="{H-64}" font-size="22" fill="#3d4e5a" text-anchor="end">Danışman: Doç. Dr. Muhammet Emin ŞAHİN</text>
<text x="{W-90}" y="{H-34}" font-size="17" fill="#3d4e5a" text-anchor="end">Bilgisayar Mühendisliği Bölümü · BIL 4102 Bitirme Projesi · 29 Aralık 2026</text>
<text x="{W-90}" y="{H-12}" font-size="13" fill="#6a7884" text-anchor="end">Fotoğraf: Alto Rabagão Barajı, Montalegre · Vitor Oliveira (Portuguese_eyes), CC BY-SA 2.0, Wikimedia Commons</text>
</svg>'''
html = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Kapak</title><style>
@page {{ size: 500mm 700mm; margin: 0 }} html,body {{ margin:0; width:{W}pt; height:{H}pt; overflow:hidden }}
</style></head><body>{svg}</body></html>'''
(D / "kapak_3.html").write_text(html)
print("ok")
