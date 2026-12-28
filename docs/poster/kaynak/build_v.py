"""Afiş varyantları (J: iki sütun, K: geniş sonuç). Ortak parçalar build_i.py'den alınır.
Kullanım: python3 build_v.py J   veya   python3 build_v.py K"""
import sys, re
V = sys.argv[1] if len(sys.argv) > 1 else "J"
SRC = open("/tmp/pv/build_i.py").read()
if V == "J": SRC = SRC.replace("W, H, L, B, T = 820, 196, 30, 28, 18", "W, H, L, B, T = 820, 232, 30, 28, 18")
if V == "K": SRC = SRC.replace("W, H, L, B, T = 480, 184, 34, 22, 10", "W, H, L, B, T = 600, 170, 34, 22, 10")
exec(SRC[:SRC.index('html = f"""')])
blk = SRC[SRC.index("<style>{CSS}") + len("<style>{CSS}"):SRC.index("</style></head>")]
CSS2 = eval('f"""' + blk + '"""')

KPI = '<div class="kpi"><div><b>17</b><span>TABAN<br>özelliği</span></div><div><b>5</b><span>karşılaştırılan<br>model</span></div><div><b>3</b><span>doğrulama<br>şeması</span></div><div><b>72</b><span>bölgeyle<br>gruplu test</span></div></div>'
GIRIS = f"""{hd("01", "Giriş")}
<ul class="b">
<li>İçme suyunda koliform bakteri bulunması, dağıtım şebekesinde kirlenme olabileceğini gösterir. Laboratuvar sonucu 24–48 saatte gelir (WHO, 2022)¹.</li>
<li><b>Amaç:</b> bir numunenin uygunsuz çıkma riskini, numune alındığı anda bilinen bilgilerle tahmin etmek.</li>
<li><b>Araştırma sorusu:</b> Modeller su kalitesi riskini mi, yoksa numune alma politikasını mı öğreniyor?</li>
<li><b>Hedefler:</b> yeni bölgelerde test edilmiş, kalibre bir risk modeli; politikanın başarıdaki payının ölçülmesi; karar destek web uygulaması.</li>
</ul>
<div class="region"><div>{MAP}</div><div class="facts">
<div><b>522</b><span>numune</span></div><div><b>72</b><span>dağıtım bölgesi</span></div>
<div><b>3</b><span>belediye</span></div><div><b>2008–25</b><span>yıl aralığı</span></div>
<div class="src">Chaves, Montalegre, Boticas (Trás-os-Montes)<br>Veri: de Castro Paula vd. (2026)²</div></div></div>
<div class="fn">¹ World Health Organization (2022). Guidelines for Drinking-Water Quality, 4th ed. Geneva: WHO.<br>² de Castro Paula, R. vd. (2026). Tech4Aqua dataset. Mendeley Data. DOI: 10.17632/wsdv84866b.1.</div>"""

YONTEM = f"""{hd("02", "Yöntem")}
<ul class="b">
<li><b>Veri hazırlığı:</b> Aynı gün aynı bölgenin numuneleri birleştirildi, bir etiket hatası düzeltildi, önceki günlerin hava verisi eklendi.</li>
</ul>
<div class="fg">
<div class="t"><b>TABAN</b><span>klor, hava, takvim</span><small>17 özellik</small></div>
<div class="n"><b>KALİTE</b><span>bölgenin geçmiş klor ve laboratuvar sonuçları</span><small>2 gün gecikmeli bellek</small></div>
<div class="o"><b>DAVRANIŞ</b><span>geçmiş numune sayısı, sıklık</span><small>son numuneden geçen gün</small></div>
</div>
<ul class="b">
<li><b>Modeller:</b> Yalnız klor kuralı, lojistik regresyon, LightGBM³, XGBoost, TabPFN⁴; Platt ve izotonik kalibrasyon.</li>
<li><b>Doğrulama:</b> Bölge-gruplu 5 katlı test (test bölgeleri eğitimde yok), ileri zincir, 7/14/30 günlük olay gruplaması; bölge düzeyinde bootstrap, Holm düzeltmesi.</li>
<li><b>Yazılımlar:</b> Python (scikit-learn, LightGBM, XGBoost, TabPFN), React, TypeScript.</li>
</ul>
{KPI if V == 'J' else ''}
{flow()}
<div class="fn">³ Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 3146-3154.<br>⁴ Hollmann, N. vd. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637, 319-326.</div>"""

BAR = f"""<div class="panel"><div class="ctop"><div class="ctitle">Model başarısı (PR-AUC): tüm test ve rutin numuneler</div>
<div class="legend"><span><i style="background:{NAVY}"></i>Tüm test</span><span><i style="background:{ORANGE}"></i>Rutin</span><span><i class="dash"></i>Rastgele (0,16 / 0,06)</span></div></div>
{bar_chart()}</div>"""
YEAR = f"""<div class="panel"><div class="ctitle">Yıllara göre ROC-AUC ve soruşturma payı</div>
<div class="legend"><span><i style="background:{NAVY}"></i>LightGBM</span><span><i style="background:{ORANGE}"></i>Yalnız klor</span><span><i style="background:{AQUA}"></i>Soruşturma payı</span></div>
{yearly_chart()}</div>"""
TABLE = """<div class="panel tbl"><table><thead><tr><th>Bölge-gruplu test</th><th>ROC-AUC</th><th>PR-AUC</th><th>Rutin PR</th><th>ECE</th></tr></thead>
<tbody>
<tr><td>Yalnız klor</td><td>0,72</td><td>0,28</td><td>0,27</td><td>-</td></tr>
<tr><td>Lojistik regresyon</td><td>0,86</td><td>0,55</td><td>0,34</td><td>0,27</td></tr>
<tr><td>LightGBM</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr class="hl"><td>LightGBM + Platt</td><td>0,87</td><td>0,60</td><td>0,27</td><td>0,04</td></tr>
<tr><td>XGBoost</td><td>0,87</td><td>0,60</td><td>0,26</td><td>0,10</td></tr>
<tr><td>TabPFN</td><td>0,88</td><td>0,59</td><td>0,34</td><td>0,03</td></tr>
</tbody></table><p class="note">Tam bellek. ECE: olasılık hatası (düşük daha iyi).</p></div>"""
CHIPS = """<div class="chips">
<div class="chip"><b>%6,4 → %43,2</b><span>Uygunsuzluk oranı: rutin ve soruşturma numuneleri</span></div>
<div class="chip"><b>0,995</b><span>Davranış özellikleri numune türünü bu ROC-AUC ile ayırıyor</span></div>
<div class="chip o"><b>0,44 &lt; 0,75</b><span>2024'te LightGBM, yalnız klor kuralının altına düştü</span></div>
</div>"""
SONUC = f"""{hd("05", "Sonuç")}
<p class="key">Modeller su kalitesi riskinin bir kısmını öğreniyor, ancak yüksek görünen başarının büyük kısmı numune alma politikasından geliyor.</p>
<ul class="b">
<li>Rutin numunelerde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Bellekli modeller ise soruşturma sürecindeki takip numunelerini önceliklendirmede daha yararlı.</li>
<li>Kalibrasyon, olasılık hatasını (ECE) 0,10'dan 0,03–0,04'e indirdi.</li>
<li><b>Karşılaşılan zorluklar:</b> Veri küçük ve rutin izleme yalnızca 7 bölgede yapılmış. Soruşturma nedenleri kayıtlı değil. Hava verisi bölge yerine belediye merkezi için alınmış.</li>
<li><b>Gelecek çalışmalar:</b> Daha çok belediyeden veri, soruşturma nedenlerinin kaydı, basınç, arıza ve bakım gibi şebeke bilgileri ve bir su idaresinde pilot uygulama.</li>
</ul>"""
SHOTS = "".join(f'<figure><div class="bar"><i></i><i></i><i></i></div><img src="data:image/jpeg;base64,{b64(f)}" alt="{c} ekranı"><figcaption>{c}</figcaption></figure>'
                for f, c in (("s_genel.jpg", "Genel bakış"), ("s_risk.jpg", "Risk"), ("s_model.jpg", "Model")))
TAS_T = f"""<div class="tl">{hd("03", "Tasarım")}
<ul class="b"><li>Bulgular, tarayıcıda çalışan bir risk izleme ve karar destek uygulamasıyla gösterildi (React, TypeScript).</li>
<li>Model Python ile aynı olasılığı veriyor; her tahminde riski artıran ve azaltan bilgiler görünüyor.</li></ul></div>
<div class="shots">{SHOTS}</div>"""

COMMON = f"""
.fg {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 9pt }}
.fg div {{ border-radius: 10pt; padding: 8pt 11pt; display: flex; flex-direction: column; gap: 2pt; color: #fff }}
.fg .t {{ background: {TEAL} }} .fg .n {{ background: #1d5a7a }} .fg .o {{ background: {ORANGE} }}
.fg b {{ font-family: ITD; font-weight: 800; font-size: 19pt; letter-spacing: .4pt }}
.fg span {{ font-size: 12.5pt; line-height: 1.22 }} .fg small {{ font-size: 11pt; opacity: .85 }}
.flow {{ margin-top: auto }}
.kpi {{ margin-top: auto }} .kpi + .flow {{ margin-top: 4pt }}
.tas {{ position: absolute; left: 34pt; right: 34pt; flex-direction: row !important; gap: 22pt !important; align-items: stretch }}
.tas .tl {{ width: 300pt; display: flex; flex-direction: column; gap: 10pt }}
.tas .shots {{ flex: 1; margin: 0; align-self: center }}
.col {{ display: flex; flex-direction: column; gap: 20pt; min-height: 0 }}
.grow {{ flex: 1 }}
"""

if V == "J":
    # İki sütun: solda Giriş + Deneysel Sonuçlar, sağda Yöntem + Sonuç; Tasarım en altta. Turkuaz zemin.
    THEME = f"""
body {{ background: linear-gradient(180deg, #16a5b4 0%, #0f93a5 55%, #0e8296 100%) }}
.bgw {{ position: absolute; left: 0; right: 0; top: 370pt; bottom: 0; opacity: .5 }}
.info {{ box-shadow: 0 4pt 12pt rgba(0,0,0,.12) }}
.card {{ border-top: 0; box-shadow: 0 8pt 22pt rgba(4,50,64,.22) }}
.cols {{ position: absolute; left: 34pt; right: 34pt; top: 390pt; height: 1196pt; display: grid; grid-template-columns: 1.3fr 1fr; gap: 20pt }}
.res .low {{ grid-template-columns: 1fr 1fr }}
.son ul.b {{ font-size: 16.5pt !important }} .son ul.b > li {{ margin-bottom: 10pt !important }}
.res {{ background: #fff }}
.res .panel {{ background: #f2f9fa; box-shadow: none }}
.res .chip {{ background: #eaf6f8 }} .res .chip.o {{ background: #fde9e2 }}
.son {{ background: linear-gradient(170deg, #fff8f4, #ffeae2) }}
.yon {{ background: #fff }}
.tas {{ top: 1606pt; height: 310pt }}
.foot {{ border-top-color: {ORANGE} }}
"""
    BODY = f"""<svg class="bgw" viewBox="0 0 1417 1600" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="2">{''.join(f'<path d="M0 {60+k*95} C300 {20+k*95} 520 {120+k*95} 760 {70+k*95} S1200 {10+k*95} 1417 {80+k*95}"/>' for k in range(17))}</g></svg>
<div class="cols">
<div class="col"><section class="card">{GIRIS}</section>
<section class="card res grow">{hd("04", "Deneysel Sonuçlar")}{BAR}<div class="low">{TABLE}{YEAR}</div>{CHIPS}</section></div>
<div class="col"><section class="card yon grow">{YONTEM}</section>
<section class="card son">{SONUC}</section></div>
</div>
<section class="card tas">{TAS_T}</section>"""
else:
    # Geniş: Giriş | Yöntem; Deneysel Sonuçlar tam genişlik (grafik solda, tablo sağda); Tasarım | Sonuç en altta.
    # Renk bölüm başlık bantlarından ve açık su rengi zeminden.
    THEME = f"""
body {{ background: linear-gradient(180deg, #d9eff2 0%, #cfe9ee 60%, #fbe3d9 100%) }}
.card {{ border-top: 0; padding-top: 0; overflow: hidden; box-shadow: 0 6pt 18pt rgba(12,42,64,.12) }}
.card > .hd, .card > .tl > .hd {{ margin: 0 -22pt 4pt; padding: 10pt 22pt; background: {TEAL} }}
.card .hd h2 {{ color: #fff }} .card .hd .badge {{ background: #fff; color: {TEAL} }}
.yon > .hd {{ background: {ORANGE} !important }} .yon .hd .badge {{ color: {ORANGE} }}
.res > .hd {{ background: linear-gradient(90deg, #12415c, {TEAL}) !important }} .res .hd .badge {{ color: #12415c }}
.son > .hd {{ background: {ORANGE} !important }} .son .hd .badge {{ color: {ORANGE} }}
.yon {{ background: #fff }}
.rowB {{ top: 386pt; height: 536pt }}
.wide {{ position: absolute; left: 34pt; right: 34pt; top: 940pt; height: 560pt; background: #fff }}
.wide .in {{ display: grid; grid-template-columns: 1.3fr 1fr; gap: 16pt; flex: 1; min-height: 0 }}
.wide .in > div {{ display: flex; flex-direction: column; gap: 12pt }}
.wide .panel {{ background: #f3f9fa; box-shadow: none }}
.wide .chips {{ grid-template-columns: 1fr }}
.wide .chip {{ background: #eaf6f8 }} .wide .chip.o {{ background: #fde9e2 }}
.tas {{ top: 1518pt; left: 560pt !important; right: 34pt; height: 398pt; flex-direction: column !important; gap: 10pt !important }}
.tas .tl {{ width: auto }} .tas .tl ul.b {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 20pt }}
.tas .shots {{ align-self: stretch; margin-top: auto }}
.son {{ position: absolute; left: 34pt; width: 506pt; top: 1518pt; height: 398pt; background: linear-gradient(170deg, #fff8f4, #ffeae2) }}
.son .key {{ font-size: 16pt !important; margin: 2pt 0 6pt !important }}
.son ul.b {{ font-size: 15pt !important; line-height: 1.27 !important }} .son ul.b > li {{ margin-bottom: 5pt !important }}
.foot {{ border-top-color: {ORANGE} }}
"""
    BODY = f"""<div class="rowB"><section class="card">{GIRIS}</section><section class="card yon">{YONTEM}</section></div>
<section class="card wide res">{hd("04", "Deneysel Sonuçlar")}<div class="in"><div>{BAR}{YEAR}</div><div>{TABLE}{CHIPS}</div></div></section>
<section class="card tas">{TAS_T}</section>
<section class="card son">{SONUC}</section>"""

TOP = f"""<div class="top"><img src="data:image/png;base64,{b64('logo.png')}" alt="İzmir Bakırçay Üniversitesi logosu"><div class="uni"><b>İzmir Bakırçay Üniversitesi</b>Mühendislik ve Mimarlık Fakültesi<br>Bilgisayar Mühendisliği Bölümü</div></div>
<div class="hero"><img class="ph" src="data:image/png;base64,{b64('g/h_lake.png')}" alt="Alto Rabagão Barajı gölü, Montalegre">{DROP}{WAVES}
<div class="hcap">Alto Rabagão Barajı, Montalegre · Foto: Vitor Oliveira, CC BY-SA 2.0</div>
<h1>İçme Suyunda Koliform Riskinin<br>Makine Öğrenmesiyle Tahmini ve<br><span>Numune Alma Politikasının Etkisi</span></h1></div>
<div class="info"><div><small>Öğrenci Adı Soyadı</small><b>Afra ORDULU, Nilüfer ÖDEN</b></div><div><small>Danışman</small><b>Doç. Dr. Muhammet Emin ŞAHİN</b></div><div><small>Bölümü</small><b>Bilgisayar Mühendisliği</b></div></div>"""
FOOT = '<div class="foot"><span>Bilgisayar Mühendisliği Bölümü, İzmir Bakırçay Üniversitesi</span><span>2026-2027 Güz Dönemi, BIL 4102 Bitirme Projesi, 29 Aralık 2026</span></div>'
html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Tech4Aqua afiş</title><style>{CSS}{CSS2}{COMMON}{THEME}</style></head><body>
{TOP}{BODY}{FOOT}</body></html>"""
(D / f"poster_{V}.html").write_text(html)
print("ok", V, len(html))
