"""Son asama sonuc tablolarini tek Excel dosyasinda toplar.
Cikti: docs/son_asama/Tech4Aqua_Tam_Sonuc_Tablolari.xlsx
Calistirma: python3 -m experiments.f_excel"""
import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

O = "results/f_son_asama/ozet/"
OUT = "docs/son_asama/Tech4Aqua_Tam_Sonuc_Tablolari.xlsx"
SHEETS = [
    ("Tam sonuclar", "tam_sonuc_tablosu.csv", "Tüm deney × model × protokol × özellik seti × eğitim türü × test alt kümesi. _lo/_hi: %95 ZAPE bootstrap güven aralığı (1000 tekrar)."),
    ("Bellek testleri", "bellek_karsilastirma.csv", "Özellik setleri arasındaki eşleştirilmiş farklar (ZAPE bootstrap, 2000 tekrar). Holm: her protokol × model × ölçüt ailesi içinde."),
    ("Numune turu testleri", "numune_turu_karsilastirma.csv", "Eğitim türü karşılaştırmaları (rutin/soruşturma/tümü). Holm: her protokol × ölçüt içinde."),
    ("Soguk-ilik gecmis", "soguk_ilik_gecmise_gore.csv", "Test bölgesinin bilinen geçmiş numune sayısına göre ılık/soğuk/bellek yok başarısı (ZAPE-gruplu)."),
    ("Soguk-ilik testleri", "soguk_ilik_karsilastirma.csv", "Ilık − soğuk ve soğuk − bellek yok farkları (eşleştirilmiş ZAPE bootstrap, Holm)."),
    ("Kalibrasyon", "kalibrasyon.csv", "ECE (10 eşit sayılı kutu), Brier, kalibrasyon eğimi ve kesişimi; köşeli değerler %95 ZAPE bootstrap GA (500 tekrar)."),
    ("Kalibrasyon testleri", "kalibrasyon_karsilastirma.csv", "TabPFN ile diğer modellerin Brier farkı (eşleştirilmiş ZAPE bootstrap, 2000 tekrar; Holm her protokol içinde). Negatif fark: TabPFN daha iyi."),
    ("Guvenilirlik egrileri", "guvenilirlik_egrileri.csv", "Güvenilirlik eğrisi noktaları: kutu başına ortalama tahmin ve gözlenen oran."),
    ("Alarm butceleri", "alarm_butceleri.csv", "Bütçe: ilgili alt kümenin en riskli görülen yüzdesi. yakalama_orani = yakalanan / toplam uygunsuz; alarm_kesinligi = yakalanan / alarm."),
    ("Olay gruplari", "olay_gruplari.csv", "Ardışık numune arası ≤ W gün olan aynı bölge numuneleri bir olaydır."),
    ("Gun farki dagilimi", "gun_farki_dagilimi.csv", "Aynı bölgede bir önceki numuneden bu yana geçen gün (çeyreklikler, yüzdelikler)."),
    ("Yillik ozet", "yillik_ozet.csv", "Yıllara göre numune türü, uygunsuzluk, eksik veri ve klor dağılımı."),
    ("Yillik basari", "yillik_basari.csv", "İleri zincirde test yılı bazında başarı (KLOR: TABAN, diğerleri tam bellek)."),
    ("Yillik iliski", "yillik_iliski.csv", "Yıllık ROC-AUC ile soruşturma payı / uygunsuzluk oranı arasındaki Spearman korelasyonu."),
    ("Vekil testi", "vekil_testi.csv", "Özelliklerin numune türünü tahmin gücü ve numune türünün tek başına uygunsuzluğu ayırma gücü."),
    ("Duyarlilik KATI", "duyarlilik_kati.csv", "Numune anında kesin bilinen özelliklerle (KATI set) sonuçlar; ref_: TABAN tabanlı eşdeğer set."),
    ("Duyarlilik KATI vekil", "duyarlilik_kati_vekil.csv", "KATI setlerin numune türünü tahmin gücü."),
    ("Duyarlilik ay-blok", "duyarlilik_ay_blok.csv", "Aynı yıl-aydaki tüm numuneleri birlikte tutan doğrulama ile ZAPE-gruplu doğrulamanın karşılaştırması."),
]

LEGEND = [
    ("deney", "bellek: özellik seti karşılaştırması; tur: numune türüne göre eğitim; olay: olay-gruplu doğrulama; kal: kalibre ağaçlar; duy/ayblok: duyarlılık"),
    ("model", "KLOR: yalnız klor; LR: lojistik regresyon; LGBM: LightGBM; XGB: XGBoost; TABPFN: TabPFN v2; _SIG: Platt kalibrasyonu; _ISO: izotonik kalibrasyon"),
    ("rejim", "tabakali: tabakalı 5 kat; zape_gruplu: bölge-gruplu 5 kat (ana protokol); ileri_zincir: önceki yıllarla eğit, sonraki yılı test et; olay_W: W günlük olay-gruplu 5 kat"),
    ("ozellik_seti", "TABAN (17 özellik); +KALITE: su kalitesi geçmişi; +DAVRANIS: örnekleme davranışı; TABAN+KALITE+DAVRANIS: tam bellek"),
    ("egitim", "Modelin hangi numunelerle eğitildiği: tum, rutin, sorusturma"),
    ("test_alt_kume", "Başarının hangi test numunelerinde hesaplandığı: tum, rutin, sorusturma"),
    ("pozitif_orani", "Test alt kümesindeki uygunsuzluk oranı (= rastgele tahminin PR-AUC'si)"),
    ("n_bolge", "Test alt kümesindeki ZAPE sayısı (güven aralığının dayandığı birim sayısı)"),
    ("_lo / _hi", "%95 güven aralığının alt ve üst sınırı (ZAPE düzeyinde bootstrap)"),
    ("F1, Recall", "Eşik iç doğrulamada F1'i en yüksek yapan değerdir; test verisi eşik seçiminde kullanılmaz"),
    ("Tohumlar", "Tabakalı, ZAPE-gruplu, olay ve ay-blok: 3 tohum (0,1,2), nokta tahminleri tohum ortalaması olasılıkla; ileri zincir: tek tohum"),
]

HEAD = Font(name="Arial", bold=True, color="000000")
BODY = Font(name="Arial")
FILL = PatternFill("solid", fgColor="E7E6E6")

wb = Workbook()
ws = wb.active
ws.title = "Okuma rehberi"
ws["A1"] = "Tech4Aqua — Son aşama tam sonuç tabloları"
ws["A1"].font = Font(name="Arial", bold=True, size=14)
ws["A2"] = "Kaynak: results/f_son_asama/ozet/*.csv (experiments/f_ozet.py ve duyarlılık betikleri). Tüm değerler deney çıktılarıdır, elle girilmemiştir."
ws["A2"].font = BODY
ws["A4"], ws["B4"] = "Sütun / terim", "Anlamı"
for c in ("A4", "B4"):
    ws[c].font, ws[c].fill = HEAD, FILL
for i, (k, v) in enumerate(LEGEND, start=5):
    ws.cell(i, 1, k).font = BODY
    ws.cell(i, 2, v).font = BODY
r0 = 5 + len(LEGEND) + 1
ws.cell(r0, 1, "Sayfa").font, ws.cell(r0, 2, "İçerik").font = HEAD, HEAD
ws.cell(r0, 1).fill = ws.cell(r0, 2).fill = FILL
k = r0 + 1
for name, f, desc in SHEETS:
    if os.path.exists(O + f):
        ws.cell(k, 1, name).font = BODY
        ws.cell(k, 2, desc).font = BODY
        k += 1
ws.column_dimensions["A"].width = 26
ws.column_dimensions["B"].width = 140

for name, f, desc in SHEETS:
    if not os.path.exists(O + f):
        continue
    df = pd.read_csv(O + f)
    s = wb.create_sheet(name)
    s["A1"] = desc
    s["A1"].font = Font(name="Arial", italic=True)
    for j, c in enumerate(df.columns, start=1):
        cell = s.cell(3, j, c)
        cell.font, cell.fill = HEAD, FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for i, rec in enumerate(df.itertuples(index=False), start=4):
        for j, v in enumerate(rec, start=1):
            if isinstance(v, float) and pd.isna(v):
                v = None
            elif hasattr(v, "item"):
                v = v.item()
            cell = s.cell(i, j, v)
            cell.font = BODY
            if isinstance(v, float):
                cell.number_format = "0.000"
    for j, c in enumerate(df.columns, start=1):
        w = max([len(str(c))] + [len(f"{x:.3f}" if isinstance(x, float) else str(x)) for x in df.iloc[:200, j - 1]])
        s.column_dimensions[get_column_letter(j)].width = min(max(9, w + 2), 40)
    s.freeze_panes = "A4"
    s.auto_filter.ref = f"A3:{get_column_letter(len(df.columns))}{len(df) + 3}"

os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
print("yazildi", OUT, len(wb.sheetnames), "sayfa")
