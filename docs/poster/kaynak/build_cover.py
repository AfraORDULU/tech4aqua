"""Kapak sayfası (50 x 70 cm): damla biçiminde Chaves fotoğrafı ve modelin kullandığı bilgiler."""
import base64, pathlib
D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()

W, H = 1417.5, 1984.5
# damla: tepe (708, 470), alt yay merkezi (708, 1180), yarıçap 420
cx, top, cy, r = 708.75, 455, 1180, 430
drop = (f"M{cx},{top} C{cx+150},{top+250} {cx+r},{cy-330} {cx+r},{cy} "
        f"A{r},{r} 0 0 1 {cx-r},{cy} C{cx-r},{cy-330} {cx-150},{top+250} {cx},{top}Z")

# (etiket, kısa açıklama, damla üzerindeki nokta, etiketin yeri, renk)
CALLS = [
    ("Serbest klor", "numune anındaki ölçüm", (520, 930), (50, 760), "#0aa5b8"),
    ("Son günlerin hava durumu", "yağış ve sıcaklık", (860, 800), (1000, 640), "#0aa5b8"),
    ("Bölgenin geçmiş sonuçları", "en az 2 gün önceki sonuçlar", (470, 1290), (50, 1150), "#f26b4f"),
    ("Örnekleme sıklığı", "numune türünü ele veriyor", (980, 1240), (1000, 1100), "#f26b4f"),
]


def callouts():
    s = ""
    for t, d, (px, py), (lx, ly), c in CALLS:
        right = lx > cx
        from PIL import ImageFont
        fb = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 29)
        fr = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 21)
        bw, bh = max(fb.getlength(t), fr.getlength(d)) + 120, 92
        if right: lx = W - 50 - bw
        ax = lx if right else lx + bw
        ay = ly + bh / 2
        s += f'<path d="M{px},{py} L{ax + (-30 if right else 30)},{ay} L{ax},{ay}" fill="none" stroke="{c}" stroke-width="3"/>'
        s += f'<circle cx="{px}" cy="{py}" r="13" fill="#fff" stroke="{c}" stroke-width="6"/>'
        s += f'<rect x="{lx}" y="{ly}" width="{bw}" height="{bh}" rx="46" fill="#fff" stroke="{c}" stroke-width="3"/>'
        s += f'<circle cx="{lx+46}" cy="{ay}" r="28" fill="{c}"/>'
        s += (f'<path d="M{lx+46},{ay-16} C{lx+52},{ay-6} {lx+60},{ay+1} {lx+60},{ay+7} A14,14 0 0 1 {lx+32},{ay+7} '
              f'C{lx+32},{ay+1} {lx+40},{ay-6} {lx+46},{ay-16}Z" fill="#fff"/>')
        s += f'<text x="{lx+88}" y="{ay-4}" font-size="29" font-weight="700" fill="#0e3a52">{t}</text>'
        s += f'<text x="{lx+88}" y="{ay+28}" font-size="21" fill="#4a5a66">{d}</text>'
    return s


svg = f'''<svg viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3f5f7"/><stop offset=".55" stop-color="#f4fbfc"/><stop offset="1" stop-color="#fff3ec"/></linearGradient>
<radialGradient id="glow" cx=".85" cy=".12" r=".45"><stop offset="0" stop-color="#ffd9cc" stop-opacity=".8"/><stop offset="1" stop-color="#ffd9cc" stop-opacity="0"/></radialGradient>
<clipPath id="dc"><path d="{drop}"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<g fill="none" stroke="#0aa5b8" stroke-opacity=".16" stroke-width="2.5">
<path d="M0 1650 C250 1610 470 1610 720 1650 S1180 1690 1417 1640"/>
<path d="M0 1690 C250 1650 470 1650 720 1690 S1180 1730 1417 1680"/>
<path d="M0 1730 C250 1690 470 1690 720 1730 S1180 1770 1417 1720"/>
</g>
<text x="{cx}" y="150" font-size="76" font-weight="700" fill="#0e3a52" text-anchor="middle">İçme Suyunda Koliform Riskinin</text>
<text x="{cx}" y="240" font-size="76" font-weight="700" fill="#0e3a52" text-anchor="middle">Makine Öğrenmesiyle Tahmini</text>
<text x="{cx}" y="330" font-size="58" font-weight="700" fill="#f26b4f" text-anchor="middle">ve Numune Alma Politikasının Etkisi</text>
<path d="{drop}" fill="#0aa5b8" transform="translate(16 20)" opacity=".18"/>
<image href="data:image/jpeg;base64,{b64('foto_chaves_full.jpg')}" x="{cx-r-160}" y="{top}" width="{2*r+320}" height="{cy+r-top}" preserveAspectRatio="xMidYMid slice" clip-path="url(#dc)"/>
<path d="{drop}" fill="none" stroke="#fff" stroke-width="10"/>
{callouts()}
<g transform="translate({cx} 1745)">
<rect x="-330" y="-62" width="660" height="124" rx="62" fill="#0aa5b8"/>
<text x="0" y="-8" font-size="34" font-weight="700" fill="#fff" text-anchor="middle">Laboratuvar sonucu gelmeden</text>
<text x="0" y="36" font-size="34" font-weight="700" fill="#fff" text-anchor="middle">uygunsuzluk riski tahmini</text>
</g>
<text x="{cx}" y="1660" font-size="22" fill="#4a5a66" text-anchor="middle">Chaves, Montalegre ve Boticas (Portekiz) · 522 numune · 72 dağıtım bölgesi · 2008–2025</text>
<rect x="0" y="{H-150}" width="{W}" height="150" fill="#ffffff"/>
<rect x="0" y="{H-150}" width="{W}" height="6" fill="#f26b4f"/>
<image href="data:image/png;base64,{b64('logo.png')}" x="60" y="{H-110}" height="70" width="337"/>
<text x="{W-60}" y="{H-92}" font-size="21" fill="#0aa5b8" font-weight="700" text-anchor="end">Afra ORDULU · Nilüfer ÖDEN</text>
<text x="{W-60}" y="{H-60}" font-size="21" fill="#4a5a66" text-anchor="end">Danışman: Doç. Dr. Muhammet Emin ŞAHİN</text>
<text x="{W-60}" y="{H-30}" font-size="16" fill="#6a7884" text-anchor="end">Fotoğraf: Tâmega Nehri, Chaves · Vitor Oliveira, CC BY-SA 2.0, Wikimedia Commons</text>
</svg>'''
html = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Kapak</title><style>
@page {{ size: 500mm 700mm; margin: 0 }} html,body {{ margin:0; width:{W}pt; height:{H}pt; overflow:hidden }}
</style></head><body>{svg}</body></html>'''
(D / "kapak.html").write_text(html)
print("ok")
