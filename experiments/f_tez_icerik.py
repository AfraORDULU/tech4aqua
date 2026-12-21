"""Bitirme projesi raporunun (bölüm formatı) içeriğini üretir.

Sayılar sonuç dosyalarından okunur: tablolar experiments/f_rapor_veri.py'nin
ürettiği bloklardan alınır, metindeki sayılar aynı değişkenlerden gelir.
Çıktı: docs/bitirme_raporu/icerik.json  (f_tez_docx.py Word'e çevirir)
"""
import json
import os
import re

import experiments.f_rapor_veri as R

OUT = "docs/bitirme_raporu/"
os.makedirs(OUT, exist_ok=True)
FIG = "results/f_son_asama/sekiller/"
SHOT = "docs/bitirme_raporu/ekran/"

OLD = {}
for b in json.load(open("docs/son_asama/rapor_icerik.json"))["blocks"]:
    if b["t"] == "table":
        OLD[b["cap"].split(".")[0].replace("Tablo ", "")] = b


def tr(x, nd=2):
    """Sayıyı Türkçe ondalık virgülle yazar."""
    return f"{x:.{nd}f}".replace(".", ",")


def pct(x, nd=1):
    return "%" + f"{x * 100:.{nd}f}".replace(".", ",")


def dec(s):
    return re.sub(r"(?<=\d)\.(?=\d)", ",", s)


B = []
CH = [0]
CNT = {"T": 0, "F": 0, "E": 0}
LABEL = {}


def H1(t):
    CH[0] += 1
    CNT.update(T=0, F=0, E=0)
    B.append({"t": "h1", "x": t})


def H2(t): B.append({"t": "h2", "x": t})
def H3(t): B.append({"t": "h3", "x": t})
def P(t): B.append({"t": "p", "x": t})
def BL(items): B.append({"t": "bullets", "x": items})
def NOTE(t): B.append({"t": "note", "x": t})


def TAB(key, cap, head=None, rows=None, w=None, old=None, decimal=True, note=None, prefix=None):
    CNT["T"] += 1
    num = f"{prefix or CH[0]}.{CNT['T']}"
    LABEL["T:" + key] = num
    if old:
        o = OLD[old]
        head, rows, w = o["head"], o["rows"], o["w"]
        note = note or o.get("note")
    if decimal:
        rows = [[dec(c) for c in r] for r in rows]
        head = [dec(h) for h in head]
    B.append({"t": "table", "num": num, "cap": cap, "head": head, "rows": rows, "w": w, "note": note})


def FIGR(key, path, cap, w=14.5, prefix=None):
    CNT["F"] += 1
    num = f"{prefix or CH[0]}.{CNT['F']}"
    LABEL["F:" + key] = num
    B.append({"t": "fig", "num": num, "path": path, "cap": cap, "w": w})


def EQ(key, omml):
    CNT["E"] += 1
    num = f"{CH[0]}.{CNT['E']}"
    LABEL["E:" + key] = num
    B.append({"t": "eq", "num": num, "omml": omml})


# ---- OMML yardımcıları
def r(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}<m:t xml:space="preserve">{t}</m:t></m:r>'


def fr(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def sub(b, s): return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def sup(b, s): return f"<m:sSup><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>"
def par(e, a="(", z=")"): return f'<m:d><m:dPr><m:begChr m:val="{a}"/><m:endChr m:val="{z}"/></m:dPr><m:e>{e}</m:e></m:d>'
def bar(e): return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{e}</m:e></m:bar>'


def nsum(lo, hi, e):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
            f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{e}</m:e></m:nary>")


def ref(k):
    return LABEL[k]


# =====================================================================================
d = R.d
N, NPOS, NZ, NR, NI = R.N, R.NPOS, R.NZ, R.NR, R.NI
row = R.row
FULL = R.FULL
k_r, k_i = R.k_r, R.k_i
lgbm_full = row("bellek", "LGBM", "zape_gruplu", FULL)
xgb_full = row("bellek", "XGB", "zape_gruplu", FULL)
tpf_full = row("bellek", "TABPFN", "zape_gruplu", FULL)
lr_fwd = row("bellek", "LR", "ileri_zincir", FULL)
tpf_fwd = row("bellek", "TABPFN", "ileri_zincir", FULL)
klor_all = row("bellek", "KLOR", "zape_gruplu", "TABAN")
best_r = R.best_r
br = R.br
yy = R.yy
kz = R.kz
v, v_type = R.v, R.v_type
kv = R.kv
x0, x11 = R.x0, R.x11
gd = R.gd.set_index("alt_kume")
Z_R, Z_I, Z_K = R.Z_R, R.Z_I, R.Z_K
cal_trees = kz.loc[["LGBM_SIG", "LGBM_ISO", "XGB_SIG", "XGB_ISO"], "ECE"]

# ====================================================================== 1 GİRİŞ
H1("GİRİŞ")
P("İçme suyunun mikrobiyolojik güvenliği halk sağlığının en temel konularından biridir. Dünya Sağlık Örgütü, içme suyu "
  "kalitesi yönergelerinde dışkı kaynaklı kirlenmenin izlenmesini su güvenliği yönetiminin merkezine yerleştirir "
  "(World Health Organization, 2022). Dağıtım şebekelerinde bu izleme, belirli noktalardan alınan numunelerde koliform "
  "bakteri bulunup bulunmadığının laboratuvarda belirlenmesiyle yapılır. Koliform sonucunun elde edilmesi 24–48 saat "
  "sürer; bu sürede şebekedeki su tüketilmeye devam eder. Numune alındığı anda bilinen bilgilerle uygunsuzluk riskinin "
  "önceden kestirilebilmesi, laboratuvar kaynaklarının önceliklendirilmesi ve erken önlem alınması açısından değerlidir.")
H2("Makine Öğrenmesiyle Su Kalitesi Tahmini")
P("Mikrobiyolojik su kalitesinin makine öğrenmesiyle tahmini son yıllarda artan bir ilgi görmektedir. Haq ve diğ. (2026), "
  "Bangladeş'te hane düzeyinde toplanan 6.069 içme suyu numunesinde LightGBM ve lojistik regresyonun da aralarında "
  "bulunduğu dokuz klasik yöntemi E. coli varlığını tahmin etmek için karşılaştırmıştır. Koçyiğit ve Sınır (2026), Bayburt "
  "ilindeki kamu çeşmelerinin aylık analiz raporlarıyla altı farklı denetimli öğrenme algoritmasını değerlendirmiştir. "
  "Bu çalışmalarda temel soru genellikle hangi algoritmanın daha yüksek başarı verdiğidir.")
P("Bu projede kullanılan Tech4Aqua veri seti, Portekiz'in kuzeyindeki içme suyu dağıtım bölgelerinden alınan numunelerin "
  "laboratuvar sonuçlarını ve numune günü hava bilgisini içerir (de Castro Paula ve diğ., 2026). Tablo biçimindeki bu tür "
  "verilerde gradyan artırmalı karar ağaçları, yani LightGBM (Ke ve diğ., 2017) ve XGBoost (Chen ve Guestrin, 2016), güçlü "
  "başlangıç yöntemleridir. Önceden eğitilmiş bir tablo temel modeli olan TabPFN ise küçük veri setlerinde yeniden eğitim "
  "gerektirmeden yüksek başarı göstermiştir (Hollmann ve diğ., 2025).")
H2("Değerlendirmede Veri Sızıntısı ve Gruplu Doğrulama")
P("Bir modelin gerçek kullanımda ulaşacağı başarı, değerlendirme düzeninin kullanım koşullarını ne kadar iyi taklit "
  "ettiğine bağlıdır. Tahmin anında bilinemeyecek bir bilginin modele girmesi “veri sızıntısı” olarak adlandırılır ve başarıyı "
  "olduğundan yüksek gösterir (Kaufman ve diğ., 2011). Aynı bölgeden, aynı tarihten ya da aynı olaydan gelen gözlemler "
  "birbirine benzediğinde, rastgele bölme ile yapılan çapraz doğrulama da iyimser sonuç verir; bu durumda gözlemlerin "
  "gruplar hâlinde bölünmesi önerilir (Roberts ve diğ., 2017). Az sayıda pozitif örnek içeren dengesiz sınıflandırma "
  "problemlerinde hassasiyet-duyarlılık (PR) eğrisi, ROC eğrisinden daha bilgilendiricidir (Saito ve Rehmsmeier, 2015).")
H2("Olasılık Kalibrasyonu")
P("Bir karar destek sisteminde modelin ürettiği olasılığın gerçekleşme sıklığıyla uyumlu olması, yani kalibre olması "
  "gerekir. Sınıf ağırlığı kullanan ve ağaç tabanlı modellerin olasılıkları çoğu zaman sistematik olarak sapar; bu sapma "
  "Platt ölçeklemesi (Platt, 1999) veya izotonik regresyon (Zadrozny ve Elkan, 2002) ile düzeltilebilir "
  "(Niculescu-Mizil ve Caruana, 2005). Kalibrasyon hatası genellikle beklenen kalibrasyon hatası (ECE) ile ölçülür "
  "(Guo ve diğ., 2017).")
H2("Projenin Amacı ve Katkıları")
P("Bu projenin amacı, içme suyu numunesinin koliform açısından uygunsuz çıkma olasılığını numune alındığı anda bilinen "
  "bilgilerle tahmin eden ve eğitimde görülmemiş dağıtım bölgelerinde de geçerliliği sınanmış bir sistem geliştirmektir. "
  "Proje süresince yapılan analizler, veri setindeki numunelerin bir kısmının rutin izleme, bir kısmının ise bir sorun "
  "şüphesiyle alınan soruşturma numunesi olduğunu ve bu iki türün uygunsuzluk oranlarının çok farklı olduğunu göstermiştir. "
  "Bu nedenle çalışmada tahmin modellerinin yanında modellerin gerçekte neyi öğrendiği de "
  "incelenmiştir. Projenin başlıca katkıları şunlardır:")
BL([
    "Yayımlanmış veri setinde koliform sonuçlarının etiketlenmesinde bir hata tespit edilmiş ve düzeltilmiştir.",
    "Laboratuvar gecikmesini dikkate alan, sızıntısız bir bölge belleği tasarlanmış; bu bellek su kalitesi geçmişi ve örnekleme davranışı olarak iki gruba ayrılarak katkısı ölçülmüştür.",
    "Bölge-gruplu, zamana göre ileriye zincirleme, olay-gruplu ve ay-bloklu doğrulama protokolleriyle sonuçların sağlamlığı sınanmış; belirsizlik bölge düzeyinde bootstrap ile raporlanmıştır.",
    "Modellerin başarısının önemli bir kısmının numune alma ve soruşturma politikasından kaynaklandığı nicel olarak gösterilmiştir.",
    "Sonuçlar, su idaresinin kullanabileceği, tarayıcıda çalışan bir risk izleme ve karar destek uygulamasına dönüştürülmüştür.",
])

# ====================================================================== 2 PROBLEM TANIMI
H1("PROBLEM TANIMI")
P("Problem, ikili bir sınıflandırma problemi olarak tanımlanmıştır: bir dağıtım bölgesinden (ZAPE) D gününde alınan "
  "numunenin koliform sonucunun sıfırdan büyük olup olmayacağı (y = 1: uygunsuz), yalnızca numune anında bilinen "
  "bilgilerle tahmin edilmektedir. Tahminin, modelin eğitimde hiç görmediği bölgelerde de geçerli olması istenmektedir.")
H2("Araştırma Sorusu")
P("Ara değerlendirmelerden sonra çalışmanın temel araştırma sorusu şu şekilde belirlenmiştir: Modeller gerçekten su "
  "kalitesindeki uygunsuzluk riskini mi öğrenmektedir, yoksa numune alma ve soruşturma politikasını da önemli ölçüde "
  "öğrenmekte midir? Bu soruyu yanıtlamak için numune türünün etkisi, bölge belleğinin bileşenleri, yeni bölgelerde soğuk "
  "ve ılık başlangıç, tekrarlı numuneler, yıllar içindeki politika değişimi, kalibrasyon ve alarm bütçeleri ayrı ayrı "
  "incelenmiştir.")
H2("Veri Seti")
P(f"Kullanılan veri seti, Mendeley Data üzerinde CC BY 4.0 lisansıyla yayımlanan Tech4Aqua paketidir (de Castro Paula ve "
  f"diğ., 2026). Paket, Chaves, Montalegre ve Boticas belediyelerindeki dağıtım bölgelerinden 2008–2025 yılları arasında "
  f"alınan numunelerin laboratuvar sonuçlarını içerir. Hazırlık adımlarından sonra koliform sonucu bulunan {N} numune "
  f"kullanılmıştır; bunların {NPOS}'si uygunsuzdur ({pct(NPOS / N)}). Numunelerin temel özellikleri Tablo {{T:veri}}'de verilmiştir.")
TAB("veri", "Veri setinin temel özellikleri", old="2")
P(f"Veride bulguların yorumunu doğrudan etkileyen yapısal durumlar vardır. Rutin izleme yalnızca {Z_R + Z_K} bölgede "
  f"yapılmaktadır; geri kalan {Z_I} bölgede yalnızca soruşturma numunesi bulunmaktadır (Tablo {{T:bolge}}). Bu nedenle "
  "bölgenin kimliği numune türünü büyük ölçüde belirler. Ayrıca tüm soruşturma numuneleri Chaves belediyesine aittir ve "
  "2025 yılında hiç rutin numune yoktur.")
TAB("bolge", "Bölgelerin numune türüne göre dağılımı", old="2b")
H2("Numune Anında Erişilebilen Bilgiler")
P("Erken uyarı amacıyla kullanılacak bir model, laboratuvar sonucu gelmeden önce elde olan bilgilerle çalışmalıdır. "
  f"Kullanılan bilgi kaynakları ve numune anında bilinip bilinmedikleri Tablo {{T:erisim}}'te özetlenmiştir. Numune türü "
  "bilinçli olarak modele girdi olarak verilmemiştir, çünkü çalışmanın hedefi uygunsuzluk riskini tahmin etmektir.")
TAB("erisim", "Bilgi kaynakları ve numune anında erişilebilirlik", old="3", decimal=False)

# ====================================================================== 3 YÖNTEM
H1("YÖNTEM")
H2("Veri Hazırlığı")
P("Ham laboratuvar kayıtları, koliform sonucunun yanındaki “<” ve “>” işaretleriyle birlikte yeniden okunmuştur. "
  "Yazarların özellik tablosunda “<0,1” biçimindeki, tespit sınırının altında kalan (yani bakteri bulunmayan) sonuçlar "
  "0,1 değerine dönüştürülüp uygunsuz sayılmaktadır; bu hata düzeltilerek “<” işaretli sonuçlar sıfır kabul edilmiştir. "
  "Aynı bölgede aynı gün alınan birden fazla kayıt tek numunede birleştirilmiş, kayıtlardan herhangi biri pozitifse numune "
  "pozitif sayılmıştır. Numune türü, laboratuvar ve kontrol türü bilgileri yalnızca bölme ve raporlama için ayrı sütunlarda "
  "tutulmuştur. Günlük hava verisi, ERA5 yeniden analizine dayanan Open-Meteo geçmiş hava arşivinden (Hersbach ve diğ., "
  "2020; Zippenfenig, 2023) üç belediye merkezi için indirilmiştir.")
H2("Özellikler")
P(f"Özellikler üç gruba ayrılmıştır. TABAN grubu, numune anındaki ölçüm ve hava bilgisini içerir (Tablo {{T:taban}}). "
  f"Bölge belleği ise su kalitesi geçmişi (KALİTE) ve örnekleme davranışı (DAVRANIŞ) olarak iki gruba ayrılmıştır "
  f"(Tablo {{T:bellek}}). Böylece dört özellik seti karşılaştırılmıştır: TABAN, TABAN + KALİTE, TABAN + DAVRANIŞ ve "
  "TABAN + KALİTE + DAVRANIŞ (tam bellek).")
TAB("taban", "TABAN özellikleri", old="4", decimal=False)
P(f"Hava pencereleri yalnızca numune gününden önceki günleri (D−1 ve öncesi) kullanır. Üstel ağırlıklı ortalama (EWMA) "
  f"Eşitlik ({{E:ewma}}) ile hesaplanmıştır; burada x günlük değeri, α = 0,5 ağırlık katsayısını gösterir.")
EQ("ewma", sub(r("S"), r("D")) + r("=") + fr(
    nsum(r("i=1"), r("D"), sup(par(r("1−α")), r("i−1")) + sub(r("x"), r("D−i"))),
    nsum(r("i=1"), r("D"), sup(par(r("1−α")), r("i−1")))))
TAB("bellek", "Bölge belleği özellikleri", old="5", decimal=False)
H2("Bölge Belleğinin Oluşturulması")
P("Bellek özellikleri her numune için yalnızca aynı bölgede, numune gününden en az iki gün önce alınmış ve sonucu bilinen "
  "numunelerden hesaplanır. Koliform sonucu 24–48 saatte geldiği için daha yakın tarihli numunelerin sonucu karar anında "
  "bilinmez. Veride aynı bölgedeki iki numune arasındaki en kısa süre iki gün olduğundan bu kural hiçbir geçmiş numuneyi "
  "dışarıda bırakmaz; ancak ilke olarak gerçek kullanım koşulunu yansıtır. Geçmiş uygunsuzluk oranı, az sayıda gözlemde "
  f"uç değerler üretmemesi için Eşitlik ({{E:rate}}) ile yumuşatılmıştır; burada k bilinen uygunsuz numune sayısını, n "
  "bilinen geçmiş numune sayısını gösterir.")
EQ("rate", r("HIST_POS_RATE", plain=True) + r("=") + fr(r("k+0,1"), r("n+1")))
P("Bellek, eğitim ve testten bağımsız olarak tüm kayıtlardan yalnızca zaman sırasına göre kurulur. Bölge-gruplu "
  "doğrulamada test bölgesi eğitimde hiç bulunmaz; ancak o bölgenin daha önceki numunelerinin laboratuvar sonuçları, "
  "test kümesinde yer alsalar bile, sonraki numunelerin tahmininde girdi olarak kullanılır. Bu sonuçlar modeli eğitmek "
  f"için kullanılmaz. Bu durumun etkisini ayırmak için Tablo {{T:soguk}}'de tanımlanan soğuk ve ılık başlangıç senaryoları "
  "karşılaştırılmıştır. Soğuk ve ılık başlangıç aynı eğitilmiş modelle değerlendirildiğinden aradaki fark yalnızca test "
  "bölgesinin geçmişinin bilinmesinden kaynaklanır.")
TAB("soguk", "Soğuk ve ılık başlangıç tanımı", old="6", decimal=False)
H2("Modeller ve Hiperparametreler")
P(f"Çalışmada beş yöntem karşılaştırılmıştır: yalnız klor kuralı, lojistik regresyon (LR), LightGBM, XGBoost ve TabPFN "
  f"(Tablo {{T:model}}). Yalnız klor kuralı eğitilmeyen sabit bir dönüşümdür ve serbest klor c (mg/L) düştükçe riskin "
  f"arttığı varsayımını Eşitlik ({{E:klor}}) ile ifade eder.")
EQ("klor", r("p=") + fr(r("1"), r("1+exp") + par(fr(r("c−0,3"), r("0,1")))))
TAB("model", "Modeller ve aday hiperparametreler", old="7", decimal=False)
P("Ayar seçimi için her dış katın eğitim kısmında üç katlı iç doğrulama yapılmış ve dört aday ayardan iç doğrulamadaki "
  "PR-AUC değeri en yüksek olan seçilmiştir. İç doğrulama dış doğrulamayı taklit eder; örneğin bölge-gruplu dış "
  "doğrulamada iç doğrulama da bölge-gruplu yapılır. F1 ve duyarlılık (recall) için karar eşiği de iç doğrulama "
  "tahminlerinde F1 değerini en yüksek yapan eşik olarak belirlenmiştir. Test verisi ayar ve eşik seçiminde hiç kullanılmamıştır.")
H3("Kalibrasyon")
P("LR'de dengeli sınıf ağırlığı, ağaç modellerinde ise pozitif sınıf ağırlığı kullanıldığından bu modellerin ham "
  "olasılıkları gerçek uygunsuzluk oranından yüksektir. Kalibre edilmiş ağaç modellerinde ham olasılık p, Platt "
  f"ölçeklemesiyle Eşitlik ({{E:platt}})'teki gibi ya da izotonik regresyonla düzeltilmiştir. Kalibratörün a ve b "
  "katsayıları, eğitim kümesi içindeki bölge-gruplu iç katların test-dışı tahminleriyle öğrenilmiştir.")
EQ("platt", sub(r("p"), r("kal")) + r("=") + fr(r("1"), r("1+exp") + par(r("−") + par(r("a·logit") + par(r("p")) + r("+b")))))
H2("Doğrulama Protokolleri")
P(f"Kullanılan doğrulama protokolleri Tablo {{T:dogrulama}}'da verilmiştir. Ana protokol, bölgelerin eğitim ve test "
  "kümeleri arasında bölündüğü ZAPE-gruplu beş katlı çapraz doğrulamadır. Tabakalı, olay-gruplu ve ay-bloklu protokoller "
  "üç farklı rastgele tohumla (0, 1, 2) tekrarlanmış; nokta tahminleri numune başına üç tohumun ortalama olasılığı "
  "üzerinden hesaplanmıştır. İleri zincir deterministik olduğundan tek tohumla çalıştırılmıştır.")
TAB("dogrulama", "Doğrulama protokolleri", old="8", decimal=False)
H3("İstatistiksel birimler ve testler")
P("Başarı ölçütleri numune düzeyinde hesaplanmıştır. Aynı bölgenin numuneleri birbirinden bağımsız olmadığından "
  "belirsizlik birimi olarak bölge seçilmiş; %95 güven aralıkları bölgelerin yeniden örneklendiği bootstrap ile (1000 "
  "tekrar) elde edilmiştir (Efron ve Tibshirani, 1993). İki modelin ya da iki özellik setinin farkı, aynı numuneler "
  "üzerinde eşleştirilmiş bölge bootstrap'ı (2000 tekrar) ile sınanmış, çoklu karşılaştırmalar için Holm (1979) "
  f"düzeltmesi uygulanmıştır. Rutin alt kümenin güven aralıkları yalnızca {Z_R + Z_K} bölgenin yeniden örneklenmesine "
  "dayandığından geniştir.")
H2("Başarı Ölçütleri")
P("Sıralama başarısı ROC-AUC ve PR-AUC ile ölçülmüştür. PR-AUC'nin rastgele bir sınıflandırıcıdaki değeri test "
  "kümesinin pozitif oranına eşittir; bu nedenle farklı alt kümelerin PR-AUC değerleri her biri kendi pozitif oranıyla "
  "birlikte yorumlanmıştır. Kalibrasyon, tahminlerin eşit sayılı B = 10 kutuya ayrıldığı beklenen kalibrasyon hatası "
  f"(Eşitlik {{E:ece}}) ve Brier skoru (Eşitlik {{E:brier}}) ile değerlendirilmiştir. Burada n_b b. kutudaki numune "
  "sayısını, ȳ_b ve p̄_b o kutudaki gözlenen uygunsuzluk oranını ve ortalama tahmini, N toplam numune sayısını gösterir.")
EQ("ece", r("ECE", plain=True) + r("=") + nsum(r("b=1"), r("B"), fr(sub(r("n"), r("b")), r("N")) + par(
    sub(bar(r("y")), r("b")) + r("−") + sub(bar(r("p")), r("b")), "|", "|")))
EQ("brier", r("Brier", plain=True) + r("=") + fr(r("1"), r("N")) + nsum(r("i=1"), r("N"), sup(par(
    sub(r("p"), r("i")) + r("−") + sub(r("y"), r("i"))), r("2"))))
P("Alarm bütçesi, laboratuvarın öncelikli inceleyebileceği numune oranını ifade eder. Örneğin %10 bütçede en yüksek "
  "riskli görülen %10 numune için alarm verilir; bu alarmların yakaladığı uygunsuz numunelerin tüm uygunsuz numunelere "
  "oranı yakalama oranı olarak raporlanmıştır.")
H2("Yazılım Mimarisi ve Web Uygulaması")
P("Araştırma kodu Python ile yazılmış, sürüm kontrolü Git ile yapılmıştır. Deneyler, her biri test-dışı tahminleri "
  "ayrı bir dosyaya yazan ve kaldığı yerden devam edebilen 119 işten oluşan bir deney hattı ile çalıştırılmıştır. Özet "
  "tablolar, güven aralıkları ve şekiller bu tahmin dosyalarından otomatik olarak üretilir; raporda yer alan sayıların "
  "tamamı kodla yeniden üretilebilir.")
P("Sonuçların su idaresinde kullanılabilmesi için React ve TypeScript ile tarayıcıda çalışan bir risk izleme ve karar "
  f"destek uygulaması geliştirilmiştir (Tablo {{T:web}}). Uygulamada model, LightGBM ağaçlarının JSON biçiminde dışa "
  "aktarılmasıyla doğrudan tarayıcıda değerlendirilir; sunucu gerekmez. Özellik hesaplaması (hava pencereleri ve bölge "
  "belleği) Python'daki tanımlarla birebir aynı biçimde yeniden yazılmış ve 522 numunenin tamamında Python çıktısıyla "
  "karşılaştırılarak doğrulanmıştır. Uygulamanın modeli, numune anında kesin bilinmeyen özellikler çıkarılmış KATI + "
  "KALİTE + DAVRANIŞ özellik setiyle tüm veride eğitilmiş LightGBM modelidir; olasılıklar bölge-gruplu test-dışı "
  "tahminlerle öğrenilen Platt veya izotonik dönüşümle kalibre edilir. Her tahmin için karar yolları üzerinden hesaplanan "
  "özellik katkıları (log-odds ölçeğinde) gösterilir.")
TAB("web", "Web uygulamasının ekranları", decimal=False, head=["Ekran", "İşlev"], w=[4.0, 12.0], rows=[
    ["Genel bakış", "Çalışma tarihine göre son 365 günün özeti, yıllık numune türü ve uygunsuzluk oranı, belediye karşılaştırması, planlama özeti"],
    ["Yeni numune", "Tarih, belediye, bölge, kontrol türü, serbest klor, laboratuvar ve numuneyi alan personel ile kayıt; laboratuvar sonucu beklenmeden risk değerlendirmesi, etkili faktörler ve önerilen işlem"],
    ["Numune arşivi", "Tüm numunelerin filtrelenmesi, ayrıntı paneli ve laboratuvar sonucunun girilmesi; girilen sonuç bölge belleğine katılır"],
    ["Dağıtım bölgeleri", "Bölge profili, soğuk/ılık bellek durumu, klor geçmişi grafiği, sonraki rutin numune ve takip gereksinimi"],
    ["Planlama", "Gecikmiş ve yaklaşan rutin numuneler, uygunsuz sonuç sonrası takip numuneleri, klor kontrolleri, beklenen laboratuvar sonuçları"],
    ["Hava durumu", "Belediyelere göre günlük yağış ve sıcaklık, modelin kullandığı hava özellikleri, Open-Meteo arşivinden güncelleme"],
    ["Numune alma politikası", "Gözlenen numune aralıkları, yıllara göre kontrol türleri, düzenlenebilir kurum kuralları"],
    ["Model ve kalibrasyon", "Model kartı, güven aralıklı doğrulama sonuçları, güvenilirlik eğrileri ve alarm bütçesi simülasyonu"],
])

# ====================================================================== 4 SONUÇLAR
H1("DENEYSEL SONUÇLAR VE TARTIŞMA")
P("Bu bölümde, araştırma sorusunu yanıtlamak için yapılan analizlerin sonuçları sunulmuştur. Aksi belirtilmedikçe "
  "sonuçlar ZAPE-gruplu doğrulamaya aittir. Toplam 119 deney kombinasyonunun tamamı EK-1'de ve proje deposundaki tablolarda yer almaktadır.")
H2("Numune Alma Yanlılığı")
P(f"Test kümesi rutin ve soruşturma numuneleri olarak ayrıldığında sonuçlar değişmektedir (Şekil {{F:tur}}). "
  f"Rutin numunelerde pozitif oran yalnızca {pct(k_r.pozitif_orani)}'dir ve bu alt kümede yalnız klor kuralı PR-AUC "
  f"{tr(k_r.PR_AUC)}, ROC-AUC {tr(k_r.ROC_AUC)} vermektedir. TABAN özellikleriyle tüm veride eğitilen LightGBM ve XGBoost "
  f"rutin numunelerde yalnız klor kuralının gerisinde kalmaktadır (PR-AUC {tr(row('bellek', 'LGBM', 'zape_gruplu', 'TABAN', test='rutin').PR_AUC)} "
  f"ve {tr(row('bellek', 'XGB', 'zape_gruplu', 'TABAN', test='rutin').PR_AUC)}). Yalnız rutin numunelerle eğitmek rutin "
  "başarısını bir miktar artırmakla birlikte fark istatistiksel olarak anlamlı değildir.")
FIGR("tur", FIG + "S1_numune_turu.png", "Eğitim ve test numune türüne göre PR-AUC (ZAPE-gruplu, TABAN; kesikli çizgi: test pozitif oranı)", 15)
P(f"Soruşturma numunelerinde ise tüm veriyle eğitilen ağaç modellerinin başarısı yüksektir (LightGBM PR-AUC "
  f"{tr(row('bellek', 'LGBM', 'zape_gruplu', 'TABAN', test='sorusturma').PR_AUC)}, rastgele düzey {tr(k_i.pozitif_orani)}). "
  "Yalnız rutin numunelerle eğitilen modeller soruşturma numunelerinde test edildiğinde başarı anlamlı biçimde düşmektedir. "
  f"Eğitim ve test türlerinin tüm kombinasyonları Tablo {{T:t9a}}–{{T:t10b}}'de verilmiştir.")
TAB("t9a", "Numune türü matrisi, ZAPE-gruplu, TABAN (PR-AUC [%95 GA])", old="9a")
TAB("t9b", "Numune türü matrisi, ZAPE-gruplu, tam bellek (PR-AUC [%95 GA])", old="9b")
TAB("t10a", "Numune türü matrisi, ileri zincir, TABAN (PR-AUC [%95 GA])", old="10a")
TAB("t10b", "Numune türü matrisi, ileri zincir, tam bellek (PR-AUC [%95 GA])", old="10b")
P("Buna göre modellerin yüksek genel başarısının büyük bölümü soruşturma numunelerinden gelmektedir. Asıl erken uyarı "
  "senaryosu olan rutin izlemede hiçbir model yalnız klor kuralını anlamlı biçimde geçememektedir.")

H2("Bölge Belleğinin Bileşenleri")
P(f"Dört özellik setinin karşılaştırması Şekil {{F:bellek}} ve Tablo {{T:t11}}'de, eşleştirilmiş farklar Tablo {{T:t12}}'de "
  "verilmiştir. Ağaç modellerinde yalnız KALİTE grubu, yalnız DAVRANIŞ grubundan daha yüksek PR-AUC vermektedir. KALİTE "
  "grubunun üzerine DAVRANIŞ grubunu eklemek ağaçlarda neredeyse hiçbir kazanç sağlamazken, DAVRANIŞ grubunun üzerine "
  "KALİTE grubunu eklemek LightGBM'de anlamlı bir kazanç sağlamaktadır. Lojistik regresyonda ise iki grup birlikte en iyi "
  "sonucu vermektedir. Ağaç modellerinde bellekli setlerin TABAN'a göre kazancı 0,05–0,14 PR-AUC düzeyindedir; ancak 72 "
  "bölge ile bu farkların güven aralıkları sıfırı içermektedir.")
FIGR("bellek", FIG + "S2_bellek_gruplari.png", "Bellek gruplarının katkısı (ZAPE-gruplu, PR-AUC ve %95 güven aralığı)", 15)
TAB("t11", "Özellik setlerine göre başarı (ZAPE-gruplu)", old="11")
TAB("t12", "Bellek gruplarının eşleştirilmiş karşılaştırması (PR-AUC farkı, Holm düzeltmeli)", old="12")

H2("Yeni Bölgede Soğuk ve Ilık Başlangıç")
iw = R.iw
iwp = iw[iw.olcut == "PR-AUC"]
P(f"Ilık başlangıç, tüm modellerde ve tüm bellek setlerinde soğuk başlangıçtan daha iyidir; PR-AUC farkı {tr(iwp.fark.min())} "
  f"ile {tr(iwp.fark.max())} arasındadır (Şekil {{F:soguk}}, Tablo {{T:t13}}). Soğuk başlangıçta bellekli ağaç modelleri ve "
  "TabPFN, hiç bellek kullanmayan TABAN modelinin gerisinde kalmaktadır. Bunun nedeni, eğitimde “geçmişi olmayan numune” "
  f"durumunun büyük ölçüde soruşturma numunelerine karşılık gelmesidir: bilinen geçmişi sıfır olan {int(x0.n)} numunenin "
  f"{pct(x0.sorusturma_payi, 0)}'ı soruşturma numunesidir ve {int(x0.uygunsuz)}'si uygunsuzdur (Tablo {{T:t14}}). "
  "Model, geçmişin yokluğunu bir risk işareti olarak öğrenmiştir.")
FIGR("soguk", FIG + "S3_soguk_ilik.png", "Tam bellekli modelin ılık ve soğuk başlangıçtaki PR-AUC değeri (gri: bellek kullanmayan model)", 14.5)
TAB("t13", "Ilık − soğuk ve soğuk − bellek yok karşılaştırması (PR-AUC)", old="13")
TAB("t14", "Test bölgesinin bilinen geçmiş uzunluğuna göre başarı (tam bellek, PR-AUC)", old="14")
P(f"Uzun geçmişi olan (11 ve daha fazla bilinen numune) {int(x11.n)} numunede, ki bunların neredeyse tamamı rutin "
  f"numunedir, ılık başlangıçta bile PR-AUC {tr(x11.ilik_PR)} düzeyindedir. Bellekten gelen kazanç esas olarak kısa geçmişi "
  "olan, çoğunlukla soruşturma sürecindeki bölgelerde ortaya çıkmaktadır.")

H2("Tekrarlı Numuneler ve Olay Gruplaması")
P(f"Ardışık numuneler arasındaki gün farkı numune türüne göre çok farklıdır (Şekil {{F:gun}}, Tablo {{T:t15}}). Rutin "
  f"numuneler yaklaşık iki ayda bir alınmaktadır (medyan {gd.loc['rutin', 'medyan']:.0f} gün) ve yalnızca "
  f"{pct(gd.loc['rutin', '<=30_%'] / 100)}'si bir önceki numuneden 30 gün içinde alınmıştır. Soruşturma numunelerinin ise "
  f"{pct(gd.loc['sorusturma', '<=14_%'] / 100, 0)}'si 14 gün içindedir. Tekrar numuneleri büyük ölçüde soruşturma sürecine aittir.")
FIGR("gun", FIG + "S4_gun_farki.png", "Aynı bölgede ardışık numuneler arasındaki gün farkının dağılımı (logaritmik eksen)", 15)
TAB("t15", "Gün farkı dağılımı (gün)", old="15")
TAB("t16", "Olay grupları", old="16")
P(f"Aynı bölgede ardışık numuneler arası süre 7, 14 veya 30 günden kısa olan numuneler tek bir olay olarak gruplanmış ve "
  f"olaylar eğitim ile test arasında bölünmüştür (Tablo {{T:t16}}). Olay-gruplu sonuçlar, aynı bölgeyi eğitimde ve testte "
  f"bulundurabildiği için tabakalı protokolle karşılaştırılmıştır (Tablo {{T:t17}}). Olay gruplaması başarıyı düşürmemiştir; "
  "tekrar numunelerinden kaynaklanan bir şişme gözlenmemiştir.")
TAB("t17", "Olay-gruplu doğrulama ile tabakalı doğrulamanın karşılaştırması (PR-AUC [%95 GA])", old="17")

H2("Yıllara Göre Numune Alma Politikası")
P(f"Rutin numune sayısı 2008–2024 boyunca sabit kalmış, soruşturma numuneleri ise 2015'ten sonra artmıştır (Şekil {{F:yil}}, "
  f"Tablo {{T:t18}}). 2024 yılında 42 soruşturma numunesi 29 farklı bölgeden alınmış, ancak yalnızca 2'si uygunsuz çıkmıştır. "
  "Önceki yıllarda soruşturma numunelerinin yaklaşık yarısı uygunsuz olduğundan bu yıl bir tarama kampanyasına işaret "
  f"etmektedir. İleri zincirde bellekli modeller 2024'te rastgeleden kötü sıralama yapmıştır (ROC-AUC LR {tr(yy.loc[2024, 'LR'])}, "
  f"LightGBM {tr(yy.loc[2024, 'LGBM'])}, XGBoost {tr(yy.loc[2024, 'XGB'])}); yalnız klor kuralı ise {tr(yy.loc[2024, 'KLOR'])} "
  f"ile çalışmaya devam etmiştir (Tablo {{T:t19}}). 2025'te yalnızca soruşturma numunesi bulunmaktadır ve yalnız klor kuralı "
  f"ROC-AUC {tr(yy.loc[2025, 'KLOR'])} ile tüm modellerden iyidir. Bu bulgular, numune alma politikası değiştiğinde öğrenen "
  "modellerin başarısının değiştiğini, fiziksel bir eşik olan klor kuralının ise etkilenmediğini göstermektedir.")
FIGR("yil", FIG + "S5_yillik.png", "Yıllara göre numune türü (üstte) ve uygunsuzluk oranı (altta)", 14)
TAB("t18", "Yıllık özet", old="18")
TAB("t19", "İleri zincirde yıllık ROC-AUC (yalnız klor: TABAN; diğerleri tam bellek)", old="19")

H2("Kalibrasyon")
P(f"Ham LightGBM ve XGBoost olasılıkları abartılıdır; ZAPE-gruplu doğrulamada ortalama tahminleri "
  f"{tr(kz.loc['LGBM', 'ort_tahmin'])} ve {tr(kz.loc['XGB', 'ort_tahmin'])}, gerçek oran ise {tr(kz.loc['LGBM', 'gercek_oran'])}'dir "
  f"(Şekil {{F:kal}}, Tablo {{T:t20}}). Platt ve izotonik kalibrasyon ECE değerini {tr(kz.loc['LGBM', 'ECE'])}'dan "
  f"{tr(cal_trees.min(), 3)}–{tr(cal_trees.max(), 3)} aralığına indirmektedir. TabPFN, sınıf ağırlığı kullanmadığı için ek "
  f"kalibrasyon olmadan ECE {tr(kz.loc['TABPFN', 'ECE'], 3)} vermektedir ve Brier skoru açısından kalibre ağaçlarla "
  f"arasındaki fark anlamlı değildir (Tablo {{T:t21}}). İleri zincirde tüm modellerin kalibrasyonu bozulmaktadır; "
  "kalibrasyon eğitim dönemindeki numune politikasına bağlıdır.")
FIGR("kal", FIG + "S6_guvenilirlik.png", "Güvenilirlik eğrileri (ZAPE-gruplu, tam bellek)", 10)
TAB("t20", "Kalibrasyon ölçütleri (tam bellek; köşeli parantez: %95 GA)", old="20")
TAB("t21", "TabPFN ile diğer modellerin Brier skoru farkı (negatif fark TabPFN lehine)", old="21")

H2("Alarm Bütçeleri")
P(f"Tüm numunelerde bellekli modeller %15 bütçeyle uygunsuz numunelerin yaklaşık %60'ını yakalarken yalnız klor kuralı "
  f"%23'ünü yakalamaktadır (Şekil {{F:alarm}}, Tablo {{T:t22}}). Ancak bu fark alt kümelerde kaybolmaktadır: rutin numunelerde "
  "%20 ve üzeri bütçelerde yalnız klor kuralı bellekli modellere eşit ya da onlardan iyidir; bellekli modellerin rutin "
  "numunelerdeki avantajı yalnızca %5–10 gibi küçük bütçelerde görülmektedir.")
FIGR("alarm", FIG + "S7_alarm.png", "Alarm bütçesine göre yakalanan uygunsuzluk oranı (ZAPE-gruplu)", 15)
TAB("t22", "Alarm bütçelerinde yakalama oranı / alarm kesinliği (ZAPE-gruplu)", old="22")

H2("Vekil Testi ve Duyarlılık Analizleri")
P(f"Numune türü modele verilmese de özellikler onu dolaylı olarak taşıyabilir. Bunu ölçmek için aynı özelliklerle hedef "
  f"yerine numune türünü tahmin eden bir model eğitilmiştir (Şekil {{F:vekil}}, Tablo {{T:t23}}). Yalnızca “soruşturma mı?” "
  f"bilgisi uygunsuzluğu ROC-AUC {tr(v_type.ROC_AUC)} ile ayırmaktadır. TABAN özellikleri bile numune türünü ROC-AUC "
  f"{tr(v['TABAN'].ROC_AUC)} ile ayırmaktadır; bunun nedeni, klor talebi göstergesinin yalnızca rutin numunelerde, klor "
  "eksikliğinin ise yalnızca soruşturma numunelerinde görülmesidir. Örnekleme davranışı özellikleri eklendiğinde numune "
  f"türü ROC-AUC {tr(v['TABAN+DAVRANIS'].ROC_AUC, 3)} ile neredeyse kusursuz biçimde ayırt edilmektedir.")
FIGR("vekil", FIG + "S8_vekil.png", "Özellik setlerinin numune türünü ayırt etme gücü (ZAPE-gruplu, ROC-AUC)", 12)
TAB("t23", "Vekil testi", old="23")
P(f"Numune anında kesin bilinmeyen ya da türü ele veren özellikler (numune günü hava değerleri ve bulanıklık tabanlı klor "
  f"talebi göstergesi) çıkarılarak oluşturulan KATI setle sonuçlar neredeyse değişmemiştir (Tablo {{T:t24}}). Aynı yıl-aydaki "
  f"tüm numunelerin birlikte tutulduğu ay-bloklu doğrulamada da başarı düşmemiştir (Tablo {{T:t25}}); bu nedenle sonuçlar "
  "yakın tarihli kampanyaların hava değerleri üzerinden ezberlenmesiyle açıklanamaz.")
TAB("t24", "KATI set ile TABAN tabanlı setin karşılaştırması (ZAPE-gruplu)", old="24")
TAB("t25", "Ay-bloklu doğrulama ile ZAPE-gruplu doğrulamanın karşılaştırması", old="25")

H2("Web Uygulaması")
P(f"Geliştirilen uygulamanın genel bakış ekranı Şekil {{F:pano}}'da, yeni numune kaydı ve risk değerlendirmesi ekranı "
  f"Şekil {{F:risk}}'te, model ve kalibrasyon ekranı Şekil {{F:modelek}}'te verilmiştir. Risk değerlendirmesinde tahmini "
  "olasılık, risk seviyesi, bölgenin bellek durumu (soğuk/ılık), yalnız klor kuralının sonucu, tahmini en çok etkileyen "
  "faktörler ve kurum kurallarına göre önerilen işlem birlikte gösterilmektedir. Rutin numunelerde modelin yalnız klor "
  "kuralından anlamlı biçimde iyi olmadığı uyarısı, araştırmanın bulgularıyla tutarlı olarak arayüzde yer almaktadır. "
  "Tarayıcıdaki hesaplamanın Python ile eşitliğini sınayan test, 522 numunenin tamamında olasılık farkını 10⁻¹⁵ "
  "düzeyinde bulmuştur.")
FIGR("pano", SHOT + "pano.png", "Web uygulaması, genel bakış ekranı", 15)
FIGR("risk", SHOT + "risk.png", "Web uygulaması, yeni numune kaydı ve risk değerlendirmesi", 15)
FIGR("modelek", SHOT + "model.png", "Web uygulaması, model ve kalibrasyon ekranı", 15)

H2("Tartışma")
P("Bulgular, modellerin hem su kalitesi riskini hem de numune alma politikasını öğrendiğini ve bu veride ikisinin "
  f"birbirinden kolayca ayrılamadığını göstermektedir. Gerçek riskin öğrenildiğini gösteren kanıtlar şunlardır: serbest klor "
  f"tek başına rutin numunelerde ROC-AUC {tr(k_r.ROC_AUC)} vermekte ve politika değişiminden etkilenmemektedir; bölge "
  "belleğindeki kazancın çoğu su kalitesi geçmişinden gelmektedir; sonuçlar sızıntı şüphesi taşıyan özellikler "
  "çıkarıldığında ve olay veya ay bazında gruplama yapıldığında değişmemektedir.")
P(f"Politikanın öğrenildiğini gösteren kanıtlar ise şunlardır: numune türü tek başına uygunsuzluğu ROC-AUC {tr(v_type.ROC_AUC)} "
  "ile ayırmakta ve bellek özellikleri türü neredeyse kusursuz biçimde yeniden üretmektedir; genel başarının büyük kısmı "
  "soruşturma numunelerinden gelmektedir; soğuk başlangıçta bellekli modeller bellek kullanmayan modelin gerisine "
  "düşmektedir; 2024'te soruşturma bir taramaya dönüştüğünde bellekli modeller rastgeleden kötü sıralama yapmıştır.")
P("Uygulama açısından, sistem rutin izlemede kullanılacaksa beklenen başarı için rutin alt kümedeki sonuçlar esas "
  "alınmalıdır. Bu senaryoda düşük klor eşiğinin temel alınması ve bölgenin geçmiş sonuçlarından gelen bilginin küçük bir "
  "alarm bütçesinde önceliklendirme için eklenmesi önerilmektedir. Soruşturma sürecindeki takip numunelerinde bellekli "
  "modeller daha yararlıdır. Model olasılıkları kullanılacaksa kalibrasyon gereklidir ve numune politikası "
  "değiştiğinde yenilenmelidir.")

# ====================================================================== 5 SONUÇ
H1("SONUÇ")
P(f"Bu projede, içme suyunda koliform uygunsuzluğunu numune anında bilinen bilgilerle tahmin eden modeller geliştirilmiş "
  f"ve eğitimde görülmemiş bölgelerde değerlendirilmiştir. Bellekli LightGBM modeli ZAPE-gruplu doğrulamada ROC-AUC "
  f"{tr(lgbm_full.ROC_AUC)} ve PR-AUC {tr(lgbm_full.PR_AUC)} değerine ulaşmıştır; rastgele bir sınıflandırıcının PR-AUC değeri "
  f"{tr(lgbm_full.pozitif_orani)}'dir. TabPFN aynı düzeyde başarı ({tr(tpf_full.PR_AUC)}) ve ek kalibrasyon gerektirmeyen "
  f"olasılıklar üretmiş, zamana göre ileriye testte ise bellekli lojistik regresyon en yüksek PR-AUC değerini "
  f"({tr(lr_fwd.PR_AUC)}) vermiştir.")
P("Araştırma sorusuna verilen yanıt, modellerin su kalitesi riskini bir ölçüde öğrendiği, ancak raporlanan genel başarının "
  "önemli bir kısmının numune alma ve soruşturma politikasının izlerinden kaynaklandığıdır. Rutin izlemede modeller yalnız "
  "klor kuralını anlamlı biçimde geçememektedir. Bu bulgu, su kalitesi tahmininde genel başarının numune türüne göre "
  "ayrıştırılarak raporlanması gerektiğini göstermektedir.")
H2("Katkılar")
BL([
    "Yayımlanmış veri setindeki etiketleme hatası tespit edilmiş ve düzeltilmiştir.",
    "Laboratuvar gecikmesine uygun, sızıntısız bir bölge belleği tasarlanmış ve bileşenlerinin katkısı ayrıştırılmıştır.",
    "Beş farklı doğrulama protokolü, bölge düzeyinde belirsizlik ve çoklu karşılaştırma düzeltmesiyle sonuçların sağlamlığı sınanmıştır.",
    "Model başarısında numune alma politikasının payı nicel olarak gösterilmiştir.",
    "Sonuçlar, Python hesaplamasıyla eşitliği doğrulanmış, tarayıcıda çalışan bir karar destek uygulamasına dönüştürülmüştür.",
])
H2("Sınırlılıklar")
BL([
    f"Veri küçüktür ({N} numune, {NPOS} uygunsuz, {NZ} bölge); rutin alt kümede yalnızca {R.POS_R} uygunsuz numune ve {Z_R + Z_K} bölge bulunmaktadır.",
    "Tüm soruşturma numuneleri tek belediyededir ve 2025'te rutin numune yoktur; numune türünün etkisi yer ve zaman etkisinden tam olarak ayrıştırılamamaktadır.",
    "Soruşturmanın açılma nedeni (şikâyet, önceki pozitif sonuç, bakım çalışması vb.) veride bulunmamaktadır.",
    "Hava verisi belediye merkezleri için hesaplanmış yeniden analiz verisidir ve bölge içindeki yerel farkları yansıtmaz.",
    "TabPFN grafik işlemci olmadan çalıştırıldığı için aday ayar sayısı sınırlı tutulmuştur.",
])
H2("Gelecek Çalışmalar")
P("Daha fazla belediyeden ve daha fazla rutin izleme bölgesinden veri toplanması, soruşturma nedenlerinin kayıt altına "
  "alınması, bölge düzeyinde hava ve şebeke (basınç, arıza, bakım) bilgisinin eklenmesi ve uygulamanın bir su idaresinde "
  "küçük ölçekli bir pilot çalışmayla sınanması, bu çalışmanın doğal devamı olarak önerilmektedir.")

# ====================================================================== KAYNAKÇA
REFS = [
    "Chen, T. ve Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, San Francisco, 785-794. DOI: 10.1145/2939672.2939785.",
    "de Castro Paula, R., Sakurada, L., Varanda, M.J., Leitão, P., Soares, J. ve Teixeira, C. (2026). Tech4Aqua: Multiparametric physicochemical and meteorological dataset with domain-driven feature engineering for microbiological water quality early warning in Northern Portuguese reservoirs. Mendeley Data, Sürüm 1. DOI: 10.17632/wsdv84866b.1.",
    "Efron, B. ve Tibshirani, R.J. (1993). An Introduction to the Bootstrap. New York: Chapman & Hall.",
    "Guo, C., Pleiss, G., Sun, Y. ve Weinberger, K.Q. (2017). On calibration of modern neural networks. Proceedings of the 34th International Conference on Machine Learning, PMLR 70, 1321-1330.",
    "Haq, I., Ador, M.Y.H. ve Nobrega, D. (2026). Use of machine learning to detect Escherichia coli in drinking water in Bangladesh. PLOS ONE, 21 (8), e0343606. DOI: 10.1371/journal.pone.0343606.",
    "Hersbach, H., Bell, B., Berrisford, P. ve diğ. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society, 146 (730), 1999-2049. DOI: 10.1002/qj.3803.",
    "Hollmann, N., Müller, S., Purucker, L., Krishnakumar, A., Körfer, M., Hoo, S.B., Schirrmeister, R.T. ve Hutter, F. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637 (8045), 319-326. DOI: 10.1038/s41586-024-08328-6.",
    "Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, 6 (2), 65-70.",
    "Kaufman, S., Rosset, S. ve Perlich, C. (2011). Leakage in data mining: Formulation, detection, and avoidance. Proceedings of the 17th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, San Diego, 556-563. DOI: 10.1145/2020408.2020496.",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. ve Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems 30, 3146-3154.",
    "Koçyiğit, G. ve Sınır, R. (2026). Machine learning applications in predicting the microbiological quality of public fountain waters: A case study of Bayburt province. Black Sea Journal of Engineering and Science, 9 (5), 2365-2372. DOI: 10.34248/bsengineering.1990047.",
    "Niculescu-Mizil, A. ve Caruana, R. (2005). Predicting good probabilities with supervised learning. Proceedings of the 22nd International Conference on Machine Learning, Bonn, 625-632. DOI: 10.1145/1102351.1102430.",
    "Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods, (Ed: Smola, A.J., Bartlett, P., Schölkopf, B. ve Schuurmans, D.), Advances in Large Margin Classifiers, Cambridge: MIT Press, 61-74.",
    "Roberts, D.R., Bahn, V., Ciuti, S. ve diğ. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography, 40 (8), 913-929. DOI: 10.1111/ecog.02881.",
    "Saito, T. ve Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10 (3), e0118432. DOI: 10.1371/journal.pone.0118432.",
    "World Health Organization (2022). Guidelines for Drinking-Water Quality: Fourth Edition Incorporating the First and Second Addenda. Geneva: World Health Organization.",
    "Zadrozny, B. ve Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. Proceedings of the Eighth ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, Edmonton, 694-699. DOI: 10.1145/775047.775151.",
    "Zippenfenig, P. (2023). Open-Meteo.com Weather API [Yazılım]. Zenodo. DOI: 10.5281/zenodo.7970649.",
]

# ====================================================================== EKLER
EK = []
for i, (rj, key) in enumerate((("zape_gruplu", "A1"), ("tabakali", "A2"), ("ileri_zincir", "A3"))):
    o = OLD[key]
    cap = o["cap"].split(". ", 1)[1]
    EK.append({"t": "table", "num": f"A.{i + 1}", "cap": "Tam sonuç tablosu, " + dec(cap[0].lower() + cap[1:]),
               "head": o["head"], "rows": [[dec(c) for c in r_] for r_ in o["rows"]], "w": o["w"], "note": None})
o = OLD["26"]
EK2 = {"t": "table", "num": "B.1", "cap": "Proje dosyaları ve görevleri", "head": o["head"],
       "rows": o["rows"] + [["web/", "Tarayıcıda çalışan risk izleme ve karar destek uygulaması (React, TypeScript)"],
                            ["experiments/f_web_veri.py", "Uygulamanın model, veri ve doğrulama dosyalarını üretir"]], "w": o["w"], "note": None}


# ====================================================================== etiketleri çöz
def resolve(s):
    return re.sub(r"\{([TFE]:[a-z0-9]+)\}", lambda m: LABEL[m.group(1)], s)


for b in B:
    if b["t"] in ("p", "note"):
        b["x"] = resolve(b["x"])
    if b["t"] == "bullets":
        b["x"] = [resolve(x) for x in b["x"]]

ABBR = [
    ("AUC", "Eğri altında kalan alan (Area Under the Curve)"),
    ("CI", "Denetim kontrolü (Controlo de Inspeção)"),
    ("CR1, CR2", "Rutin kontrol programları (Controlo de Rotina 1, 2)"),
    ("D", "Numune günü"),
    ("ECE", "Beklenen kalibrasyon hatası (Expected Calibration Error)"),
    ("ERA5", "ECMWF beşinci nesil atmosferik yeniden analiz verisi"),
    ("EWMA", "Üstel ağırlıklı hareketli ortalama (Exponentially Weighted Moving Average)"),
    ("GA", "Güven aralığı"),
    ("LR", "Lojistik regresyon"),
    ("PR", "Hassasiyet-duyarlılık (Precision-Recall)"),
    ("ROC", "Alıcı işletim karakteristiği (Receiver Operating Characteristic)"),
    ("TabPFN", "Tablo verisi için önceden eğitilmiş temel model (Tabular Prior-data Fitted Network)"),
    ("ZAPE", "Su dağıtım bölgesi (Zona de Abastecimento)"),
    ("α", "EWMA ağırlık katsayısı"),
]

json.dump({"blocks": B, "refs": REFS, "ek": EK, "ek2": EK2, "abbr": ABBR},
          open(OUT + "icerik.json", "w"), ensure_ascii=False, indent=1)
print(len(B), "blok;", sum(b["t"] == "table" for b in B), "tablo;", sum(b["t"] == "fig" for b in B), "şekil;",
      sum(b["t"] == "eq" for b in B), "eşitlik")
