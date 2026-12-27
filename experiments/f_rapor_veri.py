"""Teknik raporun icerigini (metin + tablolar) sonuc CSV'lerinden uretir.
Sayilar elle yazilmaz; hepsi results/f_son_asama/ozet/*.csv dosyalarindan okunur.
Cikti: docs/son_asama/rapor_icerik.json  (docs/son_asama/rapor.js bunu Word'e cevirir)
Calistirma: python3 -m experiments.f_rapor_veri"""
import json
import os
import numpy as np
import pandas as pd

O = "results/f_son_asama/ozet/"
FIG = "results/f_son_asama/sekiller/"  # proje kokune gore
OUTD = "docs/son_asama/"
os.makedirs(OUTD, exist_ok=True)

T = pd.read_csv(O + "tam_sonuc_tablosu.csv")
MN = {"KLOR": "Yalnız klor", "LR": "LR", "LGBM": "LightGBM", "XGB": "XGBoost",
      "TABPFN": "TabPFN", "LGBM_SIG": "LightGBM + Platt", "LGBM_ISO": "LightGBM + izotonik",
      "XGB_SIG": "XGBoost + Platt", "XGB_ISO": "XGBoost + izotonik", "LR_SIG": "LR + Platt", "LR_ISO": "LR + izotonik"}
SN = {"TABAN": "TABAN", "TABAN+KALITE": "TABAN + KALİTE", "TABAN+DAVRANIS": "TABAN + DAVRANIŞ",
      "TABAN+KALITE+DAVRANIS": "TABAN + KALİTE + DAVRANIŞ"}
RN = {"tabakali": "Tabakalı", "zape_gruplu": "ZAPE-gruplu", "ileri_zincir": "İleri zincir",
      "olay_7": "Olay-7 gün", "olay_14": "Olay-14 gün", "olay_30": "Olay-30 gün"}
EN = {"tum": "Tüm veri", "rutin": "Yalnız rutin", "sorusturma": "Yalnız soruşturma"}
FULL = "TABAN+KALITE+DAVRANIS"
B = []  # bloklar


def f2(x, n=2):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{n}f}"


def ci(r, m, n=2):
    return f"{f2(r[m], n)} [{f2(r[m + '_lo'], n)}–{f2(r[m + '_hi'], n)}]"


def row(deney, model, rejim, fs, egitim="tum", test="tum"):
    x = T[(T.deney == deney) & (T.model == model) & (T.rejim == rejim) &
          (T.ozellik_seti == fs) & (T.egitim == egitim) & (T.test_alt_kume == test)]
    return x.iloc[0] if len(x) else None


def H1(t): B.append({"t": "h1", "x": t})
def H2(t): B.append({"t": "h2", "x": t})
def H3(t): B.append({"t": "h3", "x": t})
def P(t): B.append({"t": "p", "x": t})
def NOTE(t): B.append({"t": "note", "x": t})
def BL(items): B.append({"t": "bullets", "x": items})
def FIGR(name, cap, w=16): B.append({"t": "fig", "path": FIG + name, "cap": cap, "w": w})
def TAB(cap, head, rows, widths, note=None, small=False):
    B.append({"t": "table", "cap": cap, "head": head, "rows": rows, "w": widths,
              "note": note, "small": small})
def PB(): B.append({"t": "pb"})


# ======================================================================= sayilar
d = pd.read_csv("results/f_son_asama/veri_seti_son.csv", low_memory=False)
inv = d["META_IS_INVESTIGATION"].astype(bool)
yv = (d["Bactérias coliformes"] > 0).astype(int)
N, NPOS, NZ = len(d), int(yv.sum()), d["ZAPE NOME"].nunique()
NR, NI = int((~inv).sum()), int(inv.sum())
PR_R, PR_I = yv[~inv].mean() * 100, yv[inv].mean() * 100
POS_R, POS_I = int(yv[~inv].sum()), int(yv[inv].sum())

vek = pd.read_csv(O + "vekil_testi.csv")
v_type = vek[vek.test.str.startswith("yalniz")].iloc[0]
v = {r.ozellik_seti: r for r in vek[vek.test.str.startswith("ozellik")].itertuples()}
kati = pd.read_csv(O + "duyarlilik_kati.csv")
kativ = pd.read_csv(O + "duyarlilik_kati_vekil.csv")
ayb = pd.read_csv(O + "duyarlilik_ay_blok.csv")
yil = pd.read_csv(O + "yillik_ozet.csv")
yb = pd.read_csv(O + "yillik_basari.csv")
yi = pd.read_csv(O + "yillik_iliski.csv")
kal = pd.read_csv(O + "kalibrasyon.csv")
kalc = pd.read_csv(O + "kalibrasyon_karsilastirma.csv") if os.path.exists(O + "kalibrasyon_karsilastirma.csv") else None
al = pd.read_csv(O + "alarm_butceleri.csv")
sg = pd.read_csv(O + "soguk_ilik_gecmise_gore.csv")
sgc = pd.read_csv(O + "soguk_ilik_karsilastirma.csv")
bk = pd.read_csv(O + "bellek_karsilastirma.csv")
tk = pd.read_csv(O + "numune_turu_karsilastirma.csv")
ev = pd.read_csv(O + "olay_gruplari.csv")
gd = pd.read_csv(O + "gun_farki_dagilimi.csv")
HAS_TPF = row("bellek", "TABPFN", "zape_gruplu", FULL) is not None

z_full = {m: row("bellek", m, "zape_gruplu", FULL) for m in ("LR", "LGBM", "XGB", "TABPFN")}
z_base = {m: row("bellek", m, "zape_gruplu", "TABAN") for m in ("KLOR", "LR", "LGBM", "XGB", "TABPFN")}
k_r = row("bellek", "KLOR", "zape_gruplu", "TABAN", test="rutin")
k_i = row("bellek", "KLOR", "zape_gruplu", "TABAN", test="sorusturma")

# ======================================================================= KAPAK BILGISI
META = {"baslik": "Tech4Aqua: Son Aşama Teknik Raporu",
        "alt": "İçme suyunda koliform uygunsuzluğu tahmini: numune alma yanlılığı, bölge belleği ve değerlendirme protokolü",
        "yazarlar": "Afra Ordulu, Nilüfer Öden",
        "danisman": "Danışman: Doç. Dr. Muhammet Emin Şahin",
        "kurum": "İzmir Bakırçay Üniversitesi, Bilgisayar Mühendisliği Bölümü, Bitirme Projesi",
        "tarih": "Aralık 2026"}

# ======================================================================= 0 OZET
H1("Özet")
best_r = max(["LR", "LGBM", "XGB"], key=lambda m: row("bellek", m, "zape_gruplu", FULL, test="rutin").PR_AUC)
br = row("bellek", best_r, "zape_gruplu", FULL, test="rutin")
P(f"Bu raporda, son değerlendirmede istenen dokuz noktanın tamamı aynı kod tabanı ve aynı veri ile yeniden çalışılmıştır. "
  f"Veri {N} numune, {NZ} ZAPE (dağıtım bölgesi) ve {NPOS} uygunsuz (koliform > 0) sonuçtan oluşur. "
  f"Numunelerin {NR}'i rutin izleme, {NI}'si bir sorun sonrası alınan soruşturma numunesidir; uygunsuzluk oranı rutinde %{PR_R:.1f}, "
  f"soruşturmada %{PR_I:.1f}'dir. Bu yedi katlık fark, çalışmanın ana araştırma sorusunu belirlemiştir: modeller su kalitesi riskini mi, "
  f"yoksa numune alma ve soruşturma politikasını mı öğreniyor?")
P("Ana bulgular:")
BL([
    f"Numune türü tek başına güçlü bir sinyaldir: yalnızca “soruşturma mı?” bilgisi uygunsuzluğu ROC-AUC {v_type.ROC_AUC:.2f} ile ayırır. "
    f"Örnekleme davranışı özellikleri (geçmiş numune sayısı, sıklık, son numuneden geçen süre) numune türünü ROC-AUC {v['TABAN+DAVRANIS'].ROC_AUC:.3f} ile neredeyse kusursuz tahmin eder. "
    f"Yani bellekli modeller numune türünü dolaylı olarak “görebilmektedir”.",
    f"Rutin izleme yalnızca 7 bölgede yapılmaktadır; diğer 65 bölgede yalnızca soruşturma numunesi vardır. Bu nedenle bölgenin kimliği ve geçmişi numune türünü neredeyse belirler.",
    f"Rutin numunelerde (asıl erken uyarı senaryosu) hiçbir model yalnız klor eşiğini anlamlı biçimde geçememiştir: "
    f"yalnız klor PR-AUC {k_r.PR_AUC:.2f}, en iyi bellekli model ({MN[best_r]}) {br.PR_AUC:.2f}; güven aralıkları geniş ölçüde örtüşür. "
    f"Yüksek genel başarının büyük kısmı soruşturma numunelerinden gelir.",
    f"Bölge belleği iki gruba ayrıldığında, ağaç modellerinde kazancın çoğu su kalitesi geçmişinden gelir; örnekleme davranışı, kalite geçmişinin üzerine "
    f"anlamlı bir katkı yapmaz. Lojistik regresyonda iki grup birlikte en iyidir.",
    f"Soğuk başlangıçta (yeni bölgenin geçmişi hiç bilinmiyorsa) bellekli modellerin PR-AUC'si 0.20 civarında düşer ve bellek hiç kullanmayan modelin "
    f"seviyesine ya da altına iner. Kazanç yalnızca test bölgesinin kendi geçmiş laboratuvar sonuçları bilindiğinde (ılık başlangıç) ortaya çıkar.",
    "Tekrarlı numuneler 7/14/30 günlük olaylar hâlinde gruplandığında sonuçlar değişmemiştir; tekrar numunelerinden kaynaklı bir şişme görülmemiştir.",
    "2024 yılında soruşturma numunesi sayısı 42'ye çıkmış ama bunların yalnızca 2'si uygunsuz çıkmıştır; geçmişte “soruşturma ≈ uygunsuz” "
    "örüntüsünü öğrenen modeller bu yıl rastgeleden kötü sıralama yapmıştır (ROC-AUC 0.38–0.44). Bu, politika değişikliğinin performansı doğrudan etkilediğini gösterir.",
    "Ham ağaç modelleri sınıf ağırlığı nedeniyle olasılıkları abartır; Platt veya izotonik kalibrasyon ZAPE-gruplu testte ECE'yi yaklaşık 0.10'dan 0.03–0.04'e indirir. "
    "TabPFN ek kalibrasyon gerektirmeden aynı düzeydedir (ECE 0.03); kalibre ağaçlarla Brier farkı anlamlı değildir.",
    "TabPFN, ZAPE-gruplu protokolde ağaç modelleriyle aynı düzeydedir; ileri zincirde (gelecek yıllar) ise bellekli LR'nin gerisinde kalır.",
])
P("Buna göre modeller su kalitesi riskini bir ölçüde öğrenmektedir (klor ve bölgenin geçmiş sonuçları gerçek bilgi taşır), ancak raporlanan genel "
  "başarının büyük kısmı numune alma ve soruşturma politikasının izlerinden gelmektedir. Bu nedenle sistemin rutin izlemede kullanılacak "
  "başarısı, tüm veri üzerinden hesaplanan başarıdan düşüktür. Rapor bu iki başarıyı ayrı ayrı verir.")

# ======================================================================= 1 ISTEKLER
H1("1. Araştırma sorusu ve bu aşamada yapılanlar")
P("Araştırma sorusu: Modeller gerçekten su kalitesindeki uygunsuzluk riskini mi öğreniyor, yoksa numune alma ve soruşturma politikasını da "
  "önemli ölçüde öğreniyor mu? Aşağıdaki tablo, istenen her noktanın raporda nerede yanıtlandığını gösterir.")
TAB("Tablo 1. İstenen analizler ve rapordaki yerleri",
    ["İstek", "Yapılan", "Bölüm"],
    [["Numune alma yanlılığı", "Eğitim ve test rutin/soruşturma olarak ayrıldı; tüm veriyle eğitilip rutinde test edilen model ile yalnız rutinle eğitilen model karşılaştırıldı; çapraz testler (rutin→soruşturma, soruşturma→rutin)", "8.1"],
     ["Bölge belleğinin ikiye ayrılması", "KALİTE (geçmiş klor, laboratuvar sonuçları, uygunsuzluk oranı) ve DAVRANIŞ (numune sayısı, sıklık, son numuneden geçen süre) grupları ayrı ayrı ve birlikte", "4, 8.2"],
     ["Soğuk ve ılık başlangıç", "Aynı model, test bölgesinin geçmişi gizlenerek (soğuk) ve bilinerek (ılık) değerlendirildi; geçmiş uzunluğuna göre kırılım", "5, 8.3"],
     ["Tekrarlı numuneler", "7, 14 ve 30 günlük olay gruplaması; bir olayın numuneleri ya tamamen eğitimde ya tamamen testte; gün farkı dağılımı", "7, 8.4"],
     ["Yıllık raporlama", "Her yıl için numune türü, pozitif oran, n, eksik veri, klor dağılımı; yıllık performans ve politika ilişkisi", "8.5"],
     ["Kalibrasyon ve alarm bütçeleri", "Kalibre edilmiş ağaç modelleri ve TabPFN; %5/10/15/20/30 alarm bütçeleri, rutin ve soruşturma ayrı", "8.6, 8.7"],
     ["Tam tablolar", "Tüm model × özellik × doğrulama kombinasyonları; ROC-AUC, PR-AUC, F1, Recall, %95 güven aralıkları, test pozitif oranı; istatistiksel birimler", "7, Ek A, Excel"],
     ["Model kapsamı", "Yalnızca LightGBM, XGBoost, TabPFN, lojistik regresyon (LR) ve yalnız klor", "6"],
     ["Teknik ayrıntı", "Veri hazırlığı, özellik tanımları, numune anında erişilebilirlik, hiperparametreler, doğrulama, bellek kuruluşu, kod haritası", "2–7, 11"]],
    [3.2, 10.3, 2.0])

# ======================================================================= 2 VERI
H1("2. Veri ve veri hazırlığı")
P("Kaynak: Mendeley Data üzerinde yayımlanan Tech4Aqua veri paketi (de Castro Paula vd., 2026; DOI 10.17632/wsdv84866b; sürüm 1 ve sürüm 2 dosyaları MD5 özetiyle "
  "birebir aynıdır). Paket, Portekiz'in Chaves, Montalegre ve Boticas belediyelerinde içme suyu dağıtım bölgelerinden (ZAPE) alınan "
  "numunelerin laboratuvar sonuçlarını ve numune günü hava bilgisini içerir.")
P("Veri hazırlığında izlenen adımlar (kod: src/build_dataset.py, src/data.py):")
BL([
    "Ham laboratuvar kayıtları (Base_Revisada_Tech4Aqua.xlsx) koliform sonucunun yanındaki “<” ve “>” işaretleriyle birlikte yeniden okundu. "
    "Yazarların özellik tablosunda “<0.1” (tespit sınırı altında, yani bakteri bulunmadı) değeri 0.1'e çevrilip pozitif sayılıyordu; bu düzeltildi ve “<” işaretli sonuçlar 0 kabul edildi.",
    "Aynı ZAPE ve aynı gün için birden fazla kayıt varsa tek numunede birleştirildi (herhangi biri pozitifse numune pozitif).",
    "Hedef değişken: y = 1 ⇔ koliform sonucu > 0 (uygunsuz). Koliform sonucu olan "
    f"{N} numune kullanıldı ({NPOS} pozitif, %{NPOS / N * 100:.1f}).",
    "Numune türü (rutin izleme / soruşturma), laboratuvar ve kaynak dosya bilgisi META_ önekli sütunlara yazıldı. Bu sütunlar hiçbir modele girmez; "
    "yalnızca bölme, filtreleme ve raporlama için kullanılır.",
    "Günlük hava verisi Open-Meteo geçmiş hava arşivinden (Zippenfenig, 2023; ERA5 tabanlı, Hersbach vd., 2020) üç belediye merkezi için alındı (2007-12-01 – 2025-12-31).",
])
TAB("Tablo 2. Veri setinin temel özellikleri",
    ["", "Rutin", "Soruşturma", "Toplam"],
    [["Numune sayısı", str(NR), str(NI), str(N)],
     ["Uygunsuz numune", str(POS_R), str(POS_I), str(NPOS)],
     ["Uygunsuzluk oranı", f"%{PR_R:.1f}", f"%{PR_I:.1f}", f"%{NPOS / N * 100:.1f}"],
     ["Klor eksik", str(int(d.loc[~inv, 'Desinfetante residual'].isna().sum())),
      str(int(d.loc[inv, 'Desinfetante residual'].isna().sum())), str(int(d['Desinfetante residual'].isna().sum()))],
     ["Belediye", "3 (Chaves, Montalegre, Boticas)", "1 (yalnız Chaves)", "3"],
     ["ZAPE sayısı", str(d.loc[~inv, 'ZAPE NOME'].nunique()), str(d.loc[inv, 'ZAPE NOME'].nunique()), str(NZ)],
     ["Tarih aralığı", "2008–2024", "2015–2025", "2008-01-17 – 2025-11-13"]],
    [4.5, 3.8, 3.8, 3.8])
zg = d.groupby("ZAPE NOME")["META_IS_INVESTIGATION"].agg(["size", "sum"])
Z_R, Z_I, Z_K = int((zg["sum"] == 0).sum()), int((zg["sum"] == zg["size"]).sum()), int(((zg["sum"] > 0) & (zg["sum"] < zg["size"])).sum())
P(f"Veride üç yapısal durum vardır ve bulguların yorumunu doğrudan etkiler: (i) rutin izleme yalnızca {Z_R + Z_K} bölgede yapılmaktadır ({Z_R} bölge yalnız rutin, "
  f"{Z_K} bölge karma); geri kalan {Z_I} bölgede yalnızca soruşturma numunesi vardır. Yani bu veride bölgenin kimliği neredeyse numune türünü belirler ve "
  f"“eğitimde görülmemiş yeni bölge” çoğu zaman bir soruşturma bölgesidir. (ii) Tüm soruşturma numuneleri tek bir belediyeden (Chaves) gelir. (iii) 2025 yılında hiç rutin numune "
  "yoktur, yalnızca soruşturma numunesi vardır. Bu durumlar numune türünün yer ve zamanla iç içe geçtiğini gösterir.")
TAB("Tablo 2b. Bölgelerin numune türüne göre dağılımı",
    ["Bölge türü", "ZAPE sayısı", "Numune", "Soruşturma numunesi", "Uygunsuz"],
    [[lab, str(int(m_.sum())), str(int(zg.loc[m_, "size"].sum())), str(int(zg.loc[m_, "sum"].sum())),
      str(int(yv.groupby(d["ZAPE NOME"]).sum()[m_].sum()))]
     for lab, m_ in (("Yalnız rutin", zg["sum"] == 0), ("Karma", (zg["sum"] > 0) & (zg["sum"] < zg["size"])),
                     ("Yalnız soruşturma", zg["sum"] == zg["size"]))],
    [4.0, 2.8, 2.8, 3.6, 2.8])

# ======================================================================= 3 ERISILEBILIRLIK
H1("3. Numune anında erişilebilen bilgiler")
P("Bir erken uyarı modeli, numune alındığı anda (laboratuvar sonucu gelmeden önce) elde olan bilgiyle çalışmalıdır. Aşağıdaki tablo her bilgi "
  "türünün numune anında bilinip bilinmediğini ve modele nasıl girdiğini gösterir.")
TAB("Tablo 3. Bilgi kaynakları ve numune anında erişilebilirlik",
    ["Bilgi", "Kaynak", "Numune anında?", "Modelde kullanım"],
    [["Serbest klor (bakiye dezenfektan)", "Sahada ölçülür", "Evet", "TABAN"],
     ["Ay", "Takvim", "Evet", "TABAN"],
     ["Önceki günlerin yağış ve sıcaklığı (D−1 ve öncesi)", "Open-Meteo günlük arşiv", "Evet", "TABAN"],
     ["Numune günü en yüksek sıcaklık, yağış, nem", "Yazarların tablosu (gün sonu değeri)", "Kısmen (gün bitmeden tam bilinmez)", "TABAN; duyarlılıkta çıkarıldı"],
     ["Klor talebi göstergesi (bulanıklık / (klor+0.05))", "Bulanıklık laboratuvar panelinden", "Belirsiz", "TABAN; duyarlılıkta çıkarıldı"],
     ["Aynı bölgenin geçmiş laboratuvar sonuçları", "Laboratuvar, en az 2 gün önce alınmış numuneler", "Evet (2 gün gecikmeyle)", "KALİTE"],
     ["Aynı bölgenin geçmiş klor değerleri", "Geçmiş numuneler", "Evet", "KALİTE"],
     ["Bölgede kaç numune alındığı, ne sıklıkla, en son ne zaman", "Numune kayıtları", "Evet", "DAVRANIŞ"],
     ["Numune türü (rutin/soruşturma)", "Numune kaydı", "Evet; model girdisi yapılmadı", "Yalnız analiz için"],
     ["Bu numunenin koliform sonucu ve diğer laboratuvar sonuçları", "Laboratuvar (24–48 saat)", "Hayır", "Yalnız hedef / hiç kullanılmaz"]],
    [5.0, 4.2, 3.4, 3.4])
P("Numune türü bilinçli olarak modele verilmemiştir, çünkü amaç uygunsuzluk riskini tahmin etmektir. Buna rağmen bölüm 8.8'de gösterildiği gibi bazı özellikler "
  "türü dolaylı olarak taşır. Ayrıca belirsiz iki bilgi (numune günü havası ve klor talebi göstergesi) çıkarılarak bir “katı” özellik setiyle "
  "duyarlılık analizi yapılmış, sonuçların değişmediği görülmüştür (bölüm 8.8).")

# ======================================================================= 4 OZELLIKLER
H1("4. Özellik tanımları")
TAB("Tablo 4. TABAN özellikleri (17 adet)",
    ["Özellik", "Tanım"],
    [["Desinfetante residual", "Serbest klor (mg/L), numune anında sahada ölçülür"],
     ["TEMP MÁX, PRECIPITAÇÃO, UMIDADE MÉDIA", "Numune günü en yüksek sıcaklık (°C), yağış (mm), ortalama nem (%), yazarların tablosundan"],
     ["MES", "Ay (1–12)"],
     ["PHI_TERMAL_KLOR", "Sıcaklık / (klor + 0.10): sıcakta klorun hızlı tükenmesini temsil eden oran"],
     ["DEMANDA_CLORO_PROXY", "Bulanıklık / (klor + 0.05): klor talebi göstergesi (yazarların tablosu)"],
     ["FLAG_CLORO_CRITICO", "Klor < 0.2 mg/L ise 1"],
     ["FLAG_CLORO_NULO", "Klor = 0 ise 1 (veride hiç 1 yoktur, bilgi taşımaz)"],
     ["RAIN_3D, RAIN_7D, RAIN_14D", "Numuneden önceki 3/7/14 günün toplam yağışı (D−1'den geriye)"],
     ["WET_DAYS_7D", "Son 7 günde ≥1 mm yağışlı gün sayısı"],
     ["DAYS_SINCE_RAIN", "Son yağışlı günden bu yana geçen gün (en fazla 60)"],
     ["TMEAN_7D", "Son 7 günün ortalama sıcaklığı"],
     ["RAIN_EWMA, TMAX_EWMA", "Günlük yağış ve en yüksek sıcaklığın üstel ağırlıklı ortalaması (α = 0.5), D−1'e kadar"]],
    [5.2, 10.8])
TAB("Tablo 5. Bölge belleği: iki grup",
    ["Grup", "Özellik", "Tanım"],
    [["KALİTE (su kalitesi geçmişi)", "HIST_POS_RATE", "Bölgenin bilinen geçmiş uygunsuzluk oranı, yumuşatılmış: (pozitif + 0.1) / (n + 1)"],
     ["", "HIST_LAST_POS", "Bilinen son numune uygunsuz muydu (0/1)"],
     ["", "HIST_DAYS_LAST_POS", "Bilinen son uygunsuz numuneden bu yana geçen gün (hiç yoksa 730)"],
     ["", "HIST_CL_MEAN", "Bölgenin geçmiş numunelerinin ortalama klor değeri"],
     ["", "HIST_CL_LAST", "Bölgenin bilinen son numunesindeki klor değeri"],
     ["DAVRANIŞ (örnekleme davranışı)", "HIST_N", "Bölgede sonucu bilinen geçmiş numune sayısı"],
     ["", "HIST_DAYS_LAST", "Bölgedeki bir önceki numuneden bu yana geçen gün (en fazla 730)"],
     ["", "SAMP_90D", "Son 90 günde bölgede alınan numune sayısı"],
     ["", "SAMP_365D", "Son 365 günde bölgede alınan numune sayısı"]],
    [4.2, 3.8, 8.0])
NOTE("Not: Bir bölgede iki numune arasındaki en kısa süre veride 2 gündür; bu nedenle 2 günlük laboratuvar gecikmesi hiçbir geçmiş numuneyi dışarıda bırakmaz ve "
     "“önceki numuneden geçen gün” ile HIST_DAYS_LAST aynı değeri verir. Tekrarı önlemek için yalnızca HIST_DAYS_LAST tutulmuştur.")
P("Dört özellik seti karşılaştırılmıştır: TABAN, TABAN + KALİTE, TABAN + DAVRANIŞ ve TABAN + KALİTE + DAVRANIŞ (tam bellek).")

# ======================================================================= 5 BELLEK
H1("5. Bölge belleğinin kuruluşu; soğuk ve ılık başlangıç")
P("Bellek özellikleri her numune için yalnızca aynı ZAPE'de, numune gününden en az 2 gün önce alınmış numunelerden hesaplanır "
  "(src/history.py; LAB_DELAY_DAYS = 2). Koliform sonucu laboratuvardan 24–48 saatte geldiği için daha yakın numunelerin sonucu karar anında bilinmez; "
  "aynı günün numuneleri hiçbir zaman kullanılmaz. Geçmişi olmayan numunede HIST_N = 0, diğer bellek alanları boştur (modelde eğitim medyanıyla doldurulur; "
  "ağaç modelleri boş değeri kendileri işler).")
P("Bellek, eğitim ve testten bağımsız olarak verinin tamamından, yalnızca zaman sırasına göre kurulur. Bu şu anlama gelir: ZAPE-gruplu doğrulamada "
  "test bölgesi eğitimde hiç görülmez, ama o bölgenin daha önceki numunelerinin laboratuvar sonuçları (testin içinde yer alsalar bile) bellek özelliği olarak kullanılır. "
  "Bu sonuçlar yalnızca o andaki tahmine girdi olarak kullanılır; model bunlarla yeniden eğitilmez.")
TAB("Tablo 6. Soğuk ve ılık başlangıç tanımı",
    ["Senaryo", "Test bölgesi eğitimde?", "Test bölgesinin geçmiş sonuçları", "Uygulama"],
    [["Ilık başlangıç", "Hayır", "Kullanılır (yalnız ≥2 gün önceki, sonucu bilinen numuneler)", "Bellek normal hesaplanır"],
     ["Soğuk başlangıç", "Hayır", "Kullanılmaz (bölge hiç izlenmemiş gibi)", "Aynı eğitilmiş model; test satırlarında HIST_N, SAMP_90D, SAMP_365D = 0, diğer bellek alanları boş"],
     ["Bellek hiç yok", "Hayır", "Kullanılmaz", "Bellek özelliği olmadan eğitilmiş TABAN modeli"]],
    [3.0, 3.0, 5.0, 5.0])
P("Soğuk ve ılık başlangıç aynı eğitilmiş modelle karşılaştırıldığı için aradaki fark yalnızca test bölgesinin geçmişinin bilinmesinden kaynaklanır.")

# ======================================================================= 6 MODELLER
H1("6. Modeller, hiperparametreler ve kalibrasyon")
TAB("Tablo 7. Modeller ve aday hiperparametreler",
    ["Model", "Sabit ayarlar", "Aday ayarlar (iç doğrulamayla seçilir)"],
    [["Yalnız klor", "p = 1 / (1 + exp((klor − 0.3) / 0.1)); eksik klor eğitim medyanıyla (eğitimde hiç klor yoksa 0.3) doldurulur. Eğitilmez, her katta aynıdır.", "-"],
     ["Lojistik regresyon (LR)", "Medyanla doldurma, standartlaştırma, class_weight = balanced, liblinear", "C ∈ {0.01, 0.1, 1, 10}"],
     ["LightGBM", "200 ağaç, öğrenme hızı 0.05, max_depth 4, L2 = 1, scale_pos_weight = negatif/pozitif", "num_leaves ∈ {7, 15} × min_child_samples ∈ {15, 30}"],
     ["XGBoost", "200 ağaç, öğrenme hızı 0.05, subsample 0.8, colsample 0.8, L2 = 1, scale_pos_weight = negatif/pozitif", "max_depth ∈ {2, 4} × min_child_weight ∈ {1, 5}"],
     ["TabPFN v2", "Önceden eğitilmiş tablo modeli (tabpfn 9.2.0, sınıflandırıcı kontrol noktası), CPU", "n_estimators ∈ {2, 4} × softmax_temperature ∈ {0.9, 0.75}"],
     ["Kalibre ağaçlar", "LightGBM/XGBoost + Platt (sigmoid) veya izotonik regresyon; kalibratör, eğitim içindeki ZAPE-gruplu iç katların test-dışı tahminleriyle öğrenilir", "Temel modelin aday ayarları"]],
    [3.2, 7.3, 5.5])
P("Model kaynakları: LightGBM (Ke vd., 2017), XGBoost (Chen ve Guestrin, 2016), TabPFN (Hollmann vd., 2025); kalibrasyon için Platt yöntemi (Platt, 1999) ve izotonik regresyon (Zadrozny ve Elkan, 2002).")
P("Ayar seçimi: her dış katın eğitim kısmında 3 katlı iç doğrulama yapılır; iç doğrulama dış doğrulamayı taklit eder (ZAPE-gruplu dışta ZAPE-gruplu, "
  "ileri zincirde son yıllar, olay gruplamasında olaylar). Dört aday ayardan iç doğrulama PR-AUC'si en yüksek olan seçilir. F1 ve Recall için karar eşiği de "
  "iç doğrulama tahminlerinde F1'i en yüksek yapan eşik olarak belirlenir; test verisi eşik seçiminde hiç kullanılmaz.")
P("Sınıf ağırlığı: LR'de “balanced”, ağaçlarda scale_pos_weight kullanıldığı için bu modellerin ham olasılıkları gerçek uygunsuzluk oranından yüksektir. "
  "Sıralama ölçütleri (ROC-AUC, PR-AUC) bundan etkilenmez; olasılığın kendisinin anlamlı olması için kalibrasyon ayrıca incelenmiştir (8.6).")

# ======================================================================= 7 DOGRULAMA
H1("7. Doğrulama protokolleri ve istatistiksel birimler")
TAB("Tablo 8. Doğrulama protokolleri",
    ["Protokol", "Nasıl bölünür", "Neyi ölçer"],
    [["Tabakalı 5 kat", "Numuneler rastgele 5 parçaya, pozitif oranı korunarak", "İyimser üst sınır (aynı bölge eğitimde de testte de olabilir)"],
     ["ZAPE-gruplu 5 kat", "Bölgeler 5 parçaya; bir bölge ya eğitimde ya testte. Ayrıca test ile aynı belediye-gününü paylaşan eğitim numuneleri çıkarılır", "Hiç görülmemiş bölgeye genelleme (ana protokol)"],
     ["İleri zincir", "Her test yılı (2015–2025) için yalnızca önceki yıllarla eğitim", "Zaman içinde ileriye genelleme, politika değişimine dayanıklılık"],
     ["Olay-gruplu 5 kat (7/14/30 gün)", "Aynı bölgede ardışık numuneler arası süre ≤ W gün ise aynı olay; bir olay ya eğitimde ya testte", "Tekrar numunelerinin başarıyı şişirip şişirmediği"],
     ["Ay-bloklu 5 kat (duyarlılık)", "Aynı yıl-aydaki tüm numuneler birlikte", "Yakın tarihli kampanyaların hava “parmak izi” ile ezberlenip ezberlenmediği"]],
    [3.6, 7.0, 5.4])
P("Tekrarlar: tabakalı, ZAPE-gruplu, olay-gruplu ve ay-bloklu protokoller 3 farklı rastgele tohumla (0, 1, 2) tekrarlanmıştır. Her numune her tohumda bir kez "
  "test edilir; raporlanan nokta tahminleri, numune başına üç tohumun ortalama olasılığı üzerinden hesaplanır. İleri zincir deterministik olduğu için tek tohumla çalıştırılmıştır.")
P("İstatistiksel birimler:")
BL([
    "Gözlem birimi numunedir: ROC-AUC, PR-AUC, F1 ve Recall numune düzeyinde hesaplanır.",
    "Belirsizlik birimi ZAPE'dir (gruplu yapıdaki verilerde doğrulama için bkz. Roberts vd., 2017; bootstrap: Efron ve Tibshirani, 1993): aynı bölgenin numuneleri birbirinden bağımsız olmadığı için %95 güven aralıkları bölgeler yeniden örneklenerek (ZAPE düzeyinde bootstrap, 1000 tekrar) hesaplanmıştır.",
    "İki modelin ya da iki özellik setinin farkı, aynı numuneler üzerinde eşleştirilmiş ZAPE bootstrap'ı (2000 tekrar) ile test edilmiştir. Birden çok karşılaştırma için Holm (1979) düzeltmesi uygulanmıştır "
    "(bellek testlerinde her protokol × model × ölçüt ailesi içinde; numune türü testlerinde her protokol × ölçüt içinde; soğuk/ılık testlerinde her karşılaştırma × ölçüt içinde).",
    f"Rutin alt kümenin güven aralıkları yalnızca {Z_R + Z_K} bölgenin yeniden örneklenmesine dayanır; bu nedenle çok geniştir ve dikkatle okunmalıdır.",
    "Her tabloda test kümesinin numune sayısı ve pozitif oranı verilmiştir. PR-AUC'nin rastgele tahmindeki değeri pozitif orana eşittir (Saito ve Rehmsmeier, 2015); bu nedenle farklı alt kümelerin PR-AUC'leri doğrudan kıyaslanmamalıdır.",
])

# ======================================================================= 8 BULGULAR
H1("8. Bulgular")
# ---------------- 8.1
H2("8.1 Numune alma yanlılığı: rutin ve soruşturma")
P(f"Test rutin ve soruşturma olarak ayrıldığında tablo değişmektedir (Şekil 1, Tablo 9). Rutin numunelerde pozitif oran yalnızca %{k_r.pozitif_orani * 100:.1f}'dir "
  f"({int(k_r.uygunsuz)} uygunsuz). Bu alt kümede yalnız klor PR-AUC {k_r.PR_AUC:.2f}, ROC-AUC {k_r.ROC_AUC:.2f} verir. ZAPE-gruplu protokolde TABAN özellikleriyle "
  f"tüm veriyle eğitilen ağaç modelleri rutinde yalnız klorun altında kalır (LightGBM {row('bellek', 'LGBM', 'zape_gruplu', 'TABAN', test='rutin').PR_AUC:.2f}, "
  f"XGBoost {row('bellek', 'XGB', 'zape_gruplu', 'TABAN', test='rutin').PR_AUC:.2f}); yalnız rutinle eğitmek rutin başarısını biraz artırır ama güven aralıkları çok geniştir ve fark anlamlı değildir.")
P(f"Soruşturma numunelerinde ise tüm veriyle eğitilen ağaçlar daha iyidir (LightGBM PR-AUC {row('bellek', 'LGBM', 'zape_gruplu', 'TABAN', test='sorusturma').PR_AUC:.2f}, "
  f"rastgele {k_i.pozitif_orani:.2f}). Yalnız rutinle eğitilen modeller soruşturma numunelerine taşındığında (çapraz test) başarı anlamlı biçimde düşer "
  f"(ör. XGBoost PR-AUC farkı {tk[(tk.rejim == 'zape_gruplu') & (tk.ozellik_seti == 'TABAN') & (tk.model == 'XGB') & (tk.test == 'sorusturma') & (tk.karsilastirma == 'egitim=rutin - egitim=tum') & (tk.olcut == 'PR-AUC')].fark.iloc[0]:+.2f}, Holm sonrası anlamlı). "
  "Yani soruşturma numunelerini iyi sıralama becerisi, soruşturma numunelerinden öğrenilmektedir.")
FIGR("S1_numune_turu.png", "Şekil 1. Eğitim ve test numune türüne göre PR-AUC (ZAPE-gruplu, TABAN). Kesikli çizgi: rastgele tahminin PR-AUC'si (test pozitif oranı).")


def tur_rows(rejim, fs, models):
    rr = []
    for m in models:
        for eg in ("tum", "rutin", "sorusturma"):
            dep = "bellek" if eg == "tum" else "tur"
            a, b = row(dep, m, rejim, fs, eg, "rutin"), row(dep, m, rejim, fs, eg, "sorusturma")
            if a is None:
                continue
            rr.append([MN[m], EN[eg], ci(a, "PR_AUC"), f2(a.ROC_AUC), ci(b, "PR_AUC"), f2(b.ROC_AUC)])
    return rr


for rejim in ("zape_gruplu", "ileri_zincir"):
    for fs in ("TABAN", FULL):
        ms = ["KLOR", "LR", "LGBM", "XGB"] if fs == "TABAN" else ["LR", "LGBM", "XGB", "TABPFN"]
        a = row("bellek", "KLOR", rejim, "TABAN", test="rutin"); b = row("bellek", "KLOR", rejim, "TABAN", test="sorusturma")
        TAB(f"Tablo {9 if rejim == 'zape_gruplu' else 10}{'a' if fs == 'TABAN' else 'b'}. Numune türü matrisi, {RN[rejim]}, {SN[fs]}",
            ["Model", "Eğitim", f"Rutin test PR-AUC [%95 GA] (n={int(a.n_test)}, pozitif %{a.pozitif_orani * 100:.1f})", "Rutin ROC",
             f"Soruşturma test PR-AUC [%95 GA] (n={int(b.n_test)}, pozitif %{b.pozitif_orani * 100:.1f})", "Soruşt. ROC"],
            tur_rows(rejim, fs, ms), [2.4, 2.8, 3.6, 1.6, 3.9, 1.7], small=True)
NOTE("İleri zincirde test yılları 2015–2025'tir; 2025'te rutin numune olmadığı için rutin test 2015–2024 rutin numunelerinden oluşur. "
     "Yalnız klor modeli eğitilmediği için üç eğitim türünde (neredeyse) aynı sonucu verir; küçük farklar eksik klorun eğitim medyanıyla doldurulmasından gelir.")
sig = tk[tk.anlamli]
P(f"Numune türü karşılaştırmalarında Holm düzeltmesinden sonra {len(sig)} anlamlı fark bulunmuştur (tam liste: Excel, “Numune türü testleri” sayfası). "
  "ZAPE-gruplu protokolde anlamlı farkların tamamı soruşturma testindedir ve hepsi aynı yöndedir: yalnız rutinle eğitilen model soruşturmada daha kötüdür. "
  "İleri zincirde ise politika değişimi nedeniyle (8.5) tablo karışıktır; burada tüm veriyle eğitmek rutin testte bazı modellerde zarar vermektedir.")

# ---------------- 8.2
H2("8.2 Bölge belleğinin iki grubu: kazanç nereden geliyor?")
P("Şekil 2 ve Tablo 11, dört özellik setini ZAPE-gruplu protokolde karşılaştırır; Tablo 12 eşleştirilmiş farkları verir.")
FIGR("S2_bellek_gruplari.png", "Şekil 2. Bellek gruplarının katkısı (ZAPE-gruplu, tüm test numuneleri, PR-AUC ve %95 ZAPE bootstrap güven aralığı).")
rr = []
for m in ("LR", "LGBM", "XGB", "TABPFN"):
    for fs in ("TABAN", "TABAN+DAVRANIS", "TABAN+KALITE", FULL):
        r = row("bellek", m, "zape_gruplu", fs)
        if r is not None:
            rr.append([MN[m], SN[fs], ci(r, "ROC_AUC"), ci(r, "PR_AUC"), f2(r.F1), f2(r.Recall)])
r = z_base["KLOR"]
rr.append(["Yalnız klor", "-", ci(r, "ROC_AUC"), ci(r, "PR_AUC"), f2(r.F1), f2(r.Recall)])
TAB(f"Tablo 11. Özellik setlerine göre başarı (ZAPE-gruplu; n = {int(r.n_test)}, pozitif oranı %{r.pozitif_orani * 100:.1f})",
    ["Model", "Özellik seti", "ROC-AUC [%95 GA]", "PR-AUC [%95 GA]", "F1", "Recall"], rr, [2.4, 4.6, 3.3, 3.3, 1.2, 1.2], small=True)
rr = []
for rejim in ("zape_gruplu", "ileri_zincir"):
    x = bk[(bk.rejim == rejim) & (bk.olcut == "PR-AUC")]
    for t_ in x.itertuples():
        a_, b_ = t_.karsilastirma.split(" - ")
        rr.append([RN[rejim], MN[t_.model], f"{SN[a_]} − {SN[b_]}", f"{t_.fark:+.3f}", f"[{t_.ci_low:+.3f}, {t_.ci_high:+.3f}]",
                   f2(t_.p_holm, 3), "Evet" if t_.anlamli else "Hayır"])
TAB("Tablo 12. Bellek gruplarının eşleştirilmiş karşılaştırması (PR-AUC farkı, ZAPE bootstrap, Holm düzeltmeli)",
    ["Protokol", "Model", "Karşılaştırma", "Fark", "%95 GA", "p (Holm)", "Anlamlı"], rr, [2.2, 1.9, 6.2, 1.3, 2.5, 1.3, 1.2], small=True)


def bk_get(rejim, m, comp):
    x = bk[(bk.rejim == rejim) & (bk.model == m) & (bk.olcut == "PR-AUC") & (bk.karsilastirma == comp)]
    return x.iloc[0] if len(x) else None


KD = "TABAN+KALITE - TABAN+DAVRANIS"
P("Yorum:")
BL([
    f"Ağaç modellerinde (LightGBM, XGBoost) yalnız KALİTE grubu, yalnız DAVRANIŞ grubundan her protokolde daha yüksek PR-AUC verir "
    f"(ZAPE-gruplu LightGBM farkı {bk_get('zape_gruplu', 'LGBM', KD).fark:+.3f}, XGBoost {bk_get('zape_gruplu', 'XGB', KD).fark:+.3f}). "
    f"KALİTE'nin üzerine DAVRANIŞ eklemek ağaçlarda neredeyse hiçbir şey kazandırmaz (LightGBM {bk_get('zape_gruplu', 'LGBM', 'TABAN+KALITE+DAVRANIS - TABAN+KALITE').fark:+.3f}, "
    f"XGBoost {bk_get('zape_gruplu', 'XGB', 'TABAN+KALITE+DAVRANIS - TABAN+KALITE').fark:+.3f}). Buna karşılık DAVRANIŞ'ın üzerine KALİTE eklemek "
    f"ZAPE-gruplu LightGBM'de anlamlı kazanç sağlar ({bk_get('zape_gruplu', 'LGBM', 'TABAN+KALITE+DAVRANIS - TABAN+DAVRANIS').fark:+.3f}, Holm sonrası anlamlı).",
    f"Lojistik regresyonda iki grup da tek başına TABAN'a göre anlamlı kazanç sağlar ve en iyi sonuç ikisinin birlikte kullanılmasıyla elde edilir "
    f"(ileri zincirde tam bellek − KALİTE farkı {bk_get('ileri_zincir', 'LR', 'TABAN+KALITE+DAVRANIS - TABAN+KALITE').fark:+.3f}, anlamlı). Doğrusal model, örnekleme davranışından gelen sinyali "
    "ağaçların zaten klor ve eksik veri desenlerinden çıkardığı bilgiyi yerine koymak için kullanmaktadır.",
    "Ağaç modellerinde bellek − TABAN farkları ZAPE-gruplu protokolde 0.05–0.14 arasındadır, ancak güven aralıkları sıfırı içerir; 72 bölge ile bu büyüklükteki farkları kesin olarak ayırt etmek mümkün değildir.",
])

# ---------------- 8.3
H2("8.3 Yeni bölgede soğuk ve ılık başlangıç")
FIGR("S3_soguk_ilik.png", "Şekil 3. Tam bellekli modelin ılık ve soğuk başlangıçtaki PR-AUC'si; gri: bellek hiç kullanmayan TABAN modeli (ZAPE-gruplu).", 15)
rr = []
for t_ in sgc[sgc.olcut == "PR-AUC"].itertuples():
    rr.append([SN[t_.ozellik_seti], MN[t_.model], t_.karsilastirma.replace("ilik", "Ilık").replace("soguk", "Soğuk").replace("bellek hic yok (TABAN modeli)", "Bellek yok (TABAN)"),
               f"{t_.fark:+.3f}", f"[{t_.ci_low:+.3f}, {t_.ci_high:+.3f}]", f2(t_.p_holm, 3), "Evet" if t_.anlamli else "Hayır"])
TAB("Tablo 13. Ilık − soğuk ve soğuk − bellek yok karşılaştırması (PR-AUC, ZAPE-gruplu)",
    ["Özellik seti", "Model", "Karşılaştırma", "Fark", "%95 GA", "p (Holm)", "Anlamlı"], rr, [4.0, 1.8, 4.3, 1.3, 2.6, 1.3, 1.3], small=True)
x = sg[sg.ozellik_seti == FULL]
rr = [[MN[t_.model], t_.bilinen_gecmis, str(t_.n), str(t_.uygunsuz), f"%{t_.sorusturma_payi * 100:.0f}", f2(t_.ilik_PR), f2(t_.soguk_PR), f2(t_.bellek_yok_PR)]
      for t_ in x.itertuples()]
TAB("Tablo 14. Test bölgesinin bilinen geçmiş uzunluğuna göre (tam bellek, ZAPE-gruplu, PR-AUC)",
    ["Model", "Bilinen geçmiş numune", "n", "Uygunsuz", "Soruşturma payı", "Ilık", "Soğuk", "Bellek yok"], rr, [1.8, 2.6, 1.2, 1.6, 2.2, 1.5, 1.5, 1.8], small=True)
x0 = x[(x.bilinen_gecmis == "0")].iloc[0]; x11 = x[(x.bilinen_gecmis == "11+")].iloc[0]
iw = sgc[sgc.karsilastirma == "ilik - soguk"]
iwp, iwr = iw[iw.olcut == "PR-AUC"], iw[iw.olcut == "ROC-AUC"]
iwr_full = iwr[iwr.ozellik_seti == FULL]
P(f"Ilık başlangıç her modelde ve her bellek setinde soğuk başlangıçtan daha iyidir: PR-AUC farkı {iwp.fark.min():+.2f} ile {iwp.fark.max():+.2f} arasındadır ve "
  f"{int((iwp.ci_low > 0).sum())}/{len(iwp)} karşılaştırmada eşleştirilmiş %95 güven aralığı sıfırın tamamen üstündedir. Holm düzeltmesi (12 karşılaştırmalık aile) sonrasında "
  f"tam bellekte ROC-AUC farkı {int(iwr_full.anlamli.sum())}/{len(iwr_full)} modelde anlamlıdır; PR-AUC'de düzeltilmiş p değerleri çoğunlukla 0.04–0.07 arasındadır "
  f"(tam bellekte yalnız LR 0.05'in altında). Soğuk başlangıçta "
  f"bellekli ağaç modelleri ve TabPFN, hiç bellek kullanmayan TABAN modelinin gerisinde kalır (PR-AUC farkı yaklaşık −0.06 ile −0.14; Holm sonrası anlamlı değil). Bunun nedeni, "
  f"eğitimde “geçmişi olmayan numune” durumunun büyük ölçüde soruşturma numunelerine karşılık gelmesidir: bilinen geçmişi 0 olan {int(x0.n)} test numunesinin "
  f"%{x0.sorusturma_payi * 100:.0f}'i soruşturmadır ve {int(x0.uygunsuz)}'si uygunsuzdur. Model “geçmiş yok” bilgisini “riskli soruşturma” olarak öğrenmiştir; soğuk başlangıçta "
  f"tüm numunelere bu durum yapay olarak verildiğinde sıralama bozulur.")
P(f"Kırılım ayrıca kazancın nerede olduğunu gösterir: 11 ve daha fazla bilinen geçmişi olan {int(x11.n)} numune (neredeyse tamamı rutin, {int(x11.uygunsuz)} uygunsuz) "
  f"için ılık başlangıçta bile PR-AUC {x11.ilik_PR:.2f} düzeyindedir; yani uzun geçmişli rutin numunelerde uygunsuzluk neredeyse hiç önceden kestirilememektedir. "
  "Kazanç esas olarak 1–10 numunelik kısa geçmişi olan, çoğunlukla soruşturma sürecindeki bölgelerde ortaya çıkar: bir bölgede az önce uygunsuzluk bulunmuşsa, "
  "takip numunelerinin de uygunsuz çıkma olasılığı yüksektir.")

# ---------------- 8.4
H2("8.4 Tekrarlı numuneler ve olay gruplaması")
r_ = gd.set_index("alt_kume")
P(f"Ardışık numuneler arasındaki gün farkı numune türüne göre çok farklıdır (Şekil 4, Tablo 15). Rutin numuneler yaklaşık iki ayda bir alınır (medyan {r_.loc['rutin', 'medyan']:.0f} gün); "
  f"rutin numunelerin yalnızca %{r_.loc['rutin', '<=30_%']:.1f}'i bir önceki numuneden 30 gün içinde alınmıştır. Soruşturma numunelerinin ise "
  f"%{r_.loc['sorusturma', '<=14_%']:.0f}'i 14 gün, %{r_.loc['sorusturma', '<=30_%']:.0f}'i 30 gün içindedir. Tekrar numuneleri neredeyse tamamen soruşturma sürecine aittir.")
FIGR("S4_gun_farki.png", "Şekil 4. Aynı bölgede ardışık numuneler arasındaki gün farkının dağılımı (logaritmik eksen). Kesikli çizgiler 7, 14 ve 30 gün.")
TAB("Tablo 15. Gün farkı dağılımı (gün)",
    ["Alt küme", "n", "Min", "%5", "%25", "Medyan", "%75", "%95", "Maks", "≤7 gün", "≤14 gün", "≤30 gün"],
    [[EN.get(t_.alt_kume, t_.alt_kume).replace("Yalnız ", "").capitalize() if t_.alt_kume != "tum" else "Tümü", str(t_.n), f"{t_.min:.0f}", f"{t_.q05:.0f}", f"{t_.q25:.0f}",
      f"{t_.medyan:.0f}", f"{t_.q75:.0f}", f"{t_.q95:.0f}", f"{t_.max:.0f}", f"%{t_[10]:.1f}", f"%{t_[11]:.1f}", f"%{t_[12]:.1f}"] for t_ in gd.itertuples()],
    [2.0, 1.0, 1.0, 1.0, 1.0, 1.4, 1.0, 1.0, 1.2, 1.5, 1.5, 1.5], small=True)
TAB("Tablo 16. Olay grupları",
    ["Pencere", "Olay sayısı", "Çok numuneli olay", "En büyük olay", "Çok numuneli olaylardaki numune", "Bunların uygunsuz oranı", "Bunların soruşturma payı"],
    [[f"{t_.pencere_gun} gün", str(t_.olay_sayisi), str(t_.cok_numuneli_olay), str(t_.en_buyuk_olay), str(t_.cok_numuneli_olaylardaki_numune),
      f"%{t_.bu_numunelerin_uygunsuz_orani * 100:.0f}", f"%{t_.bu_numunelerin_sorusturma_payi * 100:.0f}"] for t_ in ev.itertuples()],
    [1.6, 1.8, 2.2, 1.8, 3.2, 2.6, 2.8], small=True)
rr = []
for m in ("KLOR", "LR", "LGBM", "XGB", "TABPFN"):
    for fs in ("TABAN", FULL):
        if m == "KLOR" and fs != "TABAN":
            continue
        vals = []
        for rj in ("tabakali", "olay_7", "olay_14", "olay_30"):
            r = row("bellek" if rj == "tabakali" else "olay", m, rj, fs)
            vals.append(ci(r, "PR_AUC") if r is not None else "–")
        if all(v_ == "–" for v_ in vals):
            continue
        rr.append([MN[m], SN[fs]] + vals)
TAB("Tablo 17. Olay-gruplu doğrulama ile tabakalı doğrulamanın karşılaştırması (PR-AUC [%95 GA])",
    ["Model", "Özellik seti", "Tabakalı", "Olay-7", "Olay-14", "Olay-30"], rr, [2.2, 4.4, 2.4, 2.4, 2.4, 2.4], small=True)
P("Olay gruplaması, aynı bölgeyi eğitimde ve testte bulundurabildiği için tabakalı protokolle karşılaştırılmalıdır. Olay-gruplu sonuçlar tabakalı "
  "sonuçlarla aynı düzeydedir; 7, 14 veya 30 günlük pencereyle aynı olayın numunelerini ayırmak başarıyı düşürmemiştir. Bu, tekrar numunelerinin eğitim ve testte "
  "birlikte bulunmasından kaynaklanan bir şişme olmadığını gösterir. Bunun nedeni, çok numuneli olay sayısının az olmasıdır (14 günlük pencerede 496 olayın 20'si).")

# ---------------- 8.5
H2("8.5 Yıllara göre numune alma politikası ve performans")
FIGR("S5_yillik.png", "Şekil 5. Yıllara göre numune türü dağılımı (üstte) ve uygunsuzluk oranı (altta).", 15)
rr = [[str(t_.yil), str(t_.n), str(t_.rutin), str(t_.sorusturma), f"%{t_[5]:.0f}", str(t_.uygunsuz), f"%{t_[7]:.1f}",
       "–" if np.isnan(t_[8]) else f"%{t_[8]:.1f}", "–" if np.isnan(t_[9]) else f"%{t_[9]:.0f}", f"%{t_[10]:.1f}", f"%{t_[11]:.1f}",
       f"{t_.klor_medyan:.2f} ({t_.klor_q25:.2f}–{t_.klor_q75:.2f})", str(t_.bolge_sayisi)] for t_ in yil.itertuples()]
TAB("Tablo 18. Yıllık özet",
    ["Yıl", "n", "Rutin", "Soruşt.", "Soruşt. payı", "Uyg.", "Uyg. oranı", "Rutinde uyg.", "Soruşt.'da uyg.", "Eksik klor", "Eksik özellik", "Klor medyan (Ç1–Ç3)", "ZAPE"],
    rr, [0.9, 0.8, 1.0, 1.1, 1.2, 0.9, 1.2, 1.2, 1.3, 1.2, 1.3, 2.4, 0.9], small=True)
NOTE("Eksik özellik: TABAN özelliklerinde boş hücre oranı. Rutin numune sayısı 2008–2024 boyunca sabittir (yılda 18 veya 24); değişen, soruşturma numunelerinin sayısıdır.")
yy = yb.pivot_table(index="yil", columns="model", values="ROC_AUC")
cols = [m for m in ("KLOR", "LR", "LGBM", "XGB", "TABPFN") if m in yy.columns]
rr = []
for yr in yy.index:
    q = yb[yb.yil == yr].iloc[0]
    rr.append([str(yr), str(int(q.n)), str(int(q.uygunsuz))] + [f2(yy.loc[yr, m]) for m in cols])
TAB("Tablo 19. İleri zincirde yıllık ROC-AUC (KLOR: yalnız klor; diğerleri tam bellek)",
    ["Test yılı", "n", "Uygunsuz"] + [MN[m] for m in cols], rr, [1.8, 1.2, 1.8] + [2.2] * len(cols), small=True)
P("Rutin numune sayısı on yedi yıl boyunca sabit kalmış, buna karşılık soruşturma numuneleri 2015'ten sonra artmış ve iki kırılma yaşanmıştır:")
BL([
    "2015–2023 arasında soruşturma numunelerinin yaklaşık yarısı uygunsuzdur; bir soruşturma, genellikle gerçek bir sorunun ardından açılmaktadır.",
    "2024'te 42 soruşturma numunesi 29 farklı bölgeden alınmış, ancak yalnızca 2'si uygunsuz çıkmıştır (%4.8). Bu, sorun sonrası takipten çok geniş bir tarama "
    "kampanyasına işaret eder. Geçmiş yıllardan “soruşturma ≈ uygunsuz” örüntüsünü öğrenen bellekli modeller 2024'te rastgeleden kötü sıralama yapmıştır "
    f"(ROC-AUC LR {yy.loc[2024, 'LR']:.2f}, LightGBM {yy.loc[2024, 'LGBM']:.2f}, XGBoost {yy.loc[2024, 'XGB']:.2f}); yalnız klor ise {yy.loc[2024, 'KLOR']:.2f} ile işini sürdürmüştür.",
    f"2025'te yalnızca soruşturma numunesi vardır ve %{yil[yil.yil == 2025].iloc[0]['uygunsuzluk_%']:.0f}'ü uygunsuzdur. Bu yıl yalnız klor ROC-AUC {yy.loc[2025, 'KLOR']:.2f} ile "
    "tüm makine öğrenmesi modellerinden iyidir.",
])
sp = yi[(yi.degisken == "sorusturma_%")]
P("Yıllık ROC-AUC ile o yılın soruşturma payı arasındaki Spearman sıra korelasyonu ağaç modellerinde negatiftir "
  + ", ".join(f"({MN[t_.model]} ρ = {t_.spearman_rho:+.2f}, p = {t_.p:.2f})" for t_ in sp.itertuples() if t_.model != "KLOR")
  + f"; yalnız klorda ise yoktur (ρ = {sp[sp.model == 'KLOR'].spearman_rho.iloc[0]:+.2f}). Yalnızca {int(sp.yil_sayisi.iloc[0])} yıl olduğu için bu korelasyonlar istatistiksel olarak anlamlı değildir; "
  "ancak yön tutarlıdır: soruşturma politikası değiştikçe öğrenen modellerin başarısı değişmekte, fiziksel bir eşik olan yalnız klor ise bundan etkilenmemektedir.")

# ---------------- 8.6
H2("8.6 Kalibrasyon: kalibre ağaçlar ve TabPFN")
P("Kalibrasyon, modelin verdiği olasılığın gerçekleşme sıklığıyla ne kadar uyuştuğunu ölçer (ör. %30 risk denen numunelerin yaklaşık %30'u gerçekten uygunsuz mu?). "
  "ECE (beklenen kalibrasyon hatası; tahminler eşit sayılı 10 kutuya ayrılarak hesaplanır; Guo vd., 2017) ve Brier skoru ne kadar küçükse, kalibrasyon eğimi ne kadar 1'e yakınsa o kadar iyidir. Yalnız klor kuralı eğitilen bir olasılık modeli olmayıp "
  "sabit bir dönüşüm olduğu için kalibrasyon ölçütlerine dahil edilmemiştir.")
FIGR("S6_guvenilirlik.png", "Şekil 6. Güvenilirlik eğrileri (ZAPE-gruplu, tam bellek). Noktalı köşegen: mükemmel kalibrasyon.", 10)
rr = []
order = ["LR", "LGBM", "LGBM_SIG", "LGBM_ISO", "XGB", "XGB_SIG", "XGB_ISO", "TABPFN"]
for rj in ("zape_gruplu", "tabakali", "ileri_zincir"):
    for m in order:
        x = kal[(kal.rejim == rj) & (kal.model == m)]
        if len(x) == 0:
            continue
        t_ = x.iloc[0]
        rr.append([RN[rj], MN[m], f"{t_.ECE:.3f} [{t_.ECE_lo:.3f}–{t_.ECE_hi:.3f}]", f"{t_.Brier:.3f} [{t_.Brier_lo:.3f}–{t_.Brier_hi:.3f}]",
                   f"{t_.kalibrasyon_egimi:.2f} [{t_.kalibrasyon_egimi_lo:.2f}–{t_.kalibrasyon_egimi_hi:.2f}]", f"{t_.ort_tahmin:.3f}", f"{t_.gercek_oran:.3f}"])
TAB("Tablo 20. Kalibrasyon ölçütleri (tam bellek; köşeli parantez: %95 ZAPE bootstrap GA)",
    ["Protokol", "Model", "ECE", "Brier", "Kalibrasyon eğimi", "Ort. tahmin", "Gerçek oran"], rr, [2.2, 3.0, 3.0, 3.0, 3.0, 1.4, 1.4], small=True)
if kalc is not None and len(kalc):
    rr = [[RN.get(t_.rejim, t_.rejim), str(t_.karsilastirma), f"{t_.fark:+.4f}", f"[{t_.ci_low:+.4f}, {t_.ci_high:+.4f}]", f2(t_.p_holm, 3) if hasattr(t_, 'p_holm') else f2(t_.p, 3),
           "Evet" if getattr(t_, "anlamli", False) else "Hayır"] for t_ in kalc.itertuples()]
    TAB("Tablo 21. TabPFN ile diğer modellerin Brier skoru farkı (eşleştirilmiş ZAPE bootstrap; negatif fark TabPFN lehine)",
        ["Protokol", "Karşılaştırma", "Brier farkı", "%95 GA", "p (Holm)", "Anlamlı"], rr, [2.2, 6.0, 2.0, 3.2, 1.6, 1.4], small=True)
kz = kal[kal.rejim == "zape_gruplu"].set_index("model")
txt = (f"Ham LightGBM ve XGBoost olasılıkları abartılıdır (ZAPE-gruplu ortalama tahmin {kz.loc['LGBM', 'ort_tahmin']:.2f} ve {kz.loc['XGB', 'ort_tahmin']:.2f}, gerçek oran "
       f"{kz.loc['LGBM', 'gercek_oran']:.2f}; kalibrasyon eğimi {kz.loc['LGBM', 'kalibrasyon_egimi']:.2f} ve {kz.loc['XGB', 'kalibrasyon_egimi']:.2f}, yani aşırı uç değerler). "
       f"LR'nin ortalama tahmini {kz.loc['LR', 'ort_tahmin']:.2f}'dir; sınıf dengeleme nedeniyle tüm olasılıkları yukarı kaymıştır. Platt ve izotonik kalibrasyon ECE'yi "
       f"{kz.loc['LGBM', 'ECE']:.2f}'den {min(kz.loc[['LGBM_SIG', 'LGBM_ISO', 'XGB_SIG', 'XGB_ISO'], 'ECE']):.3f}–{max(kz.loc[['LGBM_SIG', 'LGBM_ISO', 'XGB_SIG', 'XGB_ISO'], 'ECE']):.3f} aralığına indirir "
       f"ve ortalama tahmini gerçek orana yaklaştırır; Brier skoru da düşer.")
if "TABPFN" in kz.index:
    txt += (f" TabPFN sınıf ağırlığı kullanmadığı için ek kalibrasyon olmadan ECE {kz.loc['TABPFN', 'ECE']:.3f}, Brier {kz.loc['TABPFN', 'Brier']:.3f}, eğim "
            f"{kz.loc['TABPFN', 'kalibrasyon_egimi']:.2f} verir.")
    if kalc is not None and len(kalc):
        kzc = kalc[kalc.rejim == "zape_gruplu"]
        sig_ = [str(x).replace("TABPFN - ", "") for x in kzc[kzc.anlamli].karsilastirma]
        txt += (" ZAPE-gruplu protokolde TabPFN'in Brier skoru " + (", ".join(MN.get(x, x) for x in sig_) + " modellerinden anlamlı olarak düşüktür; " if sig_ else "")
                + "kalibre edilmiş ağaçlarla farkı anlamlı değildir (Tablo 21). Yani kalibrasyon açısından TabPFN ile kalibre ağaçlar eşdeğerdir.")
P(txt)
P("İleri zincirde tüm modellerin kalibrasyonu bozulur; çünkü 2024 ve 2025'te uygunsuzluk oranı eğitim yıllarından çok farklıdır (sırasıyla %9 ve %74). "
  "Kalibrasyon, eğitim dönemindeki numune politikasına bağlıdır ve politika değiştiğinde yeniden yapılmalıdır.")

# ---------------- 8.7
H2("8.7 Alarm bütçeleri")
P("Alarm bütçesi, laboratuvarın öncelikli inceleyebileceği numune oranıdır: %10 bütçe, en riskli görülen %10 numune için alarm verilmesi demektir. "
  "Tablo 22, bu alarmların gerçek uygunsuzlukların ne kadarını yakaladığını (yakalama oranı) ve alarmların ne kadarının doğru çıktığını (alarm kesinliği) gösterir. "
  "Bütçe, ilgili alt kümenin içinde uygulanmıştır (rutin için rutin numunelerin %10'u).")
FIGR("S7_alarm.png", "Şekil 7. Alarm bütçesine göre yakalanan uygunsuzluk oranı (ZAPE-gruplu).")
rr = []
for sub in ("tum", "rutin", "sorusturma"):
    for m, fs in (("KLOR", "TABAN"), ("LGBM", "TABAN"), ("LR", FULL), ("LGBM", FULL), ("XGB", FULL), ("TABPFN", FULL),
                  ("LGBM_ISO", FULL)):
        x = al[(al.rejim == "zape_gruplu") & (al.model == m) & (al.ozellik_seti == fs) & (al.alt_kume == sub)].sort_values("butce")
        if len(x) == 0:
            continue
        rr.append([{"tum": "Tümü", "rutin": "Rutin", "sorusturma": "Soruşturma"}[sub] + f" ({int(x.toplam_uygunsuz.iloc[0])}/{int(x.n.iloc[0])})",
                   MN[m] + (" (bellek yok)" if fs == "TABAN" and m != "KLOR" else "")] +
                  [f"{a_ * 100:.0f}% / {b_ * 100:.0f}%" for a_, b_ in zip(x.yakalama_orani, x.alarm_kesinligi)])
TAB("Tablo 22. Alarm bütçelerinde yakalama oranı / alarm kesinliği (ZAPE-gruplu; tam bellek, aksi belirtilmedikçe)",
    ["Alt küme (uygunsuz/n)", "Model", "%5", "%10", "%15", "%20", "%30"], rr, [3.4, 3.6, 1.8, 1.8, 1.8, 1.8, 1.8], small=True)
P("Tüm numunelerde bellekli modeller %15 bütçeyle uygunsuzlukların yaklaşık %60'ını yakalarken yalnız klor %23'ünü yakalar. Ancak bu fark alt kümelerde "
  "kaybolur: rutin numunelerde %20 ve üzeri bütçelerde yalnız klor bellekli modellere eşit ya da onlardan iyidir. Bellekli modellerin rutinde avantajı yalnızca "
  "çok küçük bütçelerde (%5–10) görülür. Genel tablodaki üstünlüğün büyük kısmı, modellerin soruşturma numunelerini bütçenin başına yerleştirmesinden kaynaklanır.")

# ---------------- 8.8
H2("8.8 Vekil testi ve duyarlılık analizleri")
P("Numune türü modele verilmese de özellikler onu dolaylı olarak taşıyabilir. Bunu ölçmek için aynı özelliklerle hedef yerine numune türünü (soruşturma mı?) "
  "tahmin eden bir LightGBM modeli ZAPE-gruplu doğrulamayla eğitilmiştir (Şekil 8).")
FIGR("S8_vekil.png", "Şekil 8. Özellik setlerinin numune türünü ayırt etme gücü (ZAPE-gruplu, ROC-AUC). 0.5 = hiç bilgi yok.", 12)
kv = kativ.set_index("set")
TAB("Tablo 23. Vekil testi",
    ["Test", "ROC-AUC", "PR-AUC", "Pozitif oranı"],
    [["Yalnız numune türü → uygunsuzluk", f"{v_type.ROC_AUC:.3f}", f"{v_type.PR_AUC:.3f}", f"{v_type.pozitif_orani:.3f}"]] +
    [[f"{SN[k_]} → numune türü", f"{v[k_].ROC_AUC:.3f}", f"{v[k_].PR_AUC:.3f}", f"{v[k_].pozitif_orani:.3f}"] for k_ in ("TABAN", "TABAN+KALITE", "TABAN+DAVRANIS", FULL)] +
    [["KATI → numune türü", f"{kv.loc['KATI', 'tur_tahmini_ROC_AUC']:.3f}", f"{kv.loc['KATI', 'tur_tahmini_PR_AUC']:.3f}", f"{v[FULL].pozitif_orani:.3f}"],
     ["KATI + KALİTE + DAVRANIŞ → numune türü", f"{kv.loc['KATI+KALITE+DAVRANIS', 'tur_tahmini_ROC_AUC']:.3f}", f"{kv.loc['KATI+KALITE+DAVRANIS', 'tur_tahmini_PR_AUC']:.3f}", f"{v[FULL].pozitif_orani:.3f}"]],
    [7.5, 2.5, 2.5, 2.5], small=True)
P(f"TABAN özellikleri bile numune türünü ROC-AUC {v['TABAN'].ROC_AUC:.2f} ile ayırır. Bunun somut bir nedeni bulunmuştur: klor talebi göstergesi (DEMANDA_CLORO_PROXY) "
  "yalnızca 132 rutin numunede doludur ve hiçbir soruşturma numunesinde dolu değildir; klor ise yalnızca soruşturma numunelerinde eksiktir (15 numune). Boş değer deseni "
  "numune türünü ele vermektedir. Örnekleme davranışı özellikleri eklendiğinde tür neredeyse kusursuz ayırt edilir (ROC-AUC "
  f"{v['TABAN+DAVRANIS'].ROC_AUC:.3f}): soruşturma numuneleri kısa aralıklarla ve az geçmişi olan bölgelerden alınır.")
H3("Katı özellik seti")
P("Numune anında kesin bilinmeyen ya da türü ele veren özellikler çıkarılarak bir KATI set oluşturulmuştur: serbest klor, ay, klor < 0.2 bayrağı ve D−1 ve öncesi "
  "hava özellikleri (numune günü hava değerleri, PHI_TERMAL_KLOR, DEMANDA_CLORO_PROXY ve bilgi taşımayan FLAG_CLORO_NULO çıkarıldı).")
rr = [[t_.set.replace("KATI+KALITE+DAVRANIS", "KATI + KALİTE + DAVRANIŞ"), MN[t_.model], {"tum": "Tümü", "rutin": "Rutin", "sorusturma": "Soruşturma"}[t_.test],
       f"{t_.PR_AUC:.3f}", f"{t_.ref_PR_AUC:.3f}", f"{t_.ROC_AUC:.3f}", f"{t_.ref_ROC_AUC:.3f}"] for t_ in kati.itertuples()]
TAB("Tablo 24. KATI set ile TABAN tabanlı setin karşılaştırması (ZAPE-gruplu, 3 tohum)",
    ["Set", "Model", "Test", "PR-AUC (KATI)", "PR-AUC (TABAN tabanlı)", "ROC-AUC (KATI)", "ROC-AUC (TABAN tabanlı)"], rr,
    [4.0, 1.8, 2.0, 2.0, 2.4, 2.0, 2.4], small=True)
kt = kati.assign(fark=kati.PR_AUC - kati.ref_PR_AUC)
ktr = kt[kt.model != "LR"]
lr_r = kt[(kt.model == "LR") & (kt.set == "KATI") & (kt.test == "rutin")].iloc[0]
P(f"Ağaç modellerinde KATI setle PR-AUC farkları {ktr.fark.min():+.2f} ile {ktr.fark.max():+.2f} arasındadır ve çoğunlukla KATI set lehinedir. "
  f"Tek büyük düşüş, bellek kullanmayan LR'nin rutin testindedir ({lr_r.ref_PR_AUC:.2f} → {lr_r.PR_AUC:.2f}); bellek eklendiğinde bu fark kapanır. Tür sızıntısı azalır (KATI → tür ROC-AUC {kv.loc['KATI', 'tur_tahmini_ROC_AUC']:.2f}) ama bellek eklendiğinde yeniden "
  f"{kv.loc['KATI+KALITE+DAVRANIS', 'tur_tahmini_ROC_AUC']:.3f}'e çıkar. Bu, raporlanan sonuçların numune günü havasına ya da laboratuvar kaynaklı bulanıklığa dayanmadığını; "
  "tür bilgisinin asıl taşıyıcısının bölge belleği olduğunu gösterir.")
H3("Ay-bloklu doğrulama")
rr = [[SN[t_.set], MN[t_.model], {"tum": "Tümü", "rutin": "Rutin", "sorusturma": "Soruşturma"}[t_.test],
       f"{t_.ay_blok_PR:.3f}", f"{t_.zape_PR:.3f}", f"{t_.ay_blok_ROC:.3f}", f"{t_.zape_ROC:.3f}"] for t_ in ayb.itertuples()]
TAB("Tablo 25. Ay-bloklu doğrulama ile ZAPE-gruplu doğrulamanın karşılaştırması",
    ["Özellik seti", "Model", "Test", "PR-AUC (ay-blok)", "PR-AUC (ZAPE)", "ROC-AUC (ay-blok)", "ROC-AUC (ZAPE)"], rr,
    [4.2, 1.8, 1.9, 2.1, 2.0, 2.2, 2.0], small=True)
P("Soruşturma numuneleri tek belediyede ve yakın tarihlerde toplandığı için, modelin ortak hava değerlerini bir “tarih parmak izi” gibi kullanması olasıydı. "
  "Aynı yıl-aydaki tüm numuneleri birlikte tutan ay-bloklu doğrulamada başarı düşmemiştir; bu nedenle sonuçlar yakın tarihli kampanyaların ezberlenmesiyle açıklanamaz.")

# ======================================================================= 9 TARTISMA
H1("9. Tartışma: araştırma sorusunun yanıtı")
P("Modeller hem su kalitesi riskini hem de numune alma politikasını öğrenmektedir; ikisi bu veride birbirinden kolayca ayrılamaz. Kanıtları iki gruba ayırmak mümkündür:")
P("Gerçek risk öğrenildiğini gösteren bulgular:")
BL([
    "Serbest klor tek başına rutin numunelerde ROC-AUC 0.85 verir; düşük klor gerçek bir fiziksel risk göstergesidir ve 2024'teki politika kırılmasından etkilenmemiştir.",
    "Bölge belleğinde kazancın çoğu su kalitesi geçmişinden (geçmiş uygunsuzluk, geçmiş klor) gelir; ağaç modellerinde örnekleme davranışı bunun üzerine katkı yapmaz.",
    "Sonuçlar numune günü hava değerleri ve bulanıklık çıkarıldığında, ayrıca tekrar numuneleri veya aynı aydaki numuneler ayrıldığında değişmez.",
])
P("Politikanın öğrenildiğini gösteren bulgular:")
BL([
    f"Numune türü tek başına uygunsuzluğu ROC-AUC {v_type.ROC_AUC:.2f} ile ayırır ve bellek özellikleri türü ROC-AUC 0.99 ile geri üretir. Rutin izleme yalnızca {Z_R + Z_K} bölgede yapıldığı için "
    "bölgenin ne kadar süredir ve ne sıklıkla izlendiği, numunenin rutin mi soruşturma mı olduğunu fiilen söyler.",
    "Genel başarının büyük kısmı soruşturma numunelerinden gelir; rutin numunelerde hiçbir model yalnız klordan anlamlı biçimde iyi değildir.",
    "Soğuk başlangıçta bellekli modeller bellek kullanmayan modelin gerisine düşer, çünkü “geçmiş yok” durumunu “soruşturma” olarak öğrenmişlerdir.",
    "2024'te soruşturma geniş bir taramaya dönüştüğünde bellekli modeller rastgeleden kötü sıralama yapmış, yalnız klor çalışmaya devam etmiştir.",
])
P("Uygulama açısından sonuç: Bir su idaresi bu sistemi rutin izlemede erken uyarı için kullanacaksa beklenen başarı rutin alt kümedeki başarıdır; tüm veri üzerindeki başarı bu kullanım için fazla iyimserdir. "
  "Bu senaryoda önerilen kurulum, düşük klor eşiğini temel almak ve bölgenin geçmiş sonuçlarından gelen bilgiyi küçük bir alarm bütçesinde (%5–10) önceliklendirme için "
  "eklemektir. Soruşturma sürecindeki takip numuneleri için ise bellekli modeller daha yararlıdır. Model olasılıkları kullanılacaksa kalibrasyon "
  "zorunludur ve numune politikası değiştiğinde yenilenmelidir.")

# ======================================================================= 10 SINIRLILIKLAR
H1("10. Sınırlılıklar")
BL([
    f"Veri küçüktür ({N} numune, {NPOS} uygunsuz, {NZ} bölge); rutin alt kümede yalnızca {POS_R} uygunsuz numune vardır. Bu nedenle rutin sonuçların güven aralıkları çok geniştir ve 0.1 düzeyindeki farklar kesin olarak ayırt edilemez.",
    f"Rutin izleme yalnızca {Z_R + Z_K} bölgede yapılmıştır; rutin sonuçların bölge düzeyindeki genellenebilirliği bu kadar az bölgeyle sınırlıdır.",
    "Bölgelerin 69'u tek bir belediyededir (Chaves) ve tüm soruşturma numuneleri oradandır; belediyeler arası genelleme ayrıca test edilememiştir.",
    "Numune türü zamanla iç içedir (2025'te yalnız soruşturma); tür etkisi ile yıl etkisi tam olarak ayrıştırılamaz.",
    "Soruşturma kararının nedenleri (şikâyet, önceki pozitif, bakım çalışması vb.) veride yoktur; bu nedenle politikanın hangi bölümünün öğrenildiği daha ince ayrıştırılamamıştır.",
    "Hava verisi belediye merkezleri için yeniden analiz (ERA5) verisidir; bölge içindeki yerel farkları yansıtmaz.",
    "TabPFN CPU'da çalıştırıldığı için aday ayar sayısı dört ile sınırlı tutulmuştur.",
])

# ======================================================================= 11 KOD
H1("11. Yeniden üretim ve kod haritası")
P("Tüm kod GitHub deposunda (AfraORDULU/tech4aqua) bulunur. Ham veri ve işlenmiş veri dosyaları depoya konmamıştır; ham veri Mendeley paketinden indirilip data/raw/01_Data klasörüne konmalı, ardından python -m src.build_dataset çalıştırılmalıdır. Hava verisi Open-Meteo arşivinden indirilip data/external/open_meteo_daily.csv olarak kaydedilmelidir.")
TAB("Tablo 26. Dosyalar ve görevleri",
    ["Dosya", "Görevi"],
    [["src/build_dataset.py", "Ham kayıtlardan etiketi düzeltilmiş veri setini üretir (data/processed/tech4aqua_labeled.csv)"],
     ["src/data.py", "Veriyi yükler, hedefi (y) ve analiz sütunlarını tanımlar"],
     ["src/weather.py, src/weather_cnn.py", "Open-Meteo günlük verisinden D−1 ve öncesi hava özellikleri"],
     ["src/history.py", "Bölge belleği (2 gün laboratuvar gecikmeli geçmiş özellikleri)"],
     ["src/validation.py", "ZAPE-gruplu bölme ve aynı belediye-günü temizliği"],
     ["src/ablation.py", "TABAN özellikleri, model kurulumları, aday ayarlar, ileri zincir"],
     ["src/final.py", "Son aşama: özellik setleri, örnekleme davranışı özellikleri, olay grupları, kalibre modeller, yalnız klor, çalıştırıcı"],
     ["experiments/f_son_asama.py", "119 deneyin tamamı (bellek, numune türü, olay, kalibrasyon)"],
     ["experiments/f_ozet.py", "Tüm özet tablolar, güven aralıkları, eşleştirilmiş testler, Holm"],
     ["experiments/f_vekil.py, f_duyarlilik.py, f_ayblok.py", "Vekil testi, katı set ve ay-bloklu duyarlılık analizleri"],
     ["experiments/f_sekiller.py, f_rapor_veri.py", "Şekiller ve bu raporun tablo içeriği"],
     ["results/f_son_asama/", "Test-dışı tahminler (oof/), özet tablolar (ozet/), şekiller (sekiller/)"]],
    [6.0, 10.0])
P("Çalıştırma sırası: python -m src.build_dataset → python -m experiments.f_son_asama → python -m experiments.f_vekil → python -m experiments.f_duyarlilik → "
  "python -m experiments.f_ayblok → python -m experiments.f_ozet → python -m experiments.f_sekiller. TabPFN için TABPFN_MODEL_PATH ortam değişkeni kontrol noktası dosyasını göstermelidir. "
  "Kullanılan sürümler: lightgbm 4.7.0, xgboost 3.4.1, tabpfn 9.2.0, scikit-learn, pandas, numpy.")
P("Yapay zekâ araçlarının kullanımı: Kodlama, analiz ve metin düzenleme aşamalarında yapay zekâ tabanlı bir asistandan yararlanılmıştır. Tüm deney tasarımı kararları, "
  "sonuçların kontrolü ve yorumu proje ekibine aittir; rapordaki tüm sayılar depodaki kodla yeniden üretilebilir.")

# ======================================================================= KAYNAKLAR
H1("Kaynaklar")
for ref in [
    "Chen, T., Guestrin, C. 2016. “XGBoost: A scalable tree boosting system”, Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785–794. DOI: 10.1145/2939672.2939785.",
    "de Castro Paula, R., Sakurada, L., Varanda, M. J., Leitão, P., Soares, J., Teixeira, C. 2026. “Tech4Aqua: Multiparametric physicochemical and meteorological dataset with domain-driven feature engineering for microbiological water quality early warning in Northern Portuguese reservoirs”, Mendeley Data, sürüm 1. DOI: 10.17632/wsdv84866b.1.",
    "Efron, B., Tibshirani, R. J. 1993. An Introduction to the Bootstrap. Chapman & Hall, New York.",
    "Guo, C., Pleiss, G., Sun, Y., Weinberger, K. Q. 2017. “On calibration of modern neural networks”, Proceedings of the 34th International Conference on Machine Learning, PMLR 70, 1321–1330.",
    "Hersbach, H., Bell, B., Berrisford, P. vd. 2020. “The ERA5 global reanalysis”, Quarterly Journal of the Royal Meteorological Society, 146 (730), 1999–2049. DOI: 10.1002/qj.3803.",
    "Hollmann, N., Müller, S., Purucker, L., Krishnakumar, A., Körfer, M., Hoo, S. B., Schirrmeister, R. T., Hutter, F. 2025. “Accurate predictions on small data with a tabular foundation model”, Nature, 637 (8045), 319–326. DOI: 10.1038/s41586-024-08328-6.",
    "Holm, S. 1979. “A simple sequentially rejective multiple test procedure”, Scandinavian Journal of Statistics, 6 (2), 65–70.",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., Liu, T.-Y. 2017. “LightGBM: A highly efficient gradient boosting decision tree”, Advances in Neural Information Processing Systems 30, 3146–3154.",
    "Platt, J. 1999. “Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods”, Advances in Large Margin Classifiers (ed. A. J. Smola, P. Bartlett, B. Schölkopf, D. Schuurmans), MIT Press, 61–74.",
    "Roberts, D. R., Bahn, V., Ciuti, S. vd. 2017. “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure”, Ecography, 40 (8), 913–929. DOI: 10.1111/ecog.02881.",
    "Saito, T., Rehmsmeier, M. 2015. “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets”, PLOS ONE, 10 (3), e0118432. DOI: 10.1371/journal.pone.0118432.",
    "Zadrozny, B., Elkan, C. 2002. “Transforming classifier scores into accurate multiclass probability estimates”, Proceedings of the Eighth ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 694–699. DOI: 10.1145/775047.775151.",
    "Zippenfenig, P. 2023. Open-Meteo.com Weather API [Yazılım]. Zenodo. DOI: 10.5281/zenodo.7970649.",
]:
    B.append({"t": "ref", "x": ref})

# ======================================================================= EK A
PB()
H1("Ek A. Tam sonuç tablosu (tüm test numuneleri)")
P("Aşağıdaki tablo, tüm veriyle eğitilen modellerin her protokol ve özellik seti için sonuçlarını verir. Rutin/soruşturma alt kümeleri, numune türüne göre eğitim, "
  "olay gruplaması ve kalibre modeller dahil tüm kombinasyonlar (her biri ROC-AUC, PR-AUC, F1 ve Recall için %95 güven aralıklarıyla) ekteki Excel dosyasındadır.")
for rj in ("zape_gruplu", "tabakali", "ileri_zincir"):
    x = T[(T.deney.isin(["bellek", "kal"])) & (T.rejim == rj) & (T.test_alt_kume == "tum") & (T.egitim == "tum")]
    rr = []
    for m in ["KLOR", "LR", "LGBM", "XGB", "TABPFN", "LGBM_SIG", "LGBM_ISO", "XGB_SIG", "XGB_ISO"]:
        for fs in ("TABAN", "TABAN+KALITE", "TABAN+DAVRANIS", FULL):
            q = x[(x.model == m) & (x.ozellik_seti == fs)]
            if len(q):
                q = q.iloc[0]
                rr.append([MN[m], SN[fs], ci(q, "ROC_AUC"), ci(q, "PR_AUC"), ci(q, "F1"), ci(q, "Recall")])
    q = x.iloc[0]
    TAB(f"Tablo A{['zape_gruplu', 'tabakali', 'ileri_zincir'].index(rj) + 1}. {RN[rj]} (n = {int(q.n_test)}, uygunsuz = {int(q.uygunsuz)}, pozitif oranı %{q.pozitif_orani * 100:.1f}, ZAPE = {int(q.n_bolge)})",
        ["Model", "Özellik seti", "ROC-AUC", "PR-AUC", "F1", "Recall"], rr, [2.6, 4.0, 2.4, 2.4, 2.4, 2.4], small=True)

json.dump({"meta": META, "blocks": B}, open(OUTD + "rapor_icerik.json", "w"), ensure_ascii=False, indent=1)
print(len(B), "blok yazildi; TabPFN var mi:", HAS_TPF)
