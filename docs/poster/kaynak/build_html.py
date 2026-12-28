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
    W, H, L, B, T = 640, 126, 40, 40, 16
    ph = H - B - T
    y = lambda v: T + ph * (1 - v / 0.7)
    g = f'<svg viewBox="0 0 {W} {H}" class="chart" xmlns="http://www.w3.org/2000/svg" font-family="Liberation Sans">'
    for v in (0, .2, .4, .6):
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
    W, H, L, B, T = 640, 138, 40, 28, 12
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
 "e": ":root { --n:#0b5f73; --t:#0b96a8; --o:#f05a3c; --tl:#e2f3f6; --tl2:#cbe9ee; --bg:#e9f1f4; --card:#ffffff; --nv:#0c2c42 }"
      " .hero { background: linear-gradient(100deg,#074a5c 0%,#09687d 50%,#0c8ba2 100%) }"
      " .hero h1 span { color: #ffab92 } .drop g { stroke: #8fdbe5 }"
      " .info b { color: #15232f } .hd h2 { color: #15232f }"
      " tbody tr:nth-child(even) td { background: #f1f8fa } tr.hl td { background: var(--tl2) }"
      " .stat { border: 0; padding: 9pt 12pt; border-radius: 3pt }"
      " .stats .stat:nth-child(1) { background: var(--tl) } .stats .stat:nth-child(1) b { color: var(--n) }"
      " .stats .stat:nth-child(2) { background: var(--nv) } .stats .stat:nth-child(2) b { color: #7fe0ea } .stats .stat:nth-child(2) span { color: #fff }"
      " .stats .stat.o { background: var(--o) } .stats .stat.o b, .stats .stat.o span { color: #fff }"
      " .tasc { background: linear-gradient(160deg,#09687d 0%,#0b8aa1 100%); border-top-color: var(--o); color: #fff }"
      " .tasc .hd h2 { color: #fff } .tasc ul.b > li::before { background: #9fe6ee }"
      " .tasc .shots figure { border: 0; box-shadow: 0 3pt 10pt rgba(0,0,0,.25) } .tasc .shots figcaption { color: var(--n) }"
      " .key { background: var(--nv); color: #fff; border-left: 0; border-top: 5pt solid var(--o); padding: 11pt 15pt; font-size: 18pt }"
      " .rq::before { background: var(--o) !important } .rq b { color: #d4472a }",
 "d": ':root { --n:#0d3b4f; --t:#0a9bb0; --o:#f2684a; --tl:#e3f5f7; --tl2:#bfe8ee; --bg:#d6eff2; --card:#ffffff } body { font-family: Inter, \'Liberation Sans\', sans-serif; background: linear-gradient(170deg,#9fdbe4 0%,#c4eaef 38%,#f3dcd2 78%,#f8cdbd 100%) } body::before { content:\'\'; position:absolute; inset:0; background-image:url("data:image/svg+xml;charset=utf-8,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%220%200%201418%201985%22%20preserveAspectRatio%3D%22none%22%3E%3Cpath%20d%3D%22M0%2040%20L0%2040.0%20L60%2047.6%20L120%2050.5%20L180%2048.3%20L240%2045.3%20L300%2045.7%20L360%2049.3%20L420%2051.7%20L480%2048.8%20L540%2041.2%20L600%2033.6%20L660%2030.8%20L720%2032.8%20L780%2035.2%20L840%2034.1%20L900%2030.0%20L960%2027.3%20L1020%2030.1%20L1080%2037.7%20L1140%2045.1%20L1200%2047.8%20L1260%2046.0%20L1320%2044.1%20L1380%2045.8%20L1440%2050.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%2084%20L0%2095.3%20L60%2099.3%20L120%2097.5%20L180%2093.8%20L240%2092.7%20L300%2094.6%20L360%2095.9%20L420%2092.0%20L480%2083.3%20L540%2074.3%20L600%2070.2%20L660%2071.5%20L720%2074.5%20L780%2074.8%20L840%2072.0%20L900%2070.5%20L960%2074.2%20L1020%2083.0%20L1080%2091.9%20L1140%2096.2%20L1200%2095.2%20L1260%2092.9%20L1320%2093.5%20L1380%2097.0%20L1440%2099.0%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20128%20L0%20147.0%20L60%20144.8%20L120%20139.9%20L180%20137.0%20L240%20137.3%20L300%20137.6%20L360%20133.4%20L420%20124.3%20L480%20114.9%20L540%20110.3%20L600%20111.9%20L660%20116.0%20L720%20117.9%20L780%20116.8%20L840%20116.2%20L900%20120.5%20L960%20129.7%20L1020%20139.4%20L1080%20144.2%20L1140%20143.1%20L1200%20139.8%20L1260%20138.9%20L1320%20140.8%20L1380%20141.8%20L1440%20137.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20172%20L0%20188.8%20L60%20182.6%20L120%20178.2%20L180%20177.6%20L240%20177.7%20L300%20174.2%20L360%20166.1%20L420%20157.3%20L480%20153.1%20L540%20155.4%20L600%20160.8%20L660%20164.4%20L720%20164.4%20L780%20164.0%20L840%20167.7%20L900%20176.2%20L960%20185.4%20L1020%20189.8%20L1080%20188.0%20L1140%20183.4%20L1200%20180.8%20L1260%20181.5%20L1320%20182.2%20L1380%20178.4%20L1440%20169.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20216%20L0%20222.9%20L60%20217.9%20L120%20217.1%20L180%20218.2%20L240%20216.4%20L300%20210.1%20L360%20202.6%20L420%20199.2%20L480%20202.2%20L540%20208.4%20L600%20212.8%20L660%20213.0%20L720%20211.9%20L780%20214.0%20L840%20220.8%20L900%20228.7%20L960%20232.3%20L1020%20229.8%20L1080%20224.1%20L1140%20220.4%20L1200%20220.7%20L1260%20221.9%20L1320%20219.6%20L1380%20212.5%20L1440%20204.3%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20260%20L0%20258.0%20L60%20257.8%20L120%20260.2%20L180%20260.5%20L240%20256.2%20L300%20250.0%20L360%20247.1%20L420%20250.1%20L480%20256.5%20L540%20261.0%20L600%20260.9%20L660%20258.5%20L720%20258.6%20L780%20263.3%20L840%20269.8%20L900%20272.8%20L960%20270.0%20L1020%20263.9%20L1080%20259.9%20L1140%20260.4%20L1200%20262.9%20L1260%20262.5%20L1320%20257.3%20L1380%20250.5%20L1440%20247.4%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20304%20L0%20300.1%20L60%20303.6%20L120%20305.4%20L180%20302.7%20L240%20297.3%20L300%20294.4%20L360%20297.0%20L420%20303.1%20L480%20307.5%20L540%20307.0%20L600%20303.6%20L660%20302.0%20L720%20305.2%20L780%20310.8%20L840%20313.7%20L900%20311.1%20L960%20305.2%20L1020%20301.1%20L1080%20301.9%20L1140%20305.3%20L1200%20306.5%20L1260%20303.0%20L1320%20297.2%20L1380%20294.2%20L1440%20296.9%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20348%20L0%20346.6%20L60%20349.3%20L120%20347.5%20L180%20342.6%20L240%20339.5%20L300%20341.7%20L360%20347.7%20L420%20352.5%20L480%20352.3%20L540%20348.7%20L600%20346.3%20L660%20348.6%20L720%20353.7%20L780%20356.8%20L840%20354.5%20L900%20348.5%20L960%20344.1%20L1020%20344.4%20L1080%20348.1%20L1140%20350.1%20L1200%20347.5%20L1260%20342.1%20L1320%20339.0%20L1380%20341.4%20L1440%20347.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20392%20L0%20390.7%20L60%20389.7%20L120%20385.4%20L180%20382.5%20L240%20384.9%20L300%20391.5%20L360%20397.4%20L420%20398.5%20L480%20395.4%20L540%20392.8%20L600%20394.4%20L660%20399.1%20L720%20402.1%20L780%20399.6%20L840%20393.1%20L900%20387.4%20L960%20386.5%20L1020%20389.5%20L1080%20391.7%20L1140%20389.6%20L1200%20384.5%20L1260%20381.5%20L1320%20383.9%20L1380%20390.4%20L1440%20395.8%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20436%20L0%20430.4%20L60%20427.3%20L120%20425.3%20L180%20428.5%20L240%20436.3%20L300%20443.8%20L360%20446.4%20L420%20444.1%20L480%20441.3%20L540%20442.0%20L600%20445.6%20L660%20447.9%20L720%20444.7%20L780%20436.9%20L840%20429.5%20L900%20426.9%20L960%20429.0%20L1020%20431.2%20L1080%20429.9%20L1140%20425.6%20L1200%20423.1%20L1260%20426.3%20L1320%20434.0%20L1380%20441.2%20L1440%20443.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20480%20L0%20470.5%20L60%20469.8%20L120%20473.9%20L180%20482.7%20L240%20491.5%20L300%20495.2%20L360%20493.3%20L420%20489.7%20L480%20488.9%20L540%20491.0%20L600%20492.1%20L660%20487.9%20L720%20479.0%20L780%20470.1%20L840%20466.3%20L900%20467.8%20L960%20470.6%20L1020%20470.5%20L1080%20467.7%20L1140%20466.3%20L1200%20470.3%20L1260%20479.3%20L1320%20488.1%20L1380%20492.1%20L1440%20490.9%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20524%20L0%20516.5%20L60%20520.9%20L120%20529.8%20L180%20538.9%20L240%20542.9%20L300%20540.6%20L360%20535.7%20L420%20533.1%20L480%20533.6%20L540%20533.8%20L600%20529.3%20L660%20520.1%20L720%20510.7%20L780%20506.4%20L840%20508.1%20L900%20512.1%20L960%20513.8%20L1020%20512.5%20L1080%20512.0%20L1140%20516.6%20L1200%20526.0%20L1260%20535.5%20L1320%20540.1%20L1380%20538.9%20L1440%20535.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20568%20L0%20567.8%20L60%20575.7%20L120%20584.0%20L180%20587.5%20L240%20584.4%20L300%20578.4%20L360%20574.3%20L420%20573.8%20L480%20573.9%20L540%20570.2%20L600%20561.8%20L660%20553.1%20L720%20549.2%20L780%20551.8%20L840%20557.1%20L900%20560.3%20L960%20560.1%20L1020%20559.8%20L1080%20563.8%20L1140%20572.5%20L1200%20581.5%20L1260%20585.7%20L1320%20583.7%20L1380%20579.2%20L1440%20576.8%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20612%20L0%20619.1%20L60%20626.1%20L120%20628.9%20L180%20625.3%20L240%20618.6%20L300%20613.9%20L360%20613.4%20L420%20614.4%20L480%20612.4%20L540%20605.9%20L600%20598.4%20L660%20595.3%20L720%20598.5%20L780%20604.7%20L840%20608.8%20L900%20608.8%20L960%20607.7%20L1020%20610.1%20L1080%20617.0%20L1140%20624.8%20L1200%20628.2%20L1260%20625.4%20L1320%20619.8%20L1380%20616.4%20L1440%20616.9%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20656%20L0%20666.2%20L60%20668.7%20L120%20665.3%20L180%20658.6%20L240%20654.0%20L300%20654.1%20L360%20656.5%20L420%20656.5%20L480%20652.0%20L540%20645.8%20L600%20643.2%20L660%20646.5%20L720%20652.8%20L780%20657.0%20L840%20656.6%20L900%20654.2%20L960%20654.5%20L1020%20659.5%20L1080%20666.0%20L1140%20668.7%20L1200%20665.6%20L1260%20659.6%20L1320%20655.9%20L1380%20656.7%20L1440%20659.1%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20700%20L0%20709.3%20L60%20706.5%20L120%20700.2%20L180%20695.8%20L240%20696.4%20L300%20699.9%20L360%20701.5%20L420%20698.5%20L480%20693.1%20L540%20690.4%20L600%20693.3%20L660%20699.4%20L720%20703.5%20L780%20702.8%20L840%20699.3%20L900%20698.0%20L960%20701.4%20L1020%20707.0%20L1080%20709.7%20L1140%20706.8%20L1200%20700.9%20L1260%20697.1%20L1320%20698.1%20L1380%20701.6%20L1440%20702.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20744%20L0%20749.8%20L60%20743.7%20L120%20738.9%20L180%20739.1%20L240%20742.9%20L300%20745.3%20L360%20743.2%20L420%20738.3%20L480%20735.4%20L540%20737.9%20L600%20744.0%20L660%20748.5%20L720%20748.1%20L780%20744.4%20L840%20742.3%20L900%20744.8%20L960%20750.0%20L1020%20752.9%20L1080%20750.3%20L1140%20744.3%20L1200%20740.0%20L1260%20740.7%20L1320%20744.3%20L1380%20746.1%20L1440%20743.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20788%20L0%20787.5%20L60%20781.7%20L120%20780.7%20L180%20784.0%20L240%20786.8%20L300%20785.4%20L360%20781.0%20L420%20778.4%20L480%20781.1%20L540%20787.8%20L600%20793.5%20L660%20794.3%20L720%20791.2%20L780%20788.8%20L840%20790.7%20L900%20795.5%20L960%20798.2%20L1020%20795.5%20L1080%20788.8%20L1140%20783.3%20L1200%20782.7%20L1260%20785.7%20L1320%20787.7%20L1380%20785.3%20L1440%20780.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20832%20L0%20822.8%20L60%20820.5%20L120%20823.2%20L180%20826.4%20L240%20826.2%20L300%20822.9%20L360%20821.1%20L420%20824.6%20L480%20832.6%20L540%20839.9%20L600%20842.3%20L660%20839.9%20L720%20837.3%20L780%20838.2%20L840%20842.0%20L900%20844.0%20L960%20840.5%20L1020%20832.6%20L1080%20825.4%20L1140%20823.1%20L1200%20825.2%20L1260%20827.2%20L1320%20825.6%20L1380%20821.2%20L1440%20819.0%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%20876%20L0%20859.6%20L60%20862.1%20L120%20866.3%20L180%20867.8%20L240%20866.2%20L300%20865.6%20L360%20870.0%20L420%20879.0%20L480%20887.7%20L540%20891.1%20L600%20889.1%20L660%20885.6%20L720%20885.1%20L780%20887.4%20L840%20888.2%20L900%20883.8%20L960%20874.7%20L1020%20866.0%20L1080%20862.4%20L1140%20864.0%20L1200%20866.7%20L1260%20866.3%20L1320%20863.3%20L1380%20862.1%20L1440%20866.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20920%20L0%20903.3%20L60%20908.9%20L120%20912.1%20L180%20912.1%20L240%20912.3%20L300%20917.0%20L360%20926.1%20L420%20935.1%20L480%20938.8%20L540%20936.3%20L600%20931.6%20L660%20929.2%20L720%20929.9%20L780%20930.0%20L840%20925.2%20L900%20915.7%20L960%20906.5%20L1020%20902.5%20L1080%20904.4%20L1140%20908.3%20L1200%20909.7%20L1260%20908.2%20L1320%20907.9%20L1380%20912.7%20L1440%20922.3%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%20964%20L0%20954.7%20L60%20959.3%20L120%20960.1%20L180%20960.2%20L240%20963.9%20L300%20972.0%20L360%20980.2%20L420%20983.4%20L480%20980.1%20L540%20974.1%20L600%20970.3%20L660%20970.1%20L720%20970.1%20L780%20966.1%20L840%20957.6%20L900%20948.9%20L960%20945.4%20L1020%20948.1%20L1080%20953.3%20L1140%20956.3%20L1200%20955.8%20L1260%20955.6%20L1320%20959.9%20L1380%20968.7%20L1440%20977.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201008%20L0%201007.6%20L60%201008.2%20L120%201007.2%20L180%201009.1%20L240%201015.3%20L300%201022.2%20L360%201024.7%20L420%201021.0%20L480%201014.3%20L540%201009.8%20L600%201009.6%20L660%201010.7%20L720%201008.4%20L780%201001.7%20L840%20994.3%20L900%20991.5%20L960%20994.9%20L1020%201001.0%20L1080%201004.8%20L1140%201004.6%20L1200%201003.5%20L1260%201006.1%20L1320%201013.3%20L1380%201021.0%20L1440%201024.0%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201052%20L0%201055.0%20L60%201052.4%20L120%201052.3%20L180%201056.5%20L240%201062.4%20L300%201064.6%20L360%201060.9%20L420%201054.3%20L480%201050.0%20L540%201050.3%20L600%201052.8%20L660%201052.6%20L720%201047.8%20L780%201041.7%20L840%201039.3%20L900%201042.8%20L960%201049.1%20L1020%201053.0%20L1080%201052.4%20L1140%201049.9%20L1200%201050.5%20L1260%201055.7%20L1320%201062.1%20L1380%201064.6%20L1440%201061.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201096%20L0%201096.6%20L60%201094.9%20L120%201097.7%20L180%201102.9%20L240%201105.3%20L300%201102.2%20L360%201096.0%20L420%201091.8%20L480%201092.6%20L540%201096.2%20L600%201097.6%20L660%201094.3%20L720%201088.9%20L780%201086.5%20L840%201089.6%20L900%201095.7%20L960%201099.5%20L1020%201098.5%20L1080%201095.0%20L1140%201094.0%20L1200%201097.6%20L1260%201103.2%20L1320%201105.6%20L1380%201102.5%20L1440%201096.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201140%20L0%201138.9%20L60%201140.9%20L120%201145.7%20L180%201148.3%20L240%201145.6%20L300%201139.4%20L360%201134.9%20L420%201135.4%20L480%201139.2%20L540%201141.4%20L600%201139.0%20L660%201134.0%20L720%201131.3%20L780%201134.1%20L840%201140.3%20L900%201144.6%20L960%201143.9%20L1020%201140.1%20L1080%201138.3%20L1140%201141.1%20L1200%201146.3%20L1260%201148.9%20L1320%201146.1%20L1380%201140.0%20L1440%201136.0%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201184%20L0%201186.6%20L60%201190.7%20L120%201193.1%20L180%201190.1%20L240%201183.3%20L300%201177.6%20L360%201176.9%20L420%201180.2%20L480%201182.8%20L540%201181.1%20L600%201176.6%20L660%201174.2%20L720%201177.2%20L780%201184.1%20L840%201189.6%20L900%201190.1%20L960%201187.0%20L1020%201184.8%20L1080%201187.0%20L1140%201191.8%20L1200%201194.4%20L1260%201191.3%20L1320%201184.5%20L1380%201179.2%20L1440%201178.9%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201228%20L0%201236.4%20L60%201237.8%20L120%201233.9%20L180%201225.9%20L240%201218.7%20L300%201216.6%20L360%201219.4%20L420%201222.4%20L480%201221.9%20L540%201218.5%20L600%201216.9%20L660%201220.8%20L720%201228.9%20L780%201236.1%20L840%201238.2%20L900%201235.7%20L960%201233.3%20L1020%201234.5%20L1080%201238.4%20L1140%201240.2%20L1200%201236.4%20L1260%201228.3%20L1320%201221.2%20L1380%201219.2%20L1440%201221.4%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201272%20L0%201280.6%20L60%201276.0%20L120%201267.0%20L180%201258.6%20L240%201255.7%20L300%201258.4%20L360%201262.4%20L420%201263.6%20L480%201261.8%20L540%201261.4%20L600%201266.2%20L660%201275.3%20L720%201283.9%20L780%201287.0%20L840%201284.8%20L900%201281.6%20L960%201281.3%20L1020%201283.7%20L1080%201284.4%20L1140%201279.6%20L1200%201270.4%20L1260%201261.8%20L1320%201258.5%20L1380%201260.2%20L1440%201262.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201316%20L0%201316.8%20L60%201307.8%20L120%201299.4%20L180%201296.3%20L240%201299.6%20L300%201305.0%20L360%201308.0%20L420%201307.8%20L480%201308.2%20L540%201313.1%20L600%201322.4%20L660%201331.3%20L720%201334.7%20L780%201332.0%20L840%201327.4%20L900%201325.4%20L960%201326.2%20L1020%201326.1%20L1080%201321.0%20L1140%201311.4%20L1200%201302.3%20L1260%201298.6%20L1320%201300.7%20L1380%201304.4%20L1440%201305.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201360%20L0%201350.4%20L60%201342.8%20L120%201340.3%20L180%201344.3%20L240%201351.0%20L300%201355.3%20L360%201355.8%20L420%201356.0%20L480%201360.0%20L540%201368.2%20L600%201376.4%20L660%201379.2%20L720%201375.8%20L780%201369.9%20L840%201366.4%20L900%201366.4%20L960%201366.3%20L1020%201362.0%20L1080%201353.3%20L1140%201344.8%20L1200%201341.5%20L1260%201344.5%20L1320%201349.6%20L1380%201352.2%20L1440%201351.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201404%20L0%201389.3%20L60%201387.4%20L120%201391.8%20L180%201398.9%20L240%201403.6%20L300%201404.0%20L360%201403.0%20L420%201405.1%20L480%201411.5%20L540%201418.4%20L600%201420.6%20L660%201416.6%20L720%201410.0%20L780%201405.9%20L840%201405.9%20L900%201406.9%20L960%201404.3%20L1020%201397.4%20L1080%201390.2%20L1140%201387.7%20L1200%201391.3%20L1260%201397.3%20L1320%201400.8%20L1380%201400.3%20L1440%201399.3%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201448%20L0%201435.8%20L60%201439.8%20L120%201446.7%20L180%201451.1%20L240%201450.7%20L300%201448.2%20L360%201448.2%20L420%201452.7%20L480%201458.5%20L540%201460.5%20L600%201456.6%20L660%201450.0%20L720%201446.0%20L780%201446.6%20L840%201449.1%20L900%201448.6%20L960%201443.6%20L1020%201437.5%20L1080%201435.5%20L1140%201439.2%20L1200%201445.4%20L1260%201449.0%20L1320%201448.1%20L1380%201445.7%20L1440%201446.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201492%20L0%201486.4%20L60%201492.7%20L120%201496.8%20L180%201496.0%20L240%201492.3%20L300%201490.8%20L360%201493.9%20L420%201499.1%20L480%201501.3%20L540%201497.9%20L600%201491.7%20L660%201487.8%20L720%201488.9%20L780%201492.5%20L840%201493.6%20L900%201490.1%20L960%201484.7%20L1020%201482.5%20L1080%201485.9%20L1140%201492.0%20L1200%201495.5%20L1260%201494.2%20L1320%201490.7%20L1380%201489.9%20L1440%201493.9%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201536%20L0%201537.2%20L60%201541.7%20L120%201541.1%20L180%201537.2%20L240%201534.9%20L300%201537.2%20L360%201542.0%20L420%201544.4%20L480%201541.4%20L540%201535.1%20L600%201530.8%20L660%201531.6%20L720%201535.4%20L780%201537.4%20L840%201534.7%20L900%201529.7%20L960%201527.3%20L1020%201530.4%20L1080%201536.5%20L1140%201540.6%20L1200%201539.6%20L1260%201535.9%20L1320%201534.3%20L1380%201537.3%20L1440%201542.6%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201580%20L0%201587.3%20L60%201587.8%20L120%201584.3%20L180%201581.5%20L240%201582.9%20L300%201587.1%20L360%201589.2%20L420%201586.0%20L480%201579.0%20L540%201573.5%20L600%201573.1%20L660%201576.4%20L720%201578.8%20L780%201576.8%20L840%201572.3%20L900%201570.1%20L960%201573.4%20L1020%201580.4%20L1080%201585.7%20L1140%201586.0%20L1200%201582.7%20L1260%201580.9%20L1320%201583.3%20L1380%201588.2%20L1440%201590.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201624%20L0%201636.4%20L60%201633.2%20L120%201629.7%20L180%201629.8%20L240%201632.7%20L300%201633.9%20L360%201629.8%20L420%201621.6%20L480%201614.5%20L540%201612.7%20L600%201615.6%20L660%201618.4%20L720%201617.6%20L780%201614.2%20L840%201612.8%20L900%201617.0%20L960%201625.2%20L1020%201632.2%20L1080%201634.0%20L1140%201631.5%20L1200%201629.3%20L1260%201630.8%20L1320%201634.8%20L1380%201636.4%20L1440%201632.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201668%20L0%201681.9%20L60%201677.2%20L120%201675.5%20L180%201676.7%20L240%201676.8%20L300%201671.8%20L360%201662.7%20L420%201654.5%20L480%201651.8%20L540%201654.6%20L600%201658.5%20L660%201659.3%20L720%201657.5%20L780%201657.3%20L840%201662.3%20L900%201671.6%20L960%201680.0%20L1020%201682.9%20L1080%201680.6%20L1140%201677.5%20L1200%201677.6%20L1260%201680.1%20L1320%201680.6%20L1380%201675.5%20L1440%201666.1%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201712%20L0%201722.0%20L60%201718.5%20L120%201718.3%20L180%201717.6%20L240%201712.6%20L300%201703.5%20L360%201695.2%20L420%201692.5%20L480%201695.9%20L540%201701.2%20L600%201703.9%20L660%201703.5%20L720%201704.0%20L780%201709.3%20L840%201718.7%20L900%201727.4%20L960%201730.5%20L1020%201727.7%20L1080%201723.3%20L1140%201721.5%20L1200%201722.5%20L1260%201722.3%20L1320%201716.9%20L1380%201707.1%20L1440%201698.2%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201756%20L0%201759.0%20L60%201758.2%20L120%201758.0%20L180%201754.1%20L240%201746.2%20L300%201738.6%20L360%201736.5%20L420%201740.7%20L480%201747.2%20L540%201751.2%20L600%201751.5%20L660%201751.8%20L720%201756.1%20L780%201764.5%20L840%201772.5%20L900%201775.1%20L960%201771.4%20L1020%201765.6%20L1080%201762.4%20L1140%201762.6%20L1200%201762.5%20L1260%201757.9%20L1320%201749.0%20L1380%201740.7%20L1440%201737.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201800%20L0%201798.4%20L60%201799.5%20L120%201797.6%20L180%201791.6%20L240%201785.2%20L300%201783.6%20L360%201788.2%20L420%201795.2%20L480%201799.6%20L540%201799.7%20L600%201798.7%20L660%201801.1%20L720%201807.7%20L780%201814.5%20L840%201816.4%20L900%201812.2%20L960%201805.7%20L1020%201801.9%20L1080%201802.1%20L1140%201803.1%20L1200%201800.3%20L1260%201793.2%20L1320%201786.1%20L1380%201783.9%20L1440%201787.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201844%20L0%201843.0%20L60%201843.1%20L120%201838.9%20L180%201833.4%20L240%201831.9%20L300%201836.2%20L360%201843.0%20L420%201847.1%20L480%201846.4%20L540%201843.9%20L600%201844.2%20L660%201848.9%20L720%201854.7%20L780%201856.3%20L840%201852.2%20L900%201845.7%20L960%201842.0%20L1020%201842.9%20L1080%201845.3%20L1140%201844.6%20L1200%201839.4%20L1260%201833.4%20L1320%201831.6%20L1380%201835.6%20L1440%201841.7%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201888%20L0%201888.9%20L60%201885.9%20L120%201881.0%20L180%201879.1%20L240%201882.6%20L300%201889.0%20L360%201892.8%20L420%201891.7%20L480%201888.0%20L540%201886.8%20L600%201890.2%20L660%201895.3%20L720%201897.2%20L780%201893.6%20L840%201887.4%20L900%201883.8%20L960%201885.2%20L1020%201888.7%20L1080%201889.6%20L1140%201885.8%20L1200%201880.5%20L1260%201878.6%20L1320%201882.2%20L1380%201888.2%20L1440%201891.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3Cpath%20d%3D%22M0%201932%20L0%201930.8%20L60%201926.1%20L120%201924.0%20L180%201927.2%20L240%201933.5%20L300%201937.7%20L360%201936.9%20L420%201933.0%20L480%201930.9%20L540%201933.4%20L600%201938.3%20L660%201940.4%20L720%201937.2%20L780%201930.9%20L840%201926.8%20L900%201927.8%20L960%201931.7%20L1020%201933.4%20L1080%201930.4%20L1140%201925.4%20L1200%201923.3%20L1260%201926.6%20L1320%201932.8%20L1380%201936.6%20L1440%201935.4%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%201976%20L0%201969.3%20L60%201967.4%20L120%201970.9%20L180%201978.0%20L240%201983.4%20L300%201983.7%20L360%201980.1%20L420%201977.5%20L480%201979.2%20L540%201983.5%20L600%201985.3%20L660%201981.8%20L720%201974.7%20L780%201969.4%20L840%201969.2%20L900%201972.6%20L960%201974.7%20L1020%201972.5%20L1080%201967.9%20L1140%201966.0%20L1200%201969.6%20L1260%201976.6%20L1320%201981.7%20L1380%201981.8%20L1440%201978.5%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.1%22%20stroke-width%3D%221.6%22/%3E%3Cpath%20d%3D%22M0%202020%20L0%202011.4%20L60%202015.7%20L120%202023.9%20L180%202030.8%20L240%202032.3%20L300%202029.0%20L360%202025.7%20L420%202026.1%20L480%202029.1%20L540%202030.1%20L600%202025.6%20L660%202017.3%20L720%202010.4%20L780%202008.8%20L840%202011.7%20L900%202014.4%20L960%202013.3%20L1020%202009.8%20L1080%202008.7%20L1140%202013.1%20L1200%202021.5%20L1260%202028.3%20L1320%202029.9%20L1380%202027.3%20L1440%202025.3%22%20fill%3D%22none%22%20stroke%3D%22%230a9bb0%22%20stroke-opacity%3D%220.18%22%20stroke-width%3D%222.4%22/%3E%3C/svg%3E"); background-size:100% 100%; z-index:0 } .top, .hero, .info, .grid, .foot { position: relative; z-index: 1 } .grid { position: absolute } .hero { background: linear-gradient(112deg,#0b7f96 0%,#0a9bb0 48%,#2b86c9 100%) } .hero h1 { font-family: Montserrat, Inter, sans-serif; font-weight: 800; letter-spacing: -0.5pt } .hero h1 span { color: #ffd0c2 } .card { border-top: 0; border-radius: 16pt; background: rgba(255,255,255,.88); box-shadow: 0 6pt 22pt rgba(13,59,79,.14); backdrop-filter: blur(2px) } .stat, table, .shots figure { background: #fff } .hd h2 { font-family: Montserrat, Inter, sans-serif; font-weight: 800; letter-spacing: -0.3pt } .badge { background: linear-gradient(135deg,#f2684a,#ff9a6b); font-family: Montserrat, Inter, sans-serif; font-weight: 800; box-shadow: 0 3pt 8pt rgba(242,104,74,.35) } ul.b > li::before { border-radius: 50% } th { background: var(--t); font-size: 11.5pt; white-space: nowrap; padding: 4pt 6pt } .info { background: rgba(255,255,255,.92) } .info div { border-left-color: var(--t) } .foot { position: absolute; background: linear-gradient(112deg,#0b7f96,#2b86c9); border-top: 4pt solid #f2684a } .key { border-left-color: var(--o) } .stat { background: #fff } .ctitle, .tt { font-family: Montserrat, Inter, sans-serif; font-weight: 700 }',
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
.grid {{ position: absolute; left: 34pt; right: 34pt; top: 404pt; bottom: 48pt; display: grid; grid-template-columns: 1.5fr 1fr; grid-template-rows: auto 1fr auto; gap: 16pt }}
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
.ph-fig img, .slot {{ width: 100%; aspect-ratio: 3 / 2; object-fit: cover; border-radius: 4pt; display: block }}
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
.shots figure:first-child img {{ aspect-ratio: 16 / 10; object-fit: cover; object-position: top }}
.shots figure img {{ aspect-ratio: 16 / 8.2; object-fit: cover; object-position: top left }}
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
.son2 {{ display: grid; grid-template-columns: 1fr 1.25fr; gap: 26pt; align-items: start }}
.tasc .shots {{ margin-top: auto }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; height: 34pt; background: var(--n); border-top: 4pt solid var(--o); color: #fff; font-size: 14pt; display: flex; justify-content: space-between; align-items: center; padding: 0 34pt }}
{THEME_CSS}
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
<li class="rq"><b>Araştırma sorusu:</b> Modeller su kalitesi riskini mi, yoksa numune alma politikasını mı öğreniyor?</li>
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

<section class="card">
<div class="hd"><span class="badge">02</span><h2>Yöntem</h2></div>
<ul class="b">
<li><b>Veri hazırlığı:</b> Aynı gün aynı bölgeden alınan numuneler birleştirildi, veri setindeki bir etiketleme hatası düzeltildi, numuneden önceki günlerin hava verisi eklendi.</li>
<li><b>Özellik grupları:</b> TABAN (klor, hava, takvim; 17 özellik), KALİTE (bölgenin geçmiş klor ve laboratuvar sonuçları), DAVRANIŞ (geçmiş numune sayısı, sıklık, son numuneden geçen gün). Laboratuvar sonucu geç geldiği için bölge belleği 2 gün gecikmeli kuruldu.</li>
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost ve TabPFN⁴. Ağaç modellerine Platt ve izotonik kalibrasyon uygulandı.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 katlı doğrulama (test bölgeleri eğitimde hiç yok), ileri zincir (önceki yıllarla eğit, sonraki yılı test et) ve 7/14/30 günlük olay gruplaması. Güven aralıkları bölge düzeyinde bootstrap ile, karşılaştırmalar Holm düzeltmesiyle hesaplandı.</li>
<li><b>Yazılımlar:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React ve TypeScript.</li>
</ul>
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
<div class="stat"><b>%6,4 → %43,2</b><span>Uygunsuzluk: rutin → soruşturma numuneleri</span></div>
<div class="stat"><b>0,995</b><span>Davranış özellikleri numune türünü bu ROC-AUC ile ele veriyor</span></div>
<div class="stat o"><b>0,44 &lt; 0,75</b><span>2024: LightGBM, yalnız klor kuralının altında</span></div>
</div>
</div>
</section>
<section class="card tasc">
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
<section class="card full sonuc">
<div class="hd"><span class="badge">05</span><h2>Sonuç</h2></div>
<div class="son2">
<div><p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<p class="note" style="margin-top:8pt;font-size:13pt">Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Kalibrasyon, olasılık hatasını (ECE) 0,10'dan 0,03–0,04'e indirdi.</p></div>
<ul class="b">
<li>Rutin izlemede beklenecek başarı yalnız klor kuralı düzeyinde; bellekli modeller soruşturma sürecindeki takip numunelerini önceliklendirmede daha yararlı. Politika değişirse (2024) model yeniden değerlendirilmeli.</li>
<li><b>Zorluklar:</b> Veri küçük, rutin izleme yalnızca 7 bölgede; soruşturma nedenleri kayıtlı değil.</li>
<li><b>Gelecek çalışmalar:</b> Daha çok belediye, soruşturma nedenlerinin kaydı, şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>
</div>
</section>
</div>
<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>
</body></html>"""
(D / f"poster_{THEME}.html").write_text(html)
print("ok", len(html))
