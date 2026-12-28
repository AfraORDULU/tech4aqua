"""Afiş H: ilk afişin lacivert-turuncu kimliği, köşe fotoğrafları, renkli sonuç bandı (50 x 70 cm)."""
import base64, pathlib

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
NAVY, NAVY2, TEAL, ORANGE, AQUA = "#0c2a40", "#12415c", "#0b96a8", "#f05a3c", "#8fd6dc"
MAP = (D / "map.svg").read_text().replace("Liberation Sans", "IT").replace("#0b96a8", TEAL).replace("#dfe6ea", "#d5e2e8")
f2 = lambda v: f"{v:.2f}".replace(".", ",")

BARS = [("Yalnız klor", .28, .27, ".72", "-"), ("Lojistik regresyon", .55, .34, ".86", ".27"), ("LightGBM", .60, .26, ".87", ".10"),
        ("LightGBM + Platt", .60, .27, ".87", ".04"), ("XGBoost", .60, .26, ".87", ".10"), ("TabPFN", .59, .34, ".88", ".03")]
c = lambda s: s.replace(".", "0,") if s != "-" else "-"


def bar_chart():
    W, H, L, B, T = 820, 196, 30, 28, 18
    ph = H - B - T
    y = lambda v: T + ph * (1 - v / 0.66)
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" style="aspect-ratio:{W}/{H}" xmlns="http://www.w3.org/2000/svg" font-family="IT">'
    for v in (0, .2, .4, .6):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e1e8ec"/>'
        g += f'<text x="{L-7}" y="{y(v)+4:.1f}" font-size="12" fill="#66727e" text-anchor="end">{f"{v:.1f}".replace(".", ",")}</text>'
    for v, col in ((.16, NAVY), (.06, ORANGE)):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{col}" stroke-width="1.5" stroke-dasharray="6 5" opacity=".6"/>'
    gw = (W - L) / len(BARS); bw = gw * .36
    for i, (name, a, r, roc, ece) in enumerate(BARS):
        x = L + gw * i + gw / 2
        for j, (v, col) in enumerate(((a, NAVY), (r, ORANGE))):
            bx = x - bw - 2 + j * (bw + 4)
            g += f'<path d="M{bx:.1f},{y(0):.1f} V{y(v)+5:.1f} q0,-5 5,-5 h{bw-10:.1f} q5,0 5,5 V{y(0):.1f}Z" fill="{col}"/>'
            g += f'<text x="{bx+bw/2:.1f}" y="{y(v)-7:.1f}" font-size="15" font-weight="700" fill="#15232f" text-anchor="middle">{f2(v)}</text>'
        g += f'<text x="{x:.1f}" y="{y(0)+19:.1f}" font-size="14" font-weight="700" fill="#15232f" text-anchor="middle">{name}</text>'
    return g + "</svg>"


def yearly_chart():
    Y = [(2015,.25,.686,.655),(2016,.04,None,None),(2017,.314,.917,.708),(2018,.2,.942,.88),(2019,.172,None,None),(2020,.333,.971,.816),
         (2021,.077,.75,.854),(2022,.172,1.0,.679),(2023,.077,1.0,.98),(2024,.636,.439,.747),(2025,1.0,.757,.986)]
    W, H, L, B, T = 480, 184, 34, 22, 10
    ph = H - B - T; y = lambda v: T + ph * (1 - v); gw = (W - L) / len(Y); X = lambda i: L + gw * i + gw / 2
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" style="aspect-ratio:{W}/{H}" xmlns="http://www.w3.org/2000/svg" font-family="IT">'
    for v in (0, .25, .5, .75, 1):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e1e8ec"/>'
        g += f'<text x="{L-6}" y="{y(v)+4:.1f}" font-size="11" fill="#66727e" text-anchor="end">{f"{v:.2f}".replace(".", ",")}</text>'
    for i, (yr, sh, a, k) in enumerate(Y):
        g += f'<rect x="{X(i)-gw*.34:.1f}" y="{y(sh):.1f}" width="{gw*.68:.1f}" height="{y(0)-y(sh):.1f}" rx="2" fill="{AQUA}" opacity=".6"/>'
        g += f'<text x="{X(i):.1f}" y="{H-6}" font-size="11" fill="#15232f" text-anchor="middle">{yr}</text>'
    for idx, col in ((2, NAVY), (3, ORANGE)):
        for i in range(len(Y) - 1):
            if Y[i][idx] is not None and Y[i+1][idx] is not None:
                g += f'<line x1="{X(i):.1f}" y1="{y(Y[i][idx]):.1f}" x2="{X(i+1):.1f}" y2="{y(Y[i+1][idx]):.1f}" stroke="{col}" stroke-width="2.6"/>'
        for i, row in enumerate(Y):
            if row[idx] is not None:
                g += f'<circle cx="{X(i):.1f}" cy="{y(row[idx]):.1f}" r="4.4" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
    g += f'<text x="{X(9)-9:.1f}" y="{y(.439)+5:.1f}" font-size="12" font-weight="700" fill="{NAVY}" text-anchor="end">2024: 0,44</text>'
    return g + "</svg>"


# 24x24 basit simgeler (beyaz çizgi)
IC = {
 "db": '<ellipse cx="12" cy="5.5" rx="7" ry="2.8"/><path d="M5 5.5v13c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8v-13M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8"/>',
 "merge": '<path d="M4 4h6l4 8M4 20h6l4-8h6M17 9l3 3-3 3"/>',
 "layers": '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 12.5l9 5 9-5M3 17l9 5 9-5"/>',
 "tree": '<circle cx="12" cy="4.5" r="2.2"/><circle cx="5.5" cy="19" r="2.2"/><circle cx="12" cy="19" r="2.2"/><circle cx="18.5" cy="19" r="2.2"/><path d="M12 6.7V12M5.5 16.8V12h13v4.8M12 12v4.8"/>',
 "gauge": '<path d="M3.5 17a8.5 8.5 0 1 1 17 0"/><path d="M12 17l4.5-6"/><circle cx="12" cy="17" r="1.4"/>',
 "grid": '<rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path d="M9.2 3.5v17M14.8 3.5v17M3.5 9.2h17M3.5 14.8h17"/><rect x="14.8" y="9.2" width="5.7" height="5.6" fill="#fff"/>',
 "screen": '<rect x="2.5" y="4" width="19" height="13" rx="1.8"/><path d="M8 21h8M12 17v4M6 13l3.5-3.5 3 2.5 5-5"/>',
}
STEPS = [("Ham veri", "522 numune", "t", "db"), ("Temizleme", "birleştirme", "t", "merge"), ("Özellikler", "3 grup, 17+ özellik", "t", "layers"),
         ("Model eğitimi", "5 model", "n", "tree"), ("Kalibrasyon", "Platt · izotonik", "n", "gauge"),
         ("Bölge-gruplu test", "72 bölge", "o", "grid"), ("Web uygulaması", "3 ekran", "o", "screen")]


def flow():
    s = '<div class="flow"><div class="phases"><span class="ph t" style="flex:3">VERİ</span><span class="ph n" style="flex:2">MODEL</span><span class="ph o" style="flex:2">DEĞERLENDİRME VE ÇIKTI</span></div><div class="steps">'
    for i, (t, d, k, ic) in enumerate(STEPS):
        s += (f'<div class="step"><div class="dot {k}"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{IC[ic]}</svg>'
              f'<i>{i+1}</i></div><div class="st">{t}</div><div class="sd">{d}</div></div>')
    return s + "</div></div>"


def hd(n, name):
    return f'<div class="hd"><span class="badge">{n}</span><h2>{name}</h2></div>'


FF = "".join(f"@font-face {{ font-family: IT; font-weight: {w}; src: url(g/fonts/{n}.ttf) }}\n" for n, w in
             [("Inter-Regular", 400), ("Inter-SemiBold", 600), ("Inter-Bold", 700), ("Inter-ExtraBold", 800)])
FF += "".join(f"@font-face {{ font-family: ITD; font-weight: {w}; src: url(g/fonts/{n}.ttf) }}\n" for n, w in
              [("InterDisplay-ExtraBold", 800), ("InterDisplay-Black", 900)])

CSS = FF + f"""
@page {{ size: 500mm 700mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ width: 1417.5pt; height: 1984.5pt }}
body {{ font-family: IT, sans-serif; color: #15232f; background: #edf2f5; font-size: 16.5pt; line-height: 1.28;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; position: relative; overflow: hidden }}
.top {{ position: absolute; left: 0; right: 0; top: 0; height: 80pt; background: #fff; display: flex; justify-content: space-between; align-items: center; padding: 0 36pt 0 30pt }}
.top img {{ height: 48pt }}
.uni {{ text-align: right; font-size: 18.5pt; line-height: 1.25 }}
.uni b {{ display: block }}
.hero {{ position: absolute; left: 0; right: 0; top: 80pt; height: 230pt; overflow: hidden;
  background: linear-gradient(100deg, {NAVY} 0%, #0e3550 55%, #11506b 100%) }}
.hero .ph {{ position: absolute; left: 0; top: 0; width: 720pt; height: 230pt }}
.hero h1 {{ position: absolute; right: 44pt; text-align: right; top: 24pt; font-family: ITD; font-weight: 800; font-size: 54pt; line-height: 1.1; color: #fff;
  letter-spacing: -.4pt; text-shadow: 0 2pt 14pt rgba(5,20,35,.55) }}
.hero h1 span {{ color: #ff8a6b }}
.hero .drop {{ position: absolute; left: 150pt; top: -6pt; width: 242pt; height: 242pt }}
.hcap {{ position: absolute; left: 30pt; bottom: 44pt; font-size: 10.5pt; color: rgba(255,255,255,.8); text-shadow: 0 1pt 3pt rgba(0,0,0,.6) }}
.hero .waves {{ position: absolute; left: 0; bottom: 0; width: 100%; height: 40pt }}
.hero .cap {{ position: absolute; left: 44pt; bottom: 8pt; font-size: 10.5pt; color: rgba(255,255,255,.75) }}
.info {{ position: absolute; left: 0; right: 0; top: 310pt; height: 60pt; background: #fff; display: grid; grid-template-columns: 1fr 1.1fr .9fr; padding: 0 36pt; align-items: center }}
.info div {{ border-left: 4pt solid {ORANGE}; padding-left: 10pt }}
.info small {{ display: block; font-size: 12pt; color: {TEAL}; font-weight: 700 }}
.info b {{ font-size: 20pt; color: {NAVY} }}

.card {{ background: #fff; border-radius: 14pt; border-top: 6pt solid {TEAL}; padding: 14pt 22pt 13pt; box-shadow: 0 4pt 16pt rgba(12,42,64,.08);
  display: flex; flex-direction: column; gap: 9pt; min-height: 0 }}
.card > * {{ flex-shrink: 0 }}
.hd {{ display: flex; align-items: center; gap: 12pt }}
.badge {{ width: 40pt; height: 40pt; border-radius: 50%; background: {ORANGE}; color: #fff; font-family: ITD; font-weight: 900; font-size: 17pt; display: grid; place-items: center }}
.hd h2 {{ font-family: ITD; font-weight: 800; font-size: 33pt; color: {NAVY}; letter-spacing: -.3pt }}
ul.b {{ list-style: none }}
ul.b > li {{ position: relative; padding-left: 17pt; margin-bottom: 5pt }}
ul.b > li::before {{ content: ""; position: absolute; left: 1pt; top: 7pt; width: 8pt; height: 8pt; border-radius: 2pt; background: {TEAL} }}
.fn {{ margin-top: auto; border-top: 1pt solid #d5e0e6; padding-top: 6pt; font-size: 10.5pt; color: #5b6b75; line-height: 1.3 }}

.rowB {{ position: absolute; left: 34pt; right: 34pt; top: 384pt; height: 536pt; display: grid; grid-template-columns: 1fr 1.12fr; gap: 20pt }}
.region {{ display: grid; grid-template-columns: 175pt 1fr; gap: 14pt; align-items: center; margin-top: auto; background: #eef6f8; border-radius: 12pt; padding: 10pt 12pt }}
.region svg {{ width: 100%; height: auto; display: block }}
.facts {{ display: grid; grid-template-columns: repeat(2, auto); gap: 6pt 22pt; justify-content: start }}
.facts div {{ display: flex; flex-direction: column }}
.facts b {{ font-family: ITD; font-weight: 800; font-size: 30pt; line-height: 1; color: {NAVY} }}
.facts span {{ font-size: 13pt; color: #44545e }}
.facts .src {{ grid-column: span 2; font-size: 11pt; color: #5b6b75 }}

.yon {{ border-top-color: {ORANGE}; background: linear-gradient(180deg, #fff 0%, #fff 52%, #fff6f2 100%) }}
.kpi {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8pt; margin-top: auto }}
.kpi div {{ background: {NAVY}; border-radius: 10pt; padding: 7pt 10pt; display: flex; align-items: center; gap: 8pt; color: #fff }}
.kpi div:nth-child(2n) {{ background: {TEAL} }}
.kpi b {{ font-family: ITD; font-weight: 900; font-size: 27pt; line-height: 1 }}
.kpi span {{ font-size: 11.5pt; line-height: 1.15 }}
.flow {{ }}
.phases {{ display: flex; gap: 8pt; margin-bottom: 10pt }}
.ph {{ color: #fff; font-size: 11pt; font-weight: 700; text-align: center; padding: 3pt 0; border-radius: 20pt; letter-spacing: .5pt }}
.ph.t, .dot.t {{ background: {TEAL} }} .ph.n, .dot.n {{ background: {NAVY} }} .ph.o, .dot.o {{ background: {ORANGE} }}
.steps {{ display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); position: relative }}
.steps::before {{ content: ""; position: absolute; left: 7%; right: 7%; top: 22pt; height: 3pt; border-radius: 2pt;
  background: linear-gradient(90deg, {TEAL} 0%, {TEAL} 40%, {NAVY} 45%, {NAVY} 69%, {ORANGE} 74%) }}
.step {{ text-align: center; position: relative; padding: 0 2pt }}
.dot {{ width: 46pt; height: 46pt; border-radius: 50%; display: grid; place-items: center; margin: 0 auto 6pt; position: relative; box-shadow: 0 0 0 4pt #fff, 0 4pt 10pt rgba(12,42,64,.25) }}
.dot svg {{ width: 24pt; height: 24pt }}
.dot i {{ position: absolute; right: -5pt; top: -4pt; width: 19pt; height: 19pt; border-radius: 50%; background: #fff; color: {NAVY}; font-style: normal; font-weight: 800; font-size: 10.5pt; display: grid; place-items: center; box-shadow: 0 1pt 3pt rgba(0,0,0,.25) }}
.st {{ font-weight: 700; font-size: 12.5pt; line-height: 1.15 }}
.sd {{ font-size: 10.5pt; color: #4f5f69; margin-top: 2pt; line-height: 1.2 }}


.shots {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14pt; margin-top: auto }}
.shots figure {{ border-radius: 9pt; overflow: hidden; background: #fff; border: 1pt solid #d5e0e6; box-shadow: 0 5pt 14pt rgba(12,42,64,.14) }}
.shots .bar {{ height: 12pt; background: #eef2f5; display: flex; gap: 4pt; align-items: center; padding-left: 8pt }}
.shots .bar i {{ width: 5pt; height: 5pt; border-radius: 50%; background: #c3ccd3 }}
.shots .bar i:first-child {{ background: #f28b76 }}
.shots img {{ width: 100%; display: block; aspect-ratio: 16 / 10; object-fit: cover; object-position: top left }}
.shots figcaption {{ text-align: center; font-size: 12.5pt; font-weight: 700; color: {TEAL}; padding: 4pt 0 5pt }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; height: 34pt; background: {NAVY}; border-top: 4pt solid {ORANGE}; color: #fff; font-size: 14pt;
  display: flex; justify-content: space-between; align-items: center; padding: 0 34pt }}
"""

DROP = ('<svg class="drop" viewBox="0 0 272 272" aria-hidden="true"><g fill="none" stroke="#2f90a8" stroke-opacity=".45" stroke-width="1.5">'
        '<circle cx="136" cy="136" r="135"/><circle cx="136" cy="136" r="104"/><circle cx="136" cy="136" r="73"/></g>'
        '<path d="M136 72 C150 96 174 122 174 150 A38 38 0 0 1 98 150 C98 122 122 96 136 72Z" fill="#f05a3c"/>'
        '<path d="M118 150 A18 18 0 0 0 132 170" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="5" stroke-linecap="round"/></svg>')
WAVES = ('<svg class="waves" viewBox="0 0 1417 70" preserveAspectRatio="none" aria-hidden="true">'
         '<path d="M0 34 C180 8 360 8 540 30 S900 58 1080 34 S1300 10 1417 24 V70 H0Z" fill="#0c6f86" opacity=".5"/>'
         '<path d="M0 48 C200 26 400 30 600 46 S1000 66 1200 46 S1360 34 1417 40 V70 H0Z" fill="#0b96a8"/></svg>')

html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Tech4Aqua afiş</title><style>{CSS}
.rowC {{ position: absolute; left: 34pt; right: 34pt; top: 936pt; height: 648pt; display: grid; grid-template-columns: 2.25fr 1fr; gap: 20pt }}
.res {{ background: linear-gradient(170deg, #eaf7f9 0%, #d3edf1 100%) }}
.son {{ border-top-color: {ORANGE}; background: linear-gradient(170deg, #fff7f3 0%, #ffe8df 100%) }}
.panel {{ background: #fff; border-radius: 12pt; padding: 10pt 14pt 8pt; box-shadow: 0 2pt 8pt rgba(12,42,64,.06) }}
.ctop {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10pt; margin-bottom: 4pt }}
.ctitle {{ font-size: 15pt; font-weight: 700; color: {NAVY} }}
.legend {{ display: flex; gap: 14pt; font-size: 12.5pt; color: #44545e; flex-wrap: wrap }}
.legend i {{ display: inline-block; width: 11pt; height: 11pt; border-radius: 3pt; margin-right: 5pt; vertical-align: -1pt }}
.legend .dash {{ width: 18pt; height: 0; border-top: 2pt dashed #8796a0; border-radius: 0 }}
.chart {{ width: 100%; height: auto; display: block }}
.low {{ display: grid; grid-template-columns: 1.08fr 1fr; gap: 12pt; align-items: stretch }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5pt }}
th {{ background: {NAVY}; color: #fff; text-align: right; padding: 5pt 6pt; font-size: 11.5pt; white-space: nowrap }}
th:first-child {{ border-radius: 7pt 0 0 0 }} th:last-child {{ border-radius: 0 7pt 0 0 }}
th:first-child, td:first-child {{ text-align: left }}
td {{ padding: 4pt 6pt; text-align: right; border-bottom: 1pt solid #e1e8ec }}
tr.hl td {{ background: #fde3da; font-weight: 700 }}
.note {{ font-size: 11pt; color: #5b6b75; margin-top: 4pt }}
.chips {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10pt }}
.chip {{ border-radius: 11pt; padding: 7pt 12pt; background: #fff; border-left: 5pt solid {TEAL} }}
.chip b {{ font-family: ITD; font-weight: 800; font-size: 22pt; line-height: 1.05; white-space: nowrap; color: {NAVY}; display: block }}
.chip span {{ font-size: 12pt; line-height: 1.25; color: #44545e }}
.chip.o {{ border-left-color: {ORANGE} }} .chip.o b {{ color: #d4472a }}
.son .key {{ font-weight: 700; font-size: 19pt; margin: 6pt 0 14pt; line-height: 1.32; color: {NAVY}; border-left: 4pt solid {ORANGE}; padding-left: 12pt }}
.son ul.b {{ font-size: 17pt; line-height: 1.34 }} .son ul.b > li {{ margin-bottom: 19pt }} .son ul.b > li::before {{ top: 8pt }}
.son ul.b > li::before {{ background: {ORANGE}; border-radius: 50% }}
.tas {{ position: absolute; left: 34pt; right: 34pt; top: 1600pt; height: 316pt; flex-direction: row !important; gap: 22pt !important; align-items: stretch }}
.tas .tl {{ width: 300pt; display: flex; flex-direction: column; gap: 10pt }}
.tas .shots {{ flex: 1; margin: 0; align-self: center }}
</style></head><body>
<div class="top"><img src="data:image/png;base64,{b64('logo.png')}" alt="İzmir Bakırçay Üniversitesi logosu"><div class="uni"><b>İzmir Bakırçay Üniversitesi</b>Mühendislik ve Mimarlık Fakültesi<br>Bilgisayar Mühendisliği Bölümü</div></div>
<div class="hero">
<img class="ph" src="data:image/png;base64,{b64('g/h_lake.png')}" alt="Alto Rabagão Barajı gölü, Montalegre">
{DROP}{WAVES}
<div class="hcap">Alto Rabagão Barajı, Montalegre · Foto: Vitor Oliveira, CC BY-SA 2.0</div>
<h1>İçme Suyunda Koliform Riskinin<br>Makine Öğrenmesiyle Tahmini ve<br><span>Numune Alma Politikasının Etkisi</span></h1>
</div>
<div class="info"><div><small>Öğrenci Adı Soyadı</small><b>Afra ORDULU, Nilüfer ÖDEN</b></div><div><small>Danışman</small><b>Doç. Dr. Muhammet Emin ŞAHİN</b></div><div><small>Bölümü</small><b>Bilgisayar Mühendisliği</b></div></div>

<div class="rowB">
<section class="card">
{hd("01", "Giriş")}
<ul class="b">
<li>İçme suyunda koliform bakteri bulunması, dağıtım şebekesinde kirlenme olabileceğini gösterir. Laboratuvar sonucu 24–48 saatte gelir (WHO, 2022)¹.</li>
<li><b>Amaç:</b> bir numunenin uygunsuz çıkma riskini, numune alındığı anda bilinen bilgilerle tahmin etmek.</li>
<li><b>Araştırma sorusu:</b> Modeller su kalitesi riskini mi, yoksa numune alma politikasını mı öğreniyor?</li>
<li><b>Hedefler:</b> yeni bölgelerde test edilmiş, kalibre bir risk modeli; politikanın başarıdaki payının ölçülmesi; karar destek web uygulaması.</li>
</ul>
<div class="region">
<div>{MAP}</div>
<div class="facts">
<div><b>522</b><span>numune</span></div><div><b>72</b><span>dağıtım bölgesi</span></div>
<div><b>3</b><span>belediye</span></div><div><b>2008–25</b><span>yıl aralığı</span></div>
<div class="src">Chaves, Montalegre, Boticas (Trás-os-Montes)<br>Veri: de Castro Paula vd. (2026)²</div>
</div>
</div>
<div class="fn">¹ World Health Organization (2022). Guidelines for Drinking-Water Quality, 4th ed. Geneva: WHO.<br>² de Castro Paula, R. vd. (2026). Tech4Aqua dataset. Mendeley Data. DOI: 10.17632/wsdv84866b.1.</div>
</section>

<section class="card yon">
{hd("02", "Yöntem")}
<ul class="b">
<li><b>Veri hazırlığı:</b> Aynı gün aynı bölgenin numuneleri birleştirildi, bir etiket hatası düzeltildi, önceki günlerin hava verisi eklendi.</li>
<li><b>Özellik grupları:</b> TABAN (klor, hava, takvim; 17 özellik), KALİTE (bölgenin geçmiş klor ve laboratuvar sonuçları), DAVRANIŞ (geçmiş numune sayısı, sıklık, son numuneden geçen gün). Bölge belleği 2 gün gecikmeli.</li>
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost, TabPFN⁴; Platt ve izotonik kalibrasyon.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 katlı test (test bölgeleri eğitimde yok), ileri zincir, 7/14/30 günlük olay gruplaması; bölge düzeyinde bootstrap, Holm düzeltmesi.</li>
<li><b>Yazılımlar:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React, TypeScript.</li>
</ul>
<div class="kpi"><div><b>17</b><span>TABAN<br>özelliği</span></div><div><b>5</b><span>karşılaştırılan<br>model</span></div><div><b>3</b><span>doğrulama<br>şeması</span></div><div><b>72</b><span>bölgeyle<br>gruplu test</span></div></div>
{flow()}
<div class="fn">³ Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 3146-3154.<br>⁴ Hollmann, N. vd. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637, 319-326.</div>
</section>
</div>

<div class="rowC">
<section class="card res">
{hd("04", "Deneysel Sonuçlar")}
<div class="panel">
<div class="ctop"><div class="ctitle">Model başarısı (PR-AUC): tüm test ve rutin numuneler</div>
<div class="legend"><span><i style="background:{NAVY}"></i>Tüm test</span><span><i style="background:{ORANGE}"></i>Rutin</span><span><i class="dash"></i>Rastgele (0,16 / 0,06)</span></div></div>
{bar_chart()}
</div>
<div class="low">
<div class="panel tbl">
<table><thead><tr><th>Bölge-gruplu test</th><th>ROC-AUC</th><th>PR-AUC</th><th>Rutin PR</th><th>ECE</th></tr></thead>
<tbody>
<tr><td>Yalnız klor</td><td>0,72</td><td>0,28</td><td>0,27</td><td>-</td></tr>
<tr><td>Lojistik regresyon</td><td>0,86</td><td>0,55</td><td>0,34</td><td>0,27</td></tr>
<tr><td>LightGBM</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr class="hl"><td>LightGBM + Platt</td><td>0,87</td><td>0,60</td><td>0,27</td><td>0,04</td></tr>
<tr><td>XGBoost</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr><td>TabPFN</td><td>0,88</td><td>0,59</td><td>0,34</td><td>0,03</td></tr>
</tbody></table>
<p class="note">Tam bellek. ECE: olasılık hatası (düşük daha iyi).</p>
</div>
<div class="panel">
<div class="ctitle">Yıllara göre ROC-AUC ve soruşturma payı</div>
<div class="legend"><span><i style="background:{NAVY}"></i>LightGBM</span><span><i style="background:{ORANGE}"></i>Yalnız klor</span><span><i style="background:{AQUA}"></i>Soruşturma payı</span></div>
{yearly_chart()}
</div>
</div>
<div class="chips">
<div class="chip"><b>%6,4 → %43,2</b><span>Uygunsuzluk oranı: rutin ve soruşturma numuneleri</span></div>
<div class="chip"><b>0,995</b><span>Davranış özellikleri numune türünü bu ROC-AUC ile ayırıyor</span></div>
<div class="chip o"><b>0,44 &lt; 0,75</b><span>2024'te LightGBM, yalnız klor kuralının altına düştü</span></div>
</div>
</section>
<section class="card son">
{hd("05", "Sonuç")}
<p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<ul class="b">
<li>Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Bellekli modeller ise soruşturma sürecindeki takip numunelerini önceliklendirmede daha yararlı.</li>
<li>Kalibrasyon, olasılık hatasını (ECE) 0,10'dan 0,03–0,04'e indirdi.</li>
<li><b>Karşılaşılan zorluklar:</b> Veri küçük ve rutin izleme yalnızca 7 bölgede yapılmış. Soruşturma nedenleri kayıtlı değil. Hava verisi bölge yerine belediye merkezi için alınmış.</li>
<li><b>Gelecek çalışmalar:</b> Daha çok belediyeden veri, soruşturma nedenlerinin kaydı, basınç, arıza ve bakım gibi şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>
</section>
</div>

<section class="card tas">
<div class="tl">
{hd("03", "Tasarım")}
<ul class="b"><li>Bulgular, tarayıcıda çalışan bir risk izleme ve karar destek uygulamasıyla gösterildi (React, TypeScript).</li>
<li>Model Python ile aynı olasılığı veriyor; her tahminde riski artıran ve azaltan bilgiler görünüyor.</li></ul>
</div>
<div class="shots">
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_genel.jpg')}" alt="Genel bakış ekranı"><figcaption>Genel bakış</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_risk.jpg')}" alt="Risk ekranı"><figcaption>Risk</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_model.jpg')}" alt="Model ekranı"><figcaption>Model</figcaption></figure>
</div>
</section>
<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>
</body></html>"""
(D / "poster_I.html").write_text(html)
print("ok", len(html))
