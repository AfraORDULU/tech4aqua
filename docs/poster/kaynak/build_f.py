"""Posteri HTML olarak kurar (50 x 70 cm). Chrome ile PDF'e çevrilir."""
import base64, json, pathlib

D = pathlib.Path("/tmp/pv")
b64 = lambda f: base64.b64encode((D / f).read_bytes()).decode()
MAP = (D / "map.svg").read_text()
ZOOM = (D / "zoom.svg").read_text()
PHOTOS = json.loads((D / "photos.json").read_text()) if (D / "photos.json").exists() else []

# PR-AUC: tüm test / rutin numuneler (bölge-gruplu test, tam bellek)
BARS = [("Yalnız klor", .28, .27), ("Lojistik\nregresyon", .55, .34), ("LightGBM", .60, .26),
        ("LightGBM\n+ Platt", .60, .27), ("XGBoost", .60, .26), ("TabPFN", .59, .34)]


def chart():
    W, H, L, B, T = 640, 165, 40, 40, 16
    ph = H - B - T
    y = lambda v: T + ph * (1 - v / 0.7)
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">'
    for v in (0, .1, .2, .3, .4, .5, .6, .7):
        g += f'<line x1="{L}" x2="{W-6}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e3e9ee" stroke-width="1"/>'
        g += f'<text x="{L-8}" y="{y(v)+4:.1f}" font-size="11" fill="#66727e" text-anchor="end">{f"{v:.1f}".replace(".", ",")}</text>'
    gw = (W - L - 6) / len(BARS)
    bw = gw * 0.34
    for i, (name, a, r) in enumerate(BARS):
        x = L + gw * i + gw / 2
        for j, (v, c) in enumerate(((a, "var(--n)"), (r, "var(--o)"))):
            bx = x - bw - 2 + j * (bw + 4)
            g += f'<rect x="{bx:.1f}" y="{y(v):.1f}" width="{bw:.1f}" height="{y(0)-y(v):.1f}" rx="3" fill="{c}"/>'
            g += f'<text x="{bx+bw/2:.1f}" y="{y(v)-6:.1f}" font-size="13" font-weight="700" fill="#15232f" text-anchor="middle">{f"{v:.2f}".replace(".", ",")}</text>'
        for k, line in enumerate(name.split("\n")):
            g += f'<text x="{x:.1f}" y="{y(0)+18+k*14:.1f}" font-size="12.5" fill="#15232f" text-anchor="middle">{line}</text>'
    for v, lab, c in ((.16, "rastgele, tüm test 0,16", "var(--n)"), (.06, "rastgele, rutin 0,06", "var(--o)")):
        g += f'<line x1="{L}" x2="{W-6}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{c}" stroke-width="1.4" stroke-dasharray="5 4" opacity=".7"/>'
    g += "</svg>"
    return g


STEPS = [("Ham veri", "522 numune<br>3 belediye", "t"), ("Temizleme ve birleştirme", "aynı gün, aynı bölge", "t"),
         ("Özellikler", "TABAN · KALİTE<br>DAVRANIŞ", "t"), ("Model eğitimi", "LR · LightGBM<br>XGBoost · TabPFN", "n"),
         ("Kalibrasyon", "Platt · izotonik", "n"), ("Bölge-gruplu test", "72 bölge<br>bootstrap · Holm", "o"),
         ("Web uygulaması", "3 ekranlı<br>karar destek", "o")]


def flow():
    s = '<div class="flow"><div class="phases"><span class="ph t" style="flex:3">VERİ</span><span class="ph n" style="flex:2">MODEL</span><span class="ph o" style="flex:2">DEĞERLENDİRME VE ÇIKTI</span></div><div class="steps">'
    for i, (t, d, c) in enumerate(STEPS):
        s += f'<div class="step"><div class="dot {c}">{i+1}</div><div class="st">{t}</div><div class="sd">{d}</div></div>'
    return s + "</div></div>"


def photo(i, label):
    if i < len(PHOTOS):
        p = PHOTOS[i]
        return f'<figure class="ph-fig"><img src="data:image/jpeg;base64,{b64(p["file"])}" alt="{p["alt"]}"><figcaption>{p["caption"]}</figcaption></figure>'
    return f'<figure class="ph-fig"><div class="slot">Fotoğraf: {label}</div><figcaption>{label}</figcaption></figure>'


def zones_svg():
    import random
    rnd = random.Random(7)
    ids = list(range(72)); rnd.shuffle(ids); test = set(ids[:14])
    W, H, n, cols = 330, 120, 72, 18
    cw = W / cols
    g = f'<svg viewBox="0 0 {W} {H}" class="tsvg" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">'
    for k in range(n):
        x = (k % cols) * cw; y = (k // cols) * 24
        c = "var(--o)" if k in test else "var(--t)"
        g += f'<rect x="{x+2:.1f}" y="{y+2}" width="{cw-4:.1f}" height="20" rx="3" fill="{c}"/>'
    g += f'<rect x="2" y="104" width="12" height="12" rx="2" fill="var(--t)"/><text x="18" y="114" font-size="12" fill="#33424e">eğitim bölgesi (58)</text>'
    g += f'<rect x="170" y="104" width="12" height="12" rx="2" fill="var(--o)"/><text x="186" y="114" font-size="12" fill="#33424e">test bölgesi (14)</text>'
    return g + "</svg>"


def memory_svg():
    W, H = 330, 120
    g = f'<svg viewBox="0 0 {W} {H}" class="tsvg" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">'
    y = 56
    g += f'<line x1="10" x2="318" y1="{y}" y2="{y}" stroke="#9aa9b3" stroke-width="2"/>'
    g += f'<rect x="248" y="{y-30}" width="56" height="60" fill="var(--o)" opacity=".14"/>'
    pts = [(30, 1), (70, 0), (112, 0), (150, 1), (196, 0), (228, 0), (262, None), (284, None)]
    for x, v in pts:
        c = "#b8c3ca" if v is None else ("var(--o)" if v == 1 else "var(--t)")
        g += f'<circle cx="{x}" cy="{y}" r="8" fill="{c}" stroke="#fff" stroke-width="2"/>'
    g += f'<line x1="304" x2="304" y1="{y-34}" y2="{y+30}" stroke="var(--n)" stroke-width="2.5"/>'
    g += f'<text x="318" y="{y-38}" font-size="12" font-weight="700" fill="var(--n)" text-anchor="end">numune günü</text>'
    g += f'<text x="276" y="{y+44}" font-size="11.5" fill="#33424e" text-anchor="middle">son 2 gün:</text><text x="276" y="{y+58}" font-size="11.5" fill="#33424e" text-anchor="middle">sonuç yok</text>'
    g += f'<text x="120" y="{y+30}" font-size="12" fill="#33424e" text-anchor="middle">bölgenin bilinen geçmişi</text>'
    g += f'<circle cx="16" cy="16" r="6" fill="var(--t)"/><text x="26" y="20" font-size="12" fill="#33424e">uygun</text>'
    g += f'<circle cx="86" cy="16" r="6" fill="var(--o)"/><text x="96" y="20" font-size="12" fill="#33424e">uygunsuz</text>'
    return g + "</svg>"


def proto_html():
    return ('<div class="proto"><div class="pbox">Python<br><small>eğitim, kalibrasyon</small></div><span>→</span>'
            '<div class="pbox">model.json<br><small>200 ağaç, Platt</small></div><span>→</span>'
            '<div class="pbox hl">Web uygulaması<br><small>3 ekran, tarayıcıda</small></div></div>')


def yearly_chart():
    Y = [(2015,.25,.686,.655),(2016,.04,None,None),(2017,.314,.917,.708),(2018,.2,.942,.88),(2019,.172,None,None),(2020,.333,.971,.816),
         (2021,.077,.75,.854),(2022,.172,1.0,.679),(2023,.077,1.0,.98),(2024,.636,.439,.747),(2025,1.0,.757,.986)]
    W, H, L, B, T = 640, 180, 40, 28, 12
    ph = H - B - T
    y = lambda v: T + ph * (1 - v)
    gw = (W - L - 6) / len(Y)
    X = lambda i: L + gw * i + gw / 2
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">'
    for v in (0, .25, .5, .75, 1):
        g += f'<line x1="{L}" x2="{W-6}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e3e9ee"/>'
        g += f'<text x="{L-8}" y="{y(v)+4:.1f}" font-size="11" fill="#66727e" text-anchor="end">{f"{v:.2f}".replace(".", ",")}</text>'
    g += f'<line x1="{L}" x2="{W-6}" y1="{y(.5):.1f}" y2="{y(.5):.1f}" stroke="#9aa7b3" stroke-dasharray="5 4"/>'
    for i, (yr, sh, a, k) in enumerate(Y):
        g += f'<rect x="{X(i)-gw*0.32:.1f}" y="{y(sh):.1f}" width="{gw*0.64:.1f}" height="{y(0)-y(sh):.1f}" rx="2" fill="var(--tl2)"/>'
        g += f'<text x="{X(i):.1f}" y="{H-10}" font-size="11.5" fill="#15232f" text-anchor="middle">{yr}</text>'
    for idx, col in ((2, "var(--n)"), (3, "var(--o)")):
        for i in range(len(Y) - 1):
            if Y[i][idx] is not None and Y[i+1][idx] is not None:
                g += f'<line x1="{X(i):.1f}" y1="{y(Y[i][idx]):.1f}" x2="{X(i+1):.1f}" y2="{y(Y[i+1][idx]):.1f}" stroke="{col}" stroke-width="3"/>'
        for i, row in enumerate(Y):
            if row[idx] is not None:
                g += f'<circle cx="{X(i):.1f}" cy="{y(row[idx]):.1f}" r="5" fill="{col}" stroke="#fff" stroke-width="1.5"/>'
    i24 = 9
    g += f'<text x="{X(i24)-10:.1f}" y="{y(.439)+22:.1f}" font-size="12" font-weight="700" fill="var(--n)" text-anchor="end">2024: 0,44</text>'
    g += '</svg>'
    return g


credits = " · ".join(p["credit"] for p in PHOTOS) if PHOTOS else ""

import os
THEME = os.environ.get("THEME", "a")
THEMES = {
 "a": ":root { --n:#0b253a; --t:#0b96a8; --o:#f05a3c; --tl:#e4f3f5; --tl2:#d6ecf0; --bg:#eef1f3; --card:#ffffff }",
 "b": ":root { --n:#0b3954; --t:#0aa5b8; --o:#ff6b4a; --tl:#d9f3f6; --tl2:#c3ebf0; --bg:#d9f1f4; --card:#ffffff }"
      " .card { border-top: 0; border-radius: 10pt; overflow: hidden; padding-top: 0 }"
      " .hd { margin: 0 -18pt 2pt; padding: 9pt 18pt; background: var(--t) } .hd h2 { color: #fff } .badge { background: #fff; color: var(--t) }"
      " .card:nth-of-type(even) .hd { background: var(--o) } .card:nth-of-type(even) .badge { color: var(--o) }",
 "c": ":root { --n:#0e4a5c; --t:#14a3a0; --o:#f26b4f; --tl:#e2f5f3; --tl2:#cdeeea; --bg:#fff4ec; --card:#ffffff }"
      " .card { border-top: 0; border-left: 7pt solid var(--t); border-radius: 0 10pt 10pt 0 }"
      " .card:nth-of-type(even) { border-left-color: var(--o) } .card:nth-of-type(even) .badge { background: var(--t) }"
      " .hd h2 { color: var(--n) } body { background: linear-gradient(180deg, #fff4ec 0%, #e6f6f4 100%) }",
}
THEME_CSS = THEMES[THEME]
html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Poster</title><style>

@page {{ size: 500mm 700mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ width: 1417.5pt; height: 1984.5pt }}
body {{ font-family: "Liberation Sans", Arial, sans-serif; color: #15232f; background: var(--bg); font-size: 16.5pt; line-height: 1.22; -webkit-print-color-adjust: exact; print-color-adjust: exact; position: relative; overflow: hidden }}
.top {{ height: 80pt; background: #fff; display: flex; justify-content: space-between; align-items: center; padding: 0 34pt 0 28pt }}
.top img {{ height: 46pt }}
.uni {{ text-align: right; font-size: 19pt; line-height: 1.2; color: #171f26 }}
.uni b {{ display: block }}
.hero {{ position: relative; height: 252pt; background: linear-gradient(100deg, #06223a 0%, #06344a 55%, #07516a 100%); color: #fff; overflow: hidden }}
.hero h1 {{ position: absolute; left: 45pt; top: 26pt; font-size: 52pt; line-height: 1.13; font-weight: 700 }}
.hero h1 span {{ color: #ff8a6b }}
.drop {{ position: absolute; right: 56pt; top: 16pt; width: 272pt; height: 272pt }}
.waves {{ position: absolute; left: 0; bottom: 0; width: 100%; height: 46pt }}
.info {{ background: #fff; height: 58pt; display: grid; grid-template-columns: 1fr 1fr 1fr; padding: 0 34pt; align-items: center }}
.info div {{ border-left: 3pt solid var(--o); padding-left: 8pt }}
.info small {{ display: block; font-size: 11.5pt; color: var(--t); font-weight: 700 }}
.info b {{ font-size: 19pt; color: var(--n) }}
.grid {{ position: absolute; left: 34pt; right: 34pt; top: 404pt; bottom: 48pt; display: grid; grid-template-columns: 1.62fr 1fr; grid-template-rows: auto 1fr; gap: 16pt }}
.card {{ background: var(--card); border-top: 5pt solid var(--t); padding: 13pt 18pt 12pt; display: flex; flex-direction: column; gap: 8pt; min-height: 0 }}
.card.full {{ grid-column: 1 / span 2 }}
.r1 {{ grid-column: 1 / span 2; display: grid; grid-template-columns: 1fr 1fr; gap: 16pt }}
.tas {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 18pt; align-items: center }}
.hd {{ display: flex; align-items: center; gap: 12pt }}
.badge {{ width: 34pt; height: 34pt; border-radius: 50%; background: var(--o); color: #fff; font-weight: 700; font-size: 15pt; display: grid; place-items: center }}
.hd h2 {{ font-size: 30pt; color: var(--n) }}
ul.b {{ list-style: none }}
ul.b > li {{ position: relative; padding-left: 16pt; margin-bottom: 4pt }}
ul.b > li::before {{ content: ""; position: absolute; left: 0; top: 5pt; width: 8pt; height: 8pt; background: var(--t) }}
ul.sub {{ list-style: none; margin-top: 2pt }}
ul.sub li {{ padding-left: 16pt; position: relative; margin: 1pt 0 }}
ul.sub li::before {{ content: "–"; position: absolute; left: 2pt; color: var(--t) }}
.fn {{ margin-top: auto; border-top: 1pt solid #c9d3da; padding-top: 6pt; font-size: 10pt; color: #5b6b75; line-height: 1.3 }}
.region {{ display: grid; grid-template-columns: 0.8fr 1fr 1fr 1fr; gap: 10pt; align-items: end }}
.region .maps {{ display: flex; flex-direction: column; gap: 6pt }}
.map {{ width: 100%; height: auto }}
.zoom {{ width: 100%; height: auto }}
.cap {{ font-size: 11pt; color: #5b6b75 }}
.ph-fig img, .slot {{ width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 4pt; display: block }}
.slot {{ background: repeating-linear-gradient(135deg, var(--tl) 0 10pt, var(--tl2) 10pt 20pt); color: #3f6b78; font-size: 11pt; display: grid; place-items: center; text-align: center; padding: 8pt }}
.ph-fig figcaption {{ font-size: 11pt; color: #5b6b75; margin-top: 4pt }}
.flow {{ margin-top: 6pt }}
.phases {{ display: flex; gap: 8pt; margin-bottom: 14pt }}
.ph {{ color: #fff; font-size: 10.5pt; font-weight: 700; text-align: center; padding: 3pt 0; border-radius: 3pt }}
.ph.t, .dot.t {{ background: var(--t) }} .ph.n, .dot.n {{ background: var(--n) }} .ph.o, .dot.o {{ background: var(--o) }}
.steps {{ display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); position: relative }}
.steps::before {{ content: ""; position: absolute; left: 7%; right: 7%; top: 15pt; height: 2pt; background: #bccdd4 }}
.step {{ text-align: center; position: relative }}
.dot {{ width: 30pt; height: 30pt; border-radius: 50%; color: #fff; font-weight: 700; font-size: 13pt; display: grid; place-items: center; margin: 0 auto 8pt; box-shadow: 0 0 0 4pt #fff }}
.st {{ font-weight: 700; font-size: 12pt; line-height: 1.15 }}
.sd {{ font-size: 9.5pt; color: #50606c; margin-top: 4pt; line-height: 1.25 }}
.res {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18pt; align-items: start }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5pt }}
caption {{ text-align: left; font-size: 13pt; font-weight: 700; margin-bottom: 5pt }}
th {{ background: var(--t); color: #fff; text-align: right; padding: 4pt 8pt; font-size: 12.5pt }}
th:first-child, td:first-child {{ text-align: left }}
td {{ padding: 4pt 8pt; text-align: right; border-bottom: 1pt solid #e3e9ee }}
tr.hl td {{ background: var(--tl); font-weight: 700 }}
.note {{ font-size: 11.5pt; color: #5b6b75; margin-top: 5pt }}
.ctitle {{ font-size: 14pt; font-weight: 700; text-align: center }}
.legend {{ display: flex; justify-content: center; gap: 18pt; font-size: 12pt; margin: 4pt 0 0 }}
.legend i {{ display: inline-block; width: 11pt; height: 11pt; margin-right: 5pt; vertical-align: -1pt }}
.chart {{ width: 100%; height: auto }}
.stats {{ display: flex; flex-direction: column; gap: 7pt; margin-top: 16pt }}
.stat {{ border: 1pt solid #d5e2e8; border-left: 5pt solid var(--t); padding: 7pt 11pt; display: flex; flex-direction: column; gap: 2pt }}
.stat.o {{ border-left-color: var(--o) }}
.stat b {{ font-size: 22pt; color: var(--n); white-space: nowrap }}
.stat.o b {{ color: #d4472a }}
.stat span {{ font-size: 12pt; line-height: 1.25; color: #33424e }}
.shots {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10pt }}
.shots figure:first-child {{ grid-column: span 2 }}
.shots figure:first-child img {{ aspect-ratio: 16 / 5.8; object-fit: cover; object-position: top }}
.shots figure img {{ aspect-ratio: 16 / 8; object-fit: cover; object-position: top left }}
.shots figure {{ border: 1pt solid #d5e2e8; border-radius: 5pt; overflow: hidden; background: #fff }}
.shots .bar {{ height: 12pt; background: #e9eef2; display: flex; gap: 4pt; align-items: center; padding-left: 7pt }}
.shots .bar i {{ width: 5pt; height: 5pt; border-radius: 50%; background: #c3ccd3 }}
.shots img {{ width: 100%; display: block }}
.shots figcaption {{ text-align: center; font-size: 11.5pt; font-weight: 700; color: var(--t); padding: 4pt 0 }}
.key {{ border-left: 5pt solid var(--o); padding: 2pt 0 2pt 12pt; font-weight: 700; color: var(--n) }}
.tas3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 22pt }}
.tpanel {{ display: flex; flex-direction: column; gap: 6pt }}
.tt {{ font-weight: 700; font-size: 14pt; color: var(--n) }}
.tc {{ font-size: 12.5pt; color: #33424e; line-height: 1.28 }}
.tsvg {{ width: 100%; max-width: 300pt; height: auto }}
.proto {{ display: flex; align-items: center; gap: 6pt; height: 120pt }}
.proto span {{ color: var(--t); font-size: 20pt; font-weight: 700 }}
.pbox {{ flex: 1; border: 1.5pt solid var(--t); border-radius: 6pt; padding: 12pt 6pt; text-align: center; font-weight: 700; font-size: 13pt; color: var(--n); background: var(--tl) }}
.pbox small {{ font-weight: 400; font-size: 10.5pt; color: #33424e }}
.pbox.hl {{ background: var(--o); border-color: var(--o); color: #fff }}
.pbox.hl small {{ color: #fff }}
.demo {{ margin-top: auto; display: flex; gap: 12pt; align-items: center; background: var(--tl); border-radius: 6pt; padding: 10pt 14pt }}
.demo b {{ font-size: 34pt; color: var(--o); line-height: 1 }}
.demo span {{ font-size: 13pt; line-height: 1.3 }}
.side {{ display: flex; flex-direction: column; gap: 16pt; min-height: 0 }}
.grow {{ flex: 1 }}
.charts2 {{ display: flex; flex-direction: column; gap: 10pt }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; height: 34pt; background: var(--n); border-top: 4pt solid var(--o); color: #fff; font-size: 14pt; display: flex; justify-content: space-between; align-items: center; padding: 0 34pt }}
{THEME_CSS}

.r1 {{ grid-template-columns: 0.92fr 1.25fr !important }}
.card.yon {{ position: relative; overflow: hidden; border-left: 0 !important; border-radius: 12pt !important; color: #fff;
  background: linear-gradient(140deg, #0c5866 0%, #0f7479 55%, #12898a 100%); box-shadow: 0 6pt 18pt rgba(14,74,92,.28) }}
.card.yon::after {{ content: ""; position: absolute; right: -60pt; top: -60pt; width: 230pt; height: 230pt; border-radius: 50%;
  border: 2pt solid rgba(255,255,255,.10); box-shadow: 0 0 0 26pt rgba(255,255,255,.04), 0 0 0 54pt rgba(255,255,255,.03) }}
.yon > * {{ position: relative; z-index: 1 }}
.yon .hd h2 {{ color: #fff }} .yon .badge {{ background: var(--o) !important; color: #fff }}
.yon ul.b > li::before {{ background: #ffb09c; border-radius: 50% }}
.yon b {{ color: #ffd9cd }}
.yon .flow {{ margin-top: auto; background: rgba(255,255,255,.08); border: 1pt solid rgba(255,255,255,.16); border-radius: 10pt; padding: 12pt 10pt 12pt }}
.yon .ph.t {{ background: #5fd0cb; color: #073b44 }} .yon .ph.n {{ background: #fff; color: #0c5866 }} .yon .ph.o {{ background: var(--o) }}
.yon .ph {{ font-size: 11.5pt; padding: 4pt 0 }}
.yon .dot {{ width: 40pt; height: 40pt; font-size: 16pt; box-shadow: 0 0 0 4pt rgba(12,88,102,1) }}
.yon .dot.t {{ background: #5fd0cb; color: #073b44 }} .yon .dot.n {{ background: #fff; color: #0c5866 }}
.yon .steps::before {{ top: 20pt; background: rgba(255,255,255,.35) }}
.yon .st {{ color: #fff; font-size: 13pt }} .yon .sd {{ color: #cdeeea; font-size: 10.5pt }}
.yon .fn {{ color: #cdeeea; border-top-color: rgba(255,255,255,.25); margin-top: 8pt }}
.kpi {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8pt; margin-top: auto }}
.kpi div {{ display: flex; align-items: baseline; gap: 7pt; border-left: 3pt solid var(--o); padding: 1pt 0 1pt 9pt }}
.kpi b {{ font-size: 28pt; color: #fff !important; line-height: 1 }} .kpi span {{ font-size: 12pt; color: #cdeeea; line-height: 1.15 }}
.yon .flow {{ margin-top: 0 }}
</style></head><body>
<div class="top"><img src="data:image/png;base64,{b64('logo.png')}" alt="İzmir Bakırçay Üniversitesi logosu"><div class="uni"><b>İzmir Bakırçay Üniversitesi</b>Mühendislik ve Mimarlık Fakültesi<br>Bilgisayar Mühendisliği Bölümü</div></div>
<div class="hero">
<h1>İçme Suyunda Koliform Riskinin<br>Makine Öğrenmesiyle Tahmini ve<br><span>Numune Alma Politikasının Etkisi</span></h1>
<svg class="drop" viewBox="0 0 272 272" aria-hidden="true"><g fill="none" stroke="#2a8aa3" stroke-opacity=".45" stroke-width="1.5"><circle cx="136" cy="136" r="135"/><circle cx="136" cy="136" r="104"/><circle cx="136" cy="136" r="73"/></g><path d="M136 70 C150 98 176 126 176 156 A40 40 0 0 1 96 156 C96 126 122 98 136 70Z" fill="#f05a3c"/></svg>
<svg class="waves" viewBox="0 0 1417 70" preserveAspectRatio="none" aria-hidden="true"><path d="M0 34 C180 8 360 8 540 30 S900 58 1080 34 S1300 10 1417 24 V70 H0Z" fill="#0c6f86" opacity=".55"/><path d="M0 48 C200 26 400 30 600 46 S1000 66 1200 46 S1360 34 1417 40 V70 H0Z" fill="#1592a6"/></svg>
</div>
<div class="info"><div><small>Öğrenci Adı Soyadı</small><b>Afra ORDULU, Nilüfer ÖDEN</b></div><div><small>Danışman</small><b>Doç. Dr. Muhammet Emin ŞAHİN</b></div><div><small>Bölümü</small><b>Bilgisayar Mühendisliği</b></div></div>

<div class="grid">
<div class="r1">
<section class="card">
<div class="hd"><span class="badge">01</span><h2>Giriş</h2></div>
<ul class="b">
<li>İçme suyunda koliform bakteri bulunması, dağıtım şebekesinde kirlenme olabileceğini gösterir. Laboratuvar sonucu 24–48 saatte gelir (WHO, 2022)¹.</li>
<li>Projenin amacı, bir numunenin uygunsuz çıkma riskini numune alındığı anda bilinen bilgilerle tahmin etmektir.</li>
<li><b>Araştırma sorusu:</b> Modeller su kalitesi riskini mi, yoksa numune alma politikasını mı öğreniyor?</li>
<li>Kapsam: Portekiz'in kuzeyindeki 3 belediyeden 2008–2025 yıllarına ait 522 numune, 72 dağıtım bölgesi (de Castro Paula vd., 2026)².</li>
<li>Hedeflenen çıktılar:<ul class="sub"><li>Görülmemiş bölgelerde test edilmiş bir risk modeli</li><li>Gerçek oranlara uyan (kalibre) olasılıklar</li><li>Numune alma politikasının model başarısındaki payının ölçülmesi</li><li>Su idaresi için bir karar destek web uygulaması</li></ul></li>
</ul>
<div class="region">
<figure class="ph-fig">{MAP}<figcaption>Portekiz, Trás-os-Montes</figcaption></figure><figure class="ph-fig">{ZOOM}<figcaption>Çalışılan 3 belediye</figcaption></figure>
{photo(0, "Tâmega Nehri, Chaves")}
{photo(1, "Alto Rabagão Barajı, Montalegre")}
</div>
<div class="fn">¹ World Health Organization (2022). Guidelines for Drinking-Water Quality: Fourth Edition Incorporating the First and Second Addenda. Geneva: WHO.<br>² de Castro Paula, R. vd. (2026). Tech4Aqua dataset. Mendeley Data. DOI: 10.17632/wsdv84866b.1.{('<br>Fotoğraflar: ' + credits) if credits else ''}</div>
</section>

<section class="card yon">
<div class="hd"><span class="badge">02</span><h2>Yöntem</h2></div>
<ul class="b">
<li><b>Veri hazırlığı:</b> Aynı gün aynı bölgeden alınan numuneler birleştirildi, veri setindeki bir etiketleme hatası düzeltildi, numuneden önceki günlerin hava verisi eklendi.</li>
<li><b>Özellik grupları:</b> TABAN (klor, hava, takvim; 17 özellik), KALİTE (bölgenin geçmiş klor ve laboratuvar sonuçları), DAVRANIŞ (geçmiş numune sayısı, sıklık, son numuneden geçen gün). Laboratuvar sonucu geç geldiği için bölge belleği 2 gün gecikmeli kuruldu.</li>
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost ve TabPFN⁴. Ağaç modellerine Platt ve izotonik kalibrasyon uygulandı.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 katlı doğrulama (test bölgeleri eğitimde hiç yok), ileri zincir (önceki yıllarla eğit, sonraki yılı test et) ve 7/14/30 günlük olay gruplaması. Güven aralıkları bölge düzeyinde bootstrap ile, karşılaştırmalar Holm düzeltmesiyle hesaplandı.</li>
<li><b>Yazılımlar:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React ve TypeScript.</li>
</ul>
<div class="kpi"><div><b>17</b><span>TABAN özelliği</span></div><div><b>5</b><span>karşılaştırılan model</span></div><div><b>3</b><span>doğrulama şeması</span></div><div><b>72</b><span>bölgeyle gruplu test</span></div></div>
{flow()}
<div class="fn">³ Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 3146-3154.<br>⁴ Hollmann, N. vd. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637, 319-326.</div>
</section>
</div>
<section class="card res4">
<div class="hd"><span class="badge">04</span><h2>Deneysel Sonuçlar</h2></div>
<div class="charts2">
<div><div class="ctitle">Model başarısı: tüm test ve rutin numuneler (PR-AUC)</div>
<div class="legend"><span><i style="background:var(--n)"></i>Tüm test</span><span><i style="background:var(--o)"></i>Rutin numuneler</span><span style="color:#5b6b75">Kesikli: rastgele tahmin</span></div>
{chart()}</div>
<div><div class="ctitle">Yıllara göre başarı ve soruşturma payı (ROC-AUC)</div>
<div class="legend"><span><i style="background:var(--n)"></i>LightGBM</span><span><i style="background:var(--o)"></i>Yalnız klor</span><span><i style="background:var(--tl2)"></i>Soruşturma payı</span></div>
{yearly_chart()}</div>
</div>
<div class="res">
<div>
<table><caption>Tablo: Bölge-gruplu test, tam bellek</caption>
<thead><tr><th>Model</th><th>ROC-AUC</th><th>PR-AUC</th><th>Rutin PR-AUC</th><th>ECE</th></tr></thead>
<tbody>
<tr><td>Yalnız klor</td><td>0,72</td><td>0,28</td><td>0,27</td><td>-</td></tr>
<tr><td>Lojistik regresyon</td><td>0,86</td><td>0,55</td><td>0,34</td><td>0,27</td></tr>
<tr><td>LightGBM</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr class="hl"><td>LightGBM + Platt</td><td>0,87</td><td>0,60</td><td>0,27</td><td>0,04</td></tr>
<tr><td>XGBoost</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr><td>TabPFN</td><td>0,88</td><td>0,59</td><td>0,34</td><td>0,03</td></tr>
</tbody></table>
<p class="note">Rastgele tahminin PR-AUC değeri tüm testte 0,16, rutin numunelerde 0,06.</p>
</div>
<div class="stats">
<div class="stat"><b>%6,4 → %43,2</b><span>Uygunsuzluk oranı rutin numunelerde %6,4, soruşturma numunelerinde %43,2. Numune türü tek başına ROC-AUC 0,76 veriyor.</span></div>
<div class="stat"><b>0,995</b><span>Örnekleme davranışı özellikleri numune türünü ROC-AUC 0,995 ile tahmin ediyor.</span></div>
<div class="stat o"><b>0,44 &lt; 0,75</b><span>2024'te 42 soruşturmanın yalnızca 2'si uygunsuz çıktı; LightGBM klor kuralının altına düştü.</span></div>
</div>
</div>
<ul class="b">
<li>Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Kalibrasyon, olasılık hatasını (ECE) 0,10'dan 0,03–0,04'e indirdi.</li>
</ul>
</section>
<div class="side">
<section class="card">
<div class="hd"><span class="badge">03</span><h2>Tasarım</h2></div>
<ul class="b">
<li>Model, tarayıcıda çalışan bir risk izleme ve karar destek uygulamasına (React, TypeScript) aktarıldı; Python ile aynı olasılığı verdiği otomatik bir testle doğrulandı.</li>
<li>3 ekran: Genel bakış, Risk ve Model. Her tahminde riski artıran ve azaltan bilgiler gösteriliyor.</li>
</ul>
<div class="shots">
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_genel.jpg')}" alt="Genel bakış ekranı"><figcaption>Genel bakış</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_risk.jpg')}" alt="Risk ekranı"><figcaption>Risk</figcaption></figure>
<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64('s_model.jpg')}" alt="Model ekranı"><figcaption>Model</figcaption></figure>
</div>
</section>
<section class="card grow">
<div class="hd"><span class="badge">05</span><h2>Sonuç</h2></div>
<p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<ul class="b">
<li>Rutin izlemede beklenecek başarı yalnız klor kuralı düzeyinde; bellekli modeller soruşturma sürecindeki takip numunelerini önceliklendirmede daha yararlı. Politika değişirse (2024) model yeniden değerlendirilmeli.</li>
<li><b>Zorluklar:</b> Veri küçük, rutin izleme yalnızca 7 bölgede; soruşturma nedenleri kayıtlı değil.</li>
<li><b>Gelecek çalışmalar:</b> Daha çok belediye, soruşturma nedenlerinin kaydı, şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>
</section>
</div>
</div>
<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>
</body></html>"""
(D / f"poster_F.html").write_text(html)
print("ok", len(html))
