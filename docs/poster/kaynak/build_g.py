"""Afiş G: fotoğraflı, su kimlikli yeni tasarım (50 x 70 cm). Chrome ile PDF'e çevrilir."""
import base64, pathlib

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
MAP = (D / "map.svg").read_text()
ZOOM = (D / "zoom.svg").read_text().replace('<rect x="0" y="0" width="230" height="120" rx="6" fill="#eef6f8"/>', "") \
    .replace("Liberation Sans", "IT").replace("#0b253a", "#0a4f5c").replace("#f05a3c", "#f0603f")
MAP = MAP.replace("Liberation Sans", "IT").replace("#0b96a8", "#0e8c99").replace("#f05a3c", "#f0603f").replace("#dfe6ea", "#cfe3e6")
CONT = (D / "g/contours.svg").read_text()
FONT = "IT"
DEEP, TEAL, AQUA, CORAL = "#0a4f5c", "#0e8c99", "#8fd6dc", "#f0603f"
f2 = lambda v: f"{v:.2f}".replace(".", ",")

BARS = [("Yalnız klor", .28, .27), ("Lojistik regresyon", .55, .34), ("LightGBM", .60, .26),
        ("LightGBM + Platt", .60, .27), ("XGBoost", .60, .26), ("TabPFN", .59, .34)]


def bar_chart():
    W, H, L, B, T = 820, 226, 34, 30, 22
    ph = H - B - T
    y = lambda v: T + ph * (1 - v / 0.66)
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" style="aspect-ratio:{W}/{H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}">'
    for v in (0, .2, .4, .6):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#d6e5e8"/>'
        g += f'<text x="{L-8}" y="{y(v)+4:.1f}" font-size="12" fill="#5b6f78" text-anchor="end">{f"{v:.1f}".replace(".", ",")}</text>'
    gw = (W - L) / len(BARS)
    bw = gw * 0.36
    for v, c in ((.16, DEEP), (.06, CORAL)):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{c}" stroke-width="1.5" stroke-dasharray="6 5" opacity=".65"/>'
    for i, (name, a, r) in enumerate(BARS):
        x = L + gw * i + gw / 2
        for j, (v, c) in enumerate(((a, DEEP), (r, CORAL))):
            bx = x - bw - 2 + j * (bw + 4)
            g += f'<path d="M{bx:.1f},{y(0):.1f} V{y(v)+5:.1f} q0,-5 5,-5 h{bw-10:.1f} q5,0 5,5 V{y(0):.1f}Z" fill="{c}"/>'
            g += f'<text x="{bx+bw/2:.1f}" y="{y(v)-7:.1f}" font-size="15" font-weight="700" fill="#13303a" text-anchor="middle">{f2(v)}</text>'
        g += f'<text x="{x:.1f}" y="{H-9}" font-size="14" font-weight="600" fill="#13303a" text-anchor="middle">{name}</text>'
    return g + "</svg>"


def yearly_chart():
    Y = [(2015,.25,.686,.655),(2016,.04,None,None),(2017,.314,.917,.708),(2018,.2,.942,.88),(2019,.172,None,None),(2020,.333,.971,.816),
         (2021,.077,.75,.854),(2022,.172,1.0,.679),(2023,.077,1.0,.98),(2024,.636,.439,.747),(2025,1.0,.757,.986)]
    W, H, L, B, T = 470, 220, 34, 24, 12
    ph = H - B - T
    y = lambda v: T + ph * (1 - v)
    gw = (W - L) / len(Y)
    X = lambda i: L + gw * i + gw / 2
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" style="aspect-ratio:{W}/{H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}">'
    for v in (0, .25, .5, .75, 1):
        g += f'<line x1="{L}" x2="{W}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#d6e5e8"/>'
        g += f'<text x="{L-6}" y="{y(v)+4:.1f}" font-size="11" fill="#5b6f78" text-anchor="end">{f"{v:.2f}".replace(".", ",")}</text>'
    for i, (yr, sh, a, k) in enumerate(Y):
        g += f'<rect x="{X(i)-gw*.34:.1f}" y="{y(sh):.1f}" width="{gw*.68:.1f}" height="{y(0)-y(sh):.1f}" rx="2" fill="{AQUA}" opacity=".55"/>'
        g += f'<text x="{X(i):.1f}" y="{H-7}" font-size="11" fill="#13303a" text-anchor="middle">{"’"+str(yr)[2:]}</text>'
    for idx, col in ((2, DEEP), (3, CORAL)):
        for i in range(len(Y) - 1):
            if Y[i][idx] is not None and Y[i+1][idx] is not None:
                g += f'<line x1="{X(i):.1f}" y1="{y(Y[i][idx]):.1f}" x2="{X(i+1):.1f}" y2="{y(Y[i+1][idx]):.1f}" stroke="{col}" stroke-width="2.6"/>'
        for i, row in enumerate(Y):
            if row[idx] is not None:
                g += f'<circle cx="{X(i):.1f}" cy="{y(row[idx]):.1f}" r="4.4" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
    g += f'<text x="{X(9)-9:.1f}" y="{y(.439)+5:.1f}" font-size="12" font-weight="700" fill="{DEEP}" text-anchor="end">2024: 0,44</text>'
    return g + "</svg>"


STEPS = [("Ham veri", "522 numune", "t"), ("Temizleme", "birleştirme", "t"), ("Özellikler", "3 grup", "t"),
         ("Model eğitimi", "5 model", "d"), ("Kalibrasyon", "Platt · izotonik", "d"),
         ("Bölge-gruplu test", "72 bölge", "o"), ("Web uygulaması", "3 ekran", "o")]


def flow():
    s = '<div class="flow"><div class="phases"><span class="ph t" style="flex:3">VERİ</span><span class="ph d" style="flex:2">MODEL</span><span class="ph o" style="flex:2">DEĞERLENDİRME VE ÇIKTI</span></div><div class="steps">'
    for i, (t, d, c) in enumerate(STEPS):
        s += f'<div class="step"><div class="dot {c}">{i+1}</div><div class="st">{t}</div><div class="sd">{d}</div></div>'
    return s + "</div></div>"


def hd(n, name):
    return f'<div class="hd"><span class="num">{n}</span><h2>{name}</h2></div>'


CSS = f"""
@font-face {{ font-family: IT; font-weight: 400; src: url(g/fonts/Inter-Regular.ttf) }}
@font-face {{ font-family: IT; font-weight: 600; src: url(g/fonts/Inter-SemiBold.ttf) }}
@font-face {{ font-family: IT; font-weight: 700; src: url(g/fonts/Inter-Bold.ttf) }}
@font-face {{ font-family: IT; font-weight: 800; src: url(g/fonts/Inter-ExtraBold.ttf) }}
@font-face {{ font-family: ITD; font-weight: 800; src: url(g/fonts/InterDisplay-ExtraBold.ttf) }}
@font-face {{ font-family: ITD; font-weight: 900; src: url(g/fonts/InterDisplay-Black.ttf) }}
@page {{ size: 500mm 700mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ width: 1417.5pt; height: 1984.5pt }}
body {{ font-family: IT, sans-serif; color: #13303a; background: #e3f1f2; font-size: 16.5pt; line-height: 1.3;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; position: relative; overflow: hidden }}
b {{ font-weight: 700 }}
.cont {{ position: absolute; left: 0; top: 0; width: 100%; height: 100% }}
.cont svg {{ width: 100%; height: 100% }}
.hero {{ position: absolute; left: 0; top: 0; width: 1417.5pt; height: 640pt; background: url(data:image/jpeg;base64,{b64('g/hero.jpg')}) 0 0 / 100% 100% }}
.lake {{ position: absolute; left: 0; bottom: 0; width: 1417.5pt; height: 400pt; background: url(data:image/jpeg;base64,{b64('g/lake.jpg')}) 0 0 / 100% 100% }}
.logo {{ position: absolute; left: 34pt; top: 26pt; background: #fff; border-radius: 12pt; padding: 10pt 16pt; box-shadow: 0 4pt 16pt rgba(0,0,0,.18) }}
.logo img {{ height: 50pt; display: block }}
.uni {{ position: absolute; right: 38pt; top: 30pt; text-align: right; color: #fff; font-size: 18.5pt; line-height: 1.3; text-shadow: 0 1pt 6pt rgba(0,0,0,.45) }}
.uni b {{ display: block; font-weight: 700 }}
h1 {{ position: absolute; left: 46pt; top: 128pt; font-family: ITD; font-weight: 800; font-size: 56pt; line-height: 1.08; color: #fff;
  letter-spacing: -.5pt; text-shadow: 0 2pt 18pt rgba(0,30,40,.55) }}
h1 span {{ color: #ffb39c }}
.info {{ position: absolute; left: 34pt; right: 34pt; top: 404pt; height: 74pt; display: grid; grid-template-columns: 1fr 1.1fr .9fr;
  background: rgba(255,255,255,.9); border-radius: 14pt; box-shadow: 0 6pt 22pt rgba(10,79,92,.22); align-items: center; padding: 0 26pt }}
.info div {{ border-left: 4pt solid {CORAL}; padding-left: 12pt }}
.info small {{ display: block; font-size: 12pt; color: {TEAL}; font-weight: 700; letter-spacing: .3pt }}
.info b {{ font-size: 20pt; color: {DEEP} }}

.card {{ background: rgba(255,255,255,.93); border-radius: 18pt; padding: 16pt 22pt 14pt; box-shadow: 0 6pt 20pt rgba(10,79,92,.12);
  display: flex; flex-direction: column; gap: 9pt; min-height: 0 }}
.hd {{ display: flex; align-items: baseline; gap: 12pt; margin-bottom: 2pt }}
.num {{ font-family: ITD; font-weight: 900; font-size: 40pt; line-height: 1; color: {CORAL}; letter-spacing: -1pt }}
.hd h2 {{ font-family: ITD; font-weight: 800; font-size: 34pt; line-height: 1; color: {DEEP}; letter-spacing: -.4pt }}
.card > *, .resb > div > * {{ flex-shrink: 0 }}
ul.b {{ list-style: none }}
ul.b > li {{ position: relative; padding-left: 17pt; margin-bottom: 5pt }}
ul.b > li::before {{ content: ""; position: absolute; left: 1pt; top: 7pt; width: 8pt; height: 8pt; border-radius: 50%; background: {TEAL} }}
.fn {{ margin-top: auto; border-top: 1pt solid #cfdfe2; padding-top: 6pt; font-size: 10.5pt; color: #5b6f78; line-height: 1.3 }}

.rowB {{ position: absolute; left: 34pt; right: 34pt; top: 490pt; height: 516pt; display: grid; grid-template-columns: 1fr 1.12fr; gap: 20pt }}
.region {{ display: grid; grid-template-columns: 175pt 1fr; gap: 12pt; align-items: center; margin-top: auto;
  background: linear-gradient(120deg, #e6f5f6, #f3fafa); border-radius: 12pt; padding: 10pt 12pt }}
.region .maps {{ position: relative }}
.region .map {{ width: 100%; height: auto; display: block }}
.region .zoom {{ width: 100%; height: auto; display: block; margin-top: 2pt }}
.facts {{ display: grid; grid-template-columns: repeat(2, auto); gap: 6pt 22pt; justify-content: start }}
.facts div {{ display: flex; flex-direction: column }}
.facts b {{ font-family: ITD; font-weight: 800; font-size: 30pt; line-height: 1; color: {DEEP} }}
.facts span {{ font-size: 13pt; color: #3d5560 }}
.facts .src {{ grid-column: span 2; font-size: 11pt; color: #5b6f78 }}

.flow {{ margin-top: auto; background: linear-gradient(120deg, #e6f5f6, #f3fafa); border-radius: 12pt; padding: 11pt 10pt 10pt }}
.phases {{ display: flex; gap: 8pt; margin-bottom: 12pt }}
.ph {{ color: #fff; font-size: 11pt; font-weight: 700; text-align: center; padding: 3pt 0; border-radius: 20pt; letter-spacing: .5pt }}
.ph.t, .dot.t {{ background: {TEAL} }} .ph.d, .dot.d {{ background: {DEEP} }} .ph.o, .dot.o {{ background: {CORAL} }}
.steps {{ display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); position: relative }}
.steps::before {{ content: ""; position: absolute; left: 7%; right: 7%; top: 17pt; height: 2pt; background: #a9cdd3 }}
.step {{ text-align: center; position: relative; padding: 0 2pt }}
.dot {{ width: 36pt; height: 36pt; border-radius: 50%; color: #fff; font-weight: 800; font-size: 15pt; display: grid; place-items: center; margin: 0 auto 7pt; box-shadow: 0 0 0 4pt #eef8f8 }}
.st {{ font-weight: 700; font-size: 12.5pt; line-height: 1.15 }}
.sd {{ font-size: 10.5pt; color: #4b616b; margin-top: 3pt; line-height: 1.2 }}

.rowC {{ position: absolute; left: 34pt; right: 34pt; top: 1022pt; height: 678pt; display: grid; grid-template-columns: 1.6fr 1fr; gap: 20pt }}
.res {{ gap: 8pt }}
.ctitle {{ font-size: 15pt; font-weight: 700; color: {DEEP} }}
.legend {{ display: flex; gap: 16pt; font-size: 12.5pt; color: #3d5560; flex-wrap: wrap }}
.legend i {{ display: inline-block; width: 11pt; height: 11pt; border-radius: 3pt; margin-right: 5pt; vertical-align: -1pt }}
.legend .dash {{ width: 18pt; height: 0; border-top: 2pt dashed #7f9aa2; border-radius: 0 }}
.ctop {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12pt }}
.chart {{ width: 100%; height: auto; display: block }}
.resb {{ display: grid; grid-template-columns: 1fr 1.08fr; gap: 18pt; align-items: start }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5pt }}
th {{ background: {DEEP}; color: #fff; text-align: right; padding: 5pt 7pt; font-size: 12pt; white-space: nowrap }}
th:first-child {{ border-radius: 8pt 0 0 0 }} th:last-child {{ border-radius: 0 8pt 0 0 }}
th:first-child, td:first-child {{ text-align: left }}
td {{ padding: 4pt 7pt; text-align: right; border-bottom: 1pt solid #dbe8ea }}
tr.hl td {{ background: #dff3f4; font-weight: 700 }}
.note {{ font-size: 11.5pt; color: #5b6f78; margin-top: 4pt }}
.chips {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10pt }}
.chip {{ border-radius: 12pt; padding: 8pt 12pt; display: flex; flex-direction: column; gap: 2pt; background: #e6f5f6 }}
.chip b {{ font-family: ITD; font-weight: 800; font-size: 22pt; color: {DEEP}; white-space: nowrap; line-height: 1.05 }}
.chip span {{ font-size: 12pt; color: #3d5560; line-height: 1.25 }}
.chip.o {{ background: #fde6df }} .chip.o b {{ color: #d24a2b }}
.find {{ font-size: 15pt }}
.find li {{ margin-bottom: 3pt !important }}

.tas {{ background: linear-gradient(165deg, #12a1ab 0%, #0e8c99 45%, #0b7584 100%); color: #fff; position: relative; overflow: hidden }}
.tas::after {{ content: ""; position: absolute; right: -90pt; top: -90pt; width: 300pt; height: 300pt; border-radius: 50%;
  border: 2pt solid rgba(255,255,255,.14); box-shadow: 0 0 0 30pt rgba(255,255,255,.05), 0 0 0 64pt rgba(255,255,255,.035) }}
.tas > * {{ position: relative; z-index: 1 }}
.tas .hd h2 {{ color: #fff }} .tas .num {{ color: #ffd0c2 }}
.tas ul.b > li::before {{ background: #ffd0c2 }}
.shots {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12pt; margin-top: auto }}
.shots figure {{ background: #fff; border-radius: 9pt; overflow: hidden; box-shadow: 0 8pt 22pt rgba(0,40,50,.32) }}
.shots figure.big {{ grid-column: span 2 }}
.shots .bar {{ height: 13pt; background: #eef3f5; display: flex; gap: 4pt; align-items: center; padding-left: 8pt }}
.shots .bar i {{ width: 5.5pt; height: 5.5pt; border-radius: 50%; background: #c3ccd3 }}
.shots .bar i:first-child {{ background: #f28b76 }}
.shots img {{ width: 100%; display: block; object-fit: cover; object-position: top left }}
.shots .big img {{ aspect-ratio: 16 / 8.6; object-position: top }}
.shots figure:not(.big) img {{ aspect-ratio: 16 / 10 }}
.shots figcaption {{ text-align: center; font-size: 12pt; font-weight: 700; color: {DEEP}; padding: 4pt 0 5pt }}

.son {{ position: absolute; left: 34pt; top: 1714pt; width: 960pt; height: 202pt; background: rgba(255,255,255,.9); backdrop-filter: blur(2pt) }}
.son .row {{ display: grid; grid-template-columns: 1fr 1.25fr; gap: 22pt; align-items: start }}
.key {{ font-weight: 700; font-size: 17.5pt; color: {DEEP}; border-left: 4pt solid {CORAL}; padding-left: 12pt; line-height: 1.3 }}
.son ul.b {{ font-size: 15pt }}
.lakecap {{ position: absolute; right: 38pt; top: 1866pt; color: #fff; font-size: 12pt; text-align: right; text-shadow: 0 1pt 5pt rgba(0,0,0,.55); line-height: 1.35 }}
.lakecap b {{ font-size: 15pt }}
.herocap {{ position: absolute; right: 38pt; top: 372pt; color: #fff; font-size: 12pt; text-shadow: 0 1pt 5pt rgba(0,0,0,.6) }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; height: 36pt; background: rgba(6,52,62,.88); color: #fff; font-size: 14pt;
  display: flex; justify-content: space-between; align-items: center; padding: 0 34pt }}
.credit {{ position: absolute; left: 34pt; right: 34pt; bottom: 40pt; font-size: 9.5pt; color: rgba(255,255,255,.85); text-align: right; text-shadow: 0 1pt 3pt rgba(0,0,0,.5) }}
"""

html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Tech4Aqua afiş</title><style>{CSS}</style></head><body>
<div class="cont" aria-hidden="true">{CONT}</div>
<div class="hero" role="img" aria-label="Chaves'te Tâmega Nehri ve Roma köprüsü"></div>
<div class="lake" role="img" aria-label="Montalegre'de Alto Rabagão Barajı gölü"></div>
<div class="logo"><img src="data:image/png;base64,{b64('logo.png')}" alt="İzmir Bakırçay Üniversitesi logosu"></div>
<div class="uni"><b>İzmir Bakırçay Üniversitesi</b>Mühendislik ve Mimarlık Fakültesi<br>Bilgisayar Mühendisliği Bölümü</div>
<h1>İçme Suyunda Koliform Riskinin<br>Makine Öğrenmesiyle Tahmini ve<br><span>Numune Alma Politikasının Etkisi</span></h1>
<div class="herocap"><b>Tâmega Nehri, Chaves</b></div>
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
<div class="maps">{MAP}</div>
<div class="facts">
<div><b>522</b><span>numune</span></div><div><b>72</b><span>dağıtım bölgesi</span></div>
<div><b>3</b><span>belediye</span></div><div><b>2008–25</b><span>yıl aralığı</span></div>
<div class="src">Chaves, Montalegre, Boticas (Trás-os-Montes)<br>Veri: de Castro Paula vd. (2026)²</div>
</div>
</div>
<div class="fn">¹ World Health Organization (2022). Guidelines for Drinking-Water Quality, 4th ed. Geneva: WHO.<br>² de Castro Paula, R. vd. (2026). Tech4Aqua dataset. Mendeley Data. DOI: 10.17632/wsdv84866b.1.</div>
</section>

<section class="card">
{hd("02", "Yöntem")}
<ul class="b">
<li><b>Veri hazırlığı:</b> Aynı gün aynı bölgenin numuneleri birleştirildi, bir etiket hatası düzeltildi, önceki günlerin hava verisi eklendi.</li>
<li><b>Özellik grupları:</b> TABAN (klor, hava, takvim; 17 özellik), KALİTE (bölgenin geçmiş klor ve laboratuvar sonuçları), DAVRANIŞ (geçmiş numune sayısı, sıklık, son numuneden geçen gün). Bölge belleği 2 gün gecikmeli.</li>
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost, TabPFN⁴; Platt ve izotonik kalibrasyon.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 katlı test (test bölgeleri eğitimde yok), ileri zincir, 7/14/30 günlük olay gruplaması; bölge düzeyinde bootstrap, Holm düzeltmesi.</li>
<li><b>Yazılımlar:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React, TypeScript.</li>
</ul>
{flow()}
<div class="fn">³ Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 3146-3154.<br>⁴ Hollmann, N. vd. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637, 319-326.</div>
</section>
</div>

<div class="rowC">
<section class="card res">
{hd("04", "Deneysel Sonuçlar")}
<div class="ctop"><div class="ctitle">Model başarısı (PR-AUC): tüm test ve rutin numuneler</div>
<div class="legend"><span><i style="background:{DEEP}"></i>Tüm test</span><span><i style="background:{CORAL}"></i>Rutin</span><span><i class="dash"></i>Rastgele tahmin</span></div></div>
{bar_chart()}
<div class="resb">
<div><div class="ctitle">Yıllara göre ROC-AUC ve soruşturma payı</div>
<div class="legend"><span><i style="background:{DEEP}"></i>LightGBM</span><span><i style="background:{CORAL}"></i>Yalnız klor</span><span><i style="background:{AQUA}"></i>Soruşturma payı</span></div>
{yearly_chart()}</div>
<div>
<table><thead><tr><th>Bölge-gruplu test</th><th>ROC</th><th>PR</th><th>Rutin PR</th><th>ECE</th></tr></thead>
<tbody>
<tr><td>Yalnız klor</td><td>0,72</td><td>0,28</td><td>0,27</td><td>-</td></tr>
<tr><td>Lojistik regresyon</td><td>0,86</td><td>0,55</td><td>0,34</td><td>0,27</td></tr>
<tr><td>LightGBM</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr class="hl"><td>LightGBM + Platt</td><td>0,87</td><td>0,60</td><td>0,27</td><td>0,04</td></tr>
<tr><td>XGBoost</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr><td>TabPFN</td><td>0,88</td><td>0,59</td><td>0,34</td><td>0,03</td></tr>
</tbody></table>
<p class="note">Tam bellek. Rastgele tahminin PR-AUC değeri tüm testte 0,16, rutinde 0,06.</p>
</div>
</div>
<div class="chips">
<div class="chip"><b>%6,4 → %43,2</b><span>Uygunsuzluk: rutin ve soruşturma numuneleri</span></div>
<div class="chip"><b>0,995</b><span>Davranış özellikleri numune türünü bu ROC-AUC ile ayırıyor</span></div>
<div class="chip o"><b>0,44 &lt; 0,75</b><span>2024: LightGBM, yalnız klor kuralının altında</span></div>
</div>
<ul class="b find">
<li>Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi.</li>
<li>Kalibrasyon, olasılık hatasını (ECE) 0,10'dan 0,03–0,04'e indirdi.</li>
</ul>
</section>

<section class="card tas">
{hd("03", "Tasarım")}
<ul class="b">
<li>Bulgular, tarayıcıda çalışan bir risk izleme ve karar destek uygulamasıyla gösterildi (React, TypeScript).</li>
<li>Model Python ile aynı olasılığı veriyor; her tahminde riski artıran ve azaltan bilgiler görünüyor.</li>
</ul>
<div class="shots">
<figure class="big"><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_genel.jpg')}" alt="Genel bakış ekranı"><figcaption>Genel bakış</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_risk.jpg')}" alt="Risk ekranı"><figcaption>Risk</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_model.jpg')}" alt="Model ekranı"><figcaption>Model</figcaption></figure>
</div>
</section>
</div>

<section class="card son">
{hd("05", "Sonuç")}
<div class="row">
<p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<ul class="b">
<li>Rutin izlemede beklenecek başarı yalnız klor kuralı düzeyinde. Bellekli modeller soruşturma takibinde daha yararlı.</li>
<li><b>Zorluklar:</b> veri küçük, rutin izleme 7 bölgede, soruşturma nedenleri kayıtlı değil.</li>
<li><b>Gelecek:</b> daha çok belediye, şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>
</div>
</section>
<div class="lakecap"><b>Alto Rabagão Barajı</b><br>Montalegre</div>
<div class="credit">Fotoğraflar: Vitor Oliveira (Portuguese_eyes), CC BY-SA 2.0, Wikimedia Commons</div>
<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>
</body></html>"""
(D / "poster_G.html").write_text(html)
print("ok", len(html))
