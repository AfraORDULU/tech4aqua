"""Kapak sayfası (50 x 70 cm). Üstte Alto Rabagão gölü, ortada başlık,
altta veri setinin 522 numunesi: her nokta bir numune, turuncu olanlar uygunsuz."""
import base64, pathlib, random
from PIL import Image, ImageOps

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
W, H = 1417.5, 1984.5

# fotoğraf: filigranın kaldığı alt kısmı kesilir (kaynak dipnotta verilir)
im = ImageOps.exif_transpose(Image.open("/mnt/user-data/uploads/a98587ca-image.jpg")).convert("RGB")
w, h = im.size
im.crop((0, 0, w, int(h * 0.80))).save(D / "kapak_foto.jpg", quality=90)


def dots(n, pos, cols, x0, y0, step=24, r=8.5, seed=3):
    rnd = random.Random(seed)
    idx = set(rnd.sample(range(n), pos))
    s = ""
    for k in range(n):
        x = x0 + (k % cols) * step
        y = y0 + (k // cols) * step
        c = "#f26b4f" if k in idx else "#0aa5b8"
        op = "1" if k in idx else ".55"
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" fill-opacity="{op}"/>'
    return s


rut_cols, inv_cols = 26, 11
rx0, ix0, dy0 = 110, 860, 1330
svg = f'''<svg viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">
<defs><clipPath id="top"><path d="M0 0 H{W} V760 C{W*0.78} 820 {W*0.55} 700 {W*0.33} 760 S{W*0.08} 830 0 790 Z"/></clipPath>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".55"/><stop offset=".35" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="#f7fbfc"/>
<image href="data:image/jpeg;base64,{b64('kapak_foto.jpg')}" x="0" y="0" width="{W}" height="830" preserveAspectRatio="xMidYMid slice" clip-path="url(#top)"/>
<rect width="{W}" height="830" fill="url(#sky)" clip-path="url(#top)"/>
<path d="M0 790 C{W*0.08} 830 {W*0.2} 790 {W*0.33} 760 S{W*0.78} 820 {W} 760" fill="none" stroke="#0aa5b8" stroke-width="8"/>
<path d="M0 812 C{W*0.1} 850 {W*0.22} 812 {W*0.35} 784 S{W*0.8} 842 {W} 784" fill="none" stroke="#f26b4f" stroke-width="4"/>
<text x="90" y="92" font-size="25" font-weight="700" fill="#0e3a52" letter-spacing="1">BİTİRME PROJESİ · 2026–2027 GÜZ</text>
<text x="90" y="128" font-size="22" fill="#0e3a52">İzmir Bakırçay Üniversitesi · Bilgisayar Mühendisliği Bölümü</text>
<text x="90" y="960" font-size="74" font-weight="700" fill="#0e3a52">İçme Suyunda Koliform Riskinin</text>
<text x="90" y="1050" font-size="74" font-weight="700" fill="#0e3a52">Makine Öğrenmesiyle Tahmini</text>
<text x="90" y="1130" font-size="54" font-weight="700" fill="#f26b4f">ve Numune Alma Politikasının Etkisi</text>
<text x="90" y="1215" font-size="25" fill="#3d4e5a">Portekiz'in kuzeyinde üç belediye · 72 dağıtım bölgesi · 2008–2025</text>
<text x="{rx0-8}" y="1290" font-size="50" font-weight="700" fill="#0e3a52">%6,4</text>
<text x="{rx0+125}" y="1290" font-size="25" fill="#3d4e5a">rutin izleme · 390 numune</text>
<text x="{ix0-8}" y="1290" font-size="50" font-weight="700" fill="#f26b4f">%43,2</text>
<text x="{ix0+160}" y="1290" font-size="25" fill="#3d4e5a">soruşturma · 132 numune</text>
{dots(390, 25, rut_cols, rx0, dy0)}
{dots(132, 57, inv_cols, ix0, dy0, seed=5)}
<line x1="{ix0-45}" x2="{ix0-45}" y1="1250" y2="1700" stroke="#c9d6dc" stroke-width="2"/>
<text x="90" y="1755" font-size="24" fill="#3d4e5a">Her nokta bir numune; turuncu olanlar laboratuvarda uygunsuz çıktı. Sorun şüphesiyle alınan soruşturma</text>
<text x="90" y="1789" font-size="24" fill="#3d4e5a">numunelerinde uygunsuzluk yaklaşık 7 kat fazla. Modeller bu farkı da öğreniyor.</text>
<rect x="0" y="{H-140}" width="{W}" height="140" fill="#ffffff"/>
<rect x="0" y="{H-140}" width="{W}" height="5" fill="#0aa5b8"/>
<image href="data:image/png;base64,{b64('logo.png')}" x="90" y="{H-104}" height="64" width="308"/>
<text x="{W-90}" y="{H-86}" font-size="24" font-weight="700" fill="#0e3a52" text-anchor="end">Afra ORDULU · Nilüfer ÖDEN</text>
<text x="{W-90}" y="{H-54}" font-size="21" fill="#3d4e5a" text-anchor="end">Danışman: Doç. Dr. Muhammet Emin ŞAHİN</text>
<text x="{W-90}" y="{H-24}" font-size="15" fill="#6a7884" text-anchor="end">Fotoğraf: Alto Rabagão Barajı, Montalegre · Vitor Oliveira (Portuguese_eyes), CC BY-SA 2.0, Wikimedia Commons</text>
</svg>'''
html = f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Kapak</title><style>
@page {{ size: 500mm 700mm; margin: 0 }} html,body {{ margin:0; width:{W}pt; height:{H}pt; overflow:hidden }}
</style></head><body>{svg}</body></html>'''
(D / "kapak.html").write_text(html)
print("ok")
