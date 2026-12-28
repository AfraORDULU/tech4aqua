"""Afiş M: arkadaşın Tasarım A düzeni + ilk afişin lacivert/turuncu/turkuaz renkleri, renkli başlık bantları, sıcak zemin."""
SRC = open("/tmp/pv/build_i.py").read()
SRC = SRC.replace("W, H, L, B, T = 820, 196, 30, 28, 18", "W, H, L, B, T = 820, 236, 30, 28, 18")
SRC = SRC.replace("W, H, L, B, T = 480, 184, 34, 22, 10", "W, H, L, B, T = 640, 210, 34, 22, 10")
exec(SRC[:SRC.index('html = f"""')])
blk = SRC[SRC.index("<style>{CSS}") + len("<style>{CSS}"):SRC.index("</style></head>")]
CSS2 = eval('f"""' + blk + '"""')
NAVY2 = "#163f5e"

PH = "".join(f'<figure><img src="data:image/jpeg;base64,{b64(f)}" alt="{a}"><figcaption>{c}</figcaption></figure>'
             for f, a, c in (("foto_chaves.jpg", "Chaves'te Tâmega Nehri", "Tâmega Nehri, Chaves"),
                             ("foto_rabagao.jpg", "Montalegre'de Alto Rabagão Barajı", "Alto Rabagão Barajı, Montalegre")))
GIRIS = f"""{hd("01", "Giriş")}
<div class="gtop"><ul class="b">
<li>Koliform bakterisi şebekede kirlenmeye işaret edebilir; laboratuvar sonucu 24–48 saatte gelir (WHO, 2022)¹.</li>
<li><b>Amaç:</b> uygunsuzluk riskini numune alındığı anda tahmin etmek.</li>
<li><b>Araştırma sorusu:</b> Modeller su kalitesi riskini mi, numune alma politikasını mı öğreniyor?</li>
<li><b>Kapsam:</b> 2008–2025, 522 numune, 72 dağıtım bölgesi, 3 belediye (de Castro Paula vd., 2026)².</li>
</ul><div class="mapb">{MAP}<span>Portekiz, Trás-os-Montes:<br>Chaves, Montalegre, Boticas</span></div></div>
<div class="photos">{PH}</div>
<div class="fn">¹ WHO (2022). Guidelines for Drinking-Water Quality, 4th ed. Geneva: WHO. ² de Castro Paula, R. vd. (2026). Tech4Aqua dataset. Mendeley Data. DOI: 10.17632/wsdv84866b.1. Fotoğraflar: Vitor Oliveira (Portuguese_eyes), CC BY-SA 2.0, Wikimedia Commons.</div>"""

YONTEM = f"""{hd("02", "Yöntem")}
<ul class="b"><li><b>Veri hazırlığı:</b> Aynı gün ve bölgedeki numuneler birleştirildi, bir etiket hatası düzeltildi, önceki günlerin hava verisi eklendi.</li></ul>
<div class="fg">
<div class="t"><b>TABAN</b><span>klor, hava, takvim</span><small>17 özellik</small></div>
<div class="n"><b>KALİTE</b><span>bölgenin geçmiş klor ve laboratuvar sonuçları</span><small>2 gün gecikmeli bellek</small></div>
<div class="o"><b>DAVRANIŞ</b><span>geçmiş numune sayısı, sıklık</span><small>son numuneden geçen gün</small></div>
</div>
<ul class="b">
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost, TabPFN⁴; ağaç modellerine Platt ve izotonik kalibrasyon.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 kat, ileri zincir, 7/14/30 günlük olay gruplaması; bootstrap güven aralığı, Holm düzeltmesi.</li>
<li><b>Yazılım:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React, TypeScript.</li>
</ul>
{flow()}
<div class="fn">³ Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 3146-3154.<br>⁴ Hollmann, N. vd. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637, 319-326.</div>"""

DENEY = f"""{hd("04", "Deneysel Sonuçlar")}
<div class="panel"><div class="ctop"><div class="ctitle">Model başarısı (PR-AUC): tüm test ve rutin numuneler</div>
<div class="legend"><span><i style="background:{NAVY}"></i>Tüm test</span><span><i style="background:{ORANGE}"></i>Rutin</span><span><i class="dash"></i>Rastgele (0,16 / 0,06)</span></div></div>
{bar_chart()}</div>
<div class="panel"><div class="ctop"><div class="ctitle">Yıllara göre başarı (ROC-AUC) ve soruşturma payı</div>
<div class="legend"><span><i style="background:{NAVY}"></i>LightGBM</span><span><i style="background:{ORANGE}"></i>Yalnız klor</span><span><i style="background:{AQUA}"></i>Soruşturma payı</span></div></div>
{yearly_chart()}</div>
<div class="tc">
<div class="panel tbl"><table><thead><tr><th>Bölge-gruplu test</th><th>ROC-AUC</th><th>PR-AUC</th><th>Rutin PR</th><th>ECE</th></tr></thead>
<tbody>
<tr><td>Yalnız klor</td><td>0,72</td><td>0,28</td><td>0,27</td><td>-</td></tr>
<tr><td>Lojistik regresyon</td><td>0,86</td><td>0,55</td><td>0,34</td><td>0,27</td></tr>
<tr><td>LightGBM</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr class="hl"><td>LightGBM + Platt</td><td>0,87</td><td>0,60</td><td>0,27</td><td>0,04</td></tr>
<tr><td>XGBoost</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr><td>TabPFN</td><td>0,88</td><td>0,59</td><td>0,34</td><td>0,03</td></tr>
</tbody></table><p class="note">Tam bellek. Rastgele tahmin PR-AUC: tüm test 0,16, rutin 0,06.</p></div>
<div class="chips">
<div class="chip c1"><b>%6,4 → %43,2</b><span>Uygunsuzluk oranı: rutin ve soruşturma numuneleri. Numune türü tek başına ROC-AUC 0,76 veriyor.</span></div>
<div class="chip c2"><b>0,995</b><span>Örnekleme davranışı özellikleri numune türünü bu ROC-AUC ile tahmin ediyor.</span></div>
<div class="chip c3"><b>0,44 &lt; 0,75</b><span>2024'te 42 soruşturmanın 2'si uygunsuz çıktı; LightGBM klor kuralının altına düştü.</span></div>
</div></div>
<ul class="b"><li>Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Platt kalibrasyonu LightGBM'de olasılık hatasını (ECE) 0,10'dan 0,04'e indirdi.</li></ul>"""

SHOTS = "".join(f'<figure class="{k}"><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64(f)}" alt="{c} ekranı"><figcaption>{c}</figcaption></figure>'
                for f, c, k in (("s_genel.jpg", "Genel bakış", "big"), ("s_risk.jpg", "Risk", ""), ("s_model.jpg", "Model", "")))
TASARIM = f"""{hd("03", "Tasarım")}
<ul class="b"><li>Model, tarayıcıda çalışan bir karar destek uygulamasına (React, TypeScript) aktarıldı; her tahminde riski artıran ve azaltan bilgiler gösteriliyor.</li></ul>
<div class="shots2">{SHOTS}</div>"""

SONUC = f"""{hd("05", "Sonuç")}
<p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<ul class="b">
<li>Rutin izlemede beklenecek başarı yalnız klor kuralı düzeyinde; bellekli modeller takip numunelerini önceliklendirmede daha yararlı.</li>
<li><b>Zorluklar:</b> Veri küçük, rutin izleme yalnızca 7 bölgede; soruşturma nedenleri kayıtlı değil.</li>
<li><b>Gelecek çalışmalar:</b> Daha çok belediye, soruşturma nedenlerinin kaydı, şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>"""

THEME = f"""
body {{ background: radial-gradient(circle at 1pt 1pt, rgba(12,42,64,.07) 1.2pt, transparent 1.6pt) 0 0 / 22pt 22pt,
  linear-gradient(180deg, #e4eef8 0%, #eaf2fa 55%, #e2edf7 100%) }}
.hero .ph, .hcap {{ display: none }}
.hero {{ background: linear-gradient(100deg, {NAVY} 0%, #0e3550 55%, #11506b 100%) }}
.hero h1 {{ left: 44pt; right: auto; text-align: left; top: 18pt }}
.hero {{ height: 212pt !important }} .hero .drop {{ top: -14pt !important }} .info {{ top: 292pt !important }}
.hero .drop {{ left: auto; right: 70pt }}
.card {{ border-top: 0; padding-top: 0; overflow: hidden; border-radius: 16pt; box-shadow: 0 8pt 22pt rgba(12,42,64,.12) }}
.card > .hd {{ margin: 0 -22pt 6pt; padding: 10pt 22pt; background: {NAVY} }}
.card .hd h2 {{ color: #fff }} .card .hd .badge {{ background: {ORANGE}; color: #fff }}
.yon > .hd {{ background: {ORANGE} }} .yon .hd .badge {{ background: #fff; color: {ORANGE} }}
.res > .hd {{ background: linear-gradient(90deg, {NAVY}, {NAVY2}) }}
.tas > .hd {{ background: {TEAL} }} .tas .hd .badge {{ background: #fff; color: {TEAL} }}
.son > .hd {{ background: {ORANGE} }} .son .hd .badge {{ background: #fff; color: {ORANGE} }}
.yon {{ background: #fff }}
.rowB {{ top: 368pt; height: 566pt; grid-template-columns: 1fr 1.05fr }}
.gtop {{ display: grid; grid-template-columns: 1fr 190pt; gap: 14pt; align-items: start }}
.mapb {{ background: #eef4fa; border-radius: 12pt; padding: 8pt; text-align: center }}
.mapb svg {{ width: 100%; height: auto; display: block }}
.mapb span {{ font-size: 11pt; color: #5b6b75; line-height: 1.25 }}
.photos {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12pt; margin-top: auto }}
.photos figure {{ border-radius: 12pt; overflow: hidden; position: relative; box-shadow: 0 6pt 16pt rgba(12,42,64,.22) }}
.photos img {{ width: 100%; aspect-ratio: 3 / 2; object-fit: cover; object-position: center 35%; display: block }}
.photos figcaption {{ position: absolute; left: 0; right: 0; bottom: 0; padding: 18pt 10pt 7pt; color: #fff; font-weight: 700; font-size: 12.5pt;
  background: linear-gradient(180deg, transparent, rgba(8,28,44,.8)) }}
.fg {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9pt }}
.fg div {{ border-radius: 11pt; padding: 9pt 12pt; display: flex; flex-direction: column; gap: 2pt; color: #fff }}
.fg .t {{ background: {TEAL} }} .fg .n {{ background: {NAVY} }} .fg .o {{ background: {ORANGE} }}
.fg b {{ font-family: ITD; font-weight: 800; font-size: 20pt; letter-spacing: .4pt }}
.fg span {{ font-size: 12.5pt; line-height: 1.22 }} .fg small {{ font-size: 11pt; opacity: .88 }}
.flow {{ margin-top: auto; background: #f1f5fa; border-radius: 12pt; padding: 10pt 8pt 8pt }}
.rowC {{ position: absolute; left: 34pt; right: 34pt; top: 950pt; height: 966pt; display: grid; grid-template-columns: 1.25fr 1fr; gap: 20pt }}
.col {{ display: flex; flex-direction: column; gap: 20pt; min-height: 0 }}
.res {{ background: #fff }}
.res .panel {{ background: #f4f8fb; box-shadow: none }}
.tc {{ display: grid; grid-template-columns: 1.08fr 1fr; gap: 12pt }}
.chips {{ grid-template-columns: 1fr; gap: 8pt }}
.chip {{ border: 0; border-radius: 11pt; color: #fff; padding: 8pt 12pt }}
.chip b {{ color: #fff !important; font-size: 21pt }} .chip span {{ color: #fff !important; font-size: 11.5pt }}
.chip.c1 {{ background: {TEAL} }} .chip.c2 {{ background: {NAVY} }} .chip.c3 {{ background: {ORANGE} }}
.chip.c2 b {{ color: #8fe0ea !important }}
.tas {{ position: relative !important; left: auto !important; right: auto !important; top: auto !important; height: auto !important; width: auto !important; flex-direction: column !important; gap: 9pt !important; background: #fff; flex: 1 }}
.shots2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12pt; margin: auto -10pt 0; padding: 12pt; border-radius: 14pt; background: linear-gradient(150deg, #0e3550 0%, #165273 100%) }}
.shots2 figure {{ border-radius: 9pt; overflow: hidden; background: #fff; box-shadow: 0 10pt 24pt rgba(0,0,0,.45) }}
.shots2 .big {{ grid-column: span 2 }}
.shots2 .bar {{ height: 12pt; background: #e9eef3; display: flex; gap: 4pt; align-items: center; padding-left: 8pt }}
.shots2 .bar i {{ width: 5pt; height: 5pt; border-radius: 50%; background: #c9bfb6 }} .shots2 .bar i:first-child {{ background: #f28b76 }}
.shots2 img {{ width: 100%; display: block; aspect-ratio: 16 / 8.6; object-fit: cover; object-position: top left }}
.shots2 .big img {{ aspect-ratio: 16 / 6.7; object-position: top }}
.shots2 figcaption {{ text-align: center; font-size: 13pt; font-weight: 800; color: #fff; background: {ORANGE}; padding: 3pt 0 4pt }}
.son {{ background: linear-gradient(170deg, #fff, #fff2ea) }}
.son .key {{ font-weight: 700; font-size: 16.5pt; line-height: 1.3; color: {NAVY}; border-left: 4pt solid {ORANGE}; padding-left: 12pt }}
.son ul.b {{ font-size: 15.5pt; line-height: 1.3 }} .son ul.b > li {{ margin-bottom: 6pt !important }} .son .key {{ margin: 2pt 0 4pt !important }}
.son ul.b > li::before {{ background: {ORANGE}; border-radius: 50% }}
.foot {{ border-top-color: {ORANGE} }}
"""

html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Tech4Aqua afiş</title><style>{CSS}{CSS2}{THEME}</style></head><body>
<div class="top"><img src="data:image/png;base64,{b64('logo.png')}" alt="İzmir Bakırçay Üniversitesi logosu"><div class="uni"><b>İzmir Bakırçay Üniversitesi</b>Mühendislik ve Mimarlık Fakültesi<br>Bilgisayar Mühendisliği Bölümü</div></div>
<div class="hero">{DROP}{WAVES}<h1>İçme Suyunda Koliform Riskinin<br>Makine Öğrenmesiyle Tahmini ve<br><span>Numune Alma Politikasının Etkisi</span></h1></div>
<div class="info"><div><small>Öğrenci Adı Soyadı</small><b>Afra ORDULU, Nilüfer ÖDEN</b></div><div><small>Danışman</small><b>Doç. Dr. Muhammet Emin ŞAHİN</b></div><div><small>Bölümü</small><b>Bilgisayar Mühendisliği</b></div></div>
<div class="rowB"><section class="card">{GIRIS}</section><section class="card yon">{YONTEM}</section></div>
<div class="rowC"><section class="card res">{DENEY}</section>
<div class="col"><section class="card tas">{TASARIM}</section><section class="card son">{SONUC}</section></div></div>
<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>
</body></html>"""
(D / "poster_M.html").write_text(html)
print("ok", len(html))
