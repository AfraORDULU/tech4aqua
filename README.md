# Tech4Aqua – Görülmemiş Su Bölgelerinde Koliform Riski Tahmini

İçme suyu numunesinde koliform uygunsuzluğunu, laboratuvar sonucunu (24–48 saat)
beklemeden ve modelin eğitimde hiç görmediği su tedarik bölgelerinde (ZAPE)
tahmin etmeye çalışan bitirme projesi.

Veri seti: [Tech4Aqua – Mendeley Data](https://data.mendeley.com/datasets/wsdv84866b/1)

## Web uygulaması: Su Kalitesi Risk İzleme

Projenin sonuçları, tarayıcıda çalışan bir izleme ve karar destek uygulamasına dönüştürülmüştür
(`web/` klasörü). Uygulama; numune kaydı ve laboratuvar öncesi risk değerlendirmesi, numune arşivi,
dağıtım bölgesi profilleri, planlama (rutin, takip ve laboratuvar işleri), hava verisi, numune alma
politikası ve model/kalibrasyon ekranlarından oluşur. Model tarayıcıda çalışır; sunucu gerekmez.

### Gereksinim

[Node.js](https://nodejs.org) 22 LTS veya üstü (en az 20.19). Kurulu olup olmadığını görmek için:

```bash
node -v
```

### Kurulum

Aşağıdaki komutlar macOS, Linux ve Windows'ta (PowerShell veya Komut İstemi) aynıdır.

**1. Projeyi indirin**

```bash
git clone https://github.com/AfraORDULU/tech4aqua.git
```

> Git yüklü değilse: GitHub sayfasında yeşil **Code** butonu → **Download ZIP** ile indirip klasörü çıkartın.

**2. Uygulama klasörüne girin**

```bash
cd tech4aqua/web
```

**3. Bağımlılıkları kurun**

```bash
npm install
```

Bu komut React, TypeScript, Vite ve grafik kütüphanesini `node_modules` klasörüne indirir.
İnternet bağlantısı gerektirir ve yalnızca ilk seferde yapılır.

### Çalıştırma

```bash
npm run dev
```

Uygulama tarayıcıda kendiliğinden açılır. Açılmazsa terminalde görünen adresi tarayıcıya yazın:

```
  ➜  Local:   http://localhost:5173/
```

Durdurmak için terminalde **Ctrl + C**'ye basın.

### Doğrulama testi (isteğe bağlı)

```bash
npm run verify
```

Tarayıcıdaki özellik ve model hesaplamasının Python'daki hesaplamayla aynı sonucu verdiğini
522 numunenin tamamında sınar.

Uygulamanın veri ve model dosyaları (`web/public/data/`) depoda hazır gelir; Python kurmak gerekmez.
Bu dosyaları yeniden üretmek için proje kökünde `python -m experiments.f_web_veri` çalıştırılır.
Ayrıntılar: [web/README.md](web/README.md).

## Kurulum (araştırma kodu)

```bash
python -m venv tech4aquavenv
source tech4aquavenv/bin/activate        # Windows: tech4aquavenv\Scripts\activate
pip install -r requirements.txt
```

## Veriyi yerleştirme

Veri dosyaları GitHub'a yüklenmez (`.gitignore` içinde `data/` var).
Her bilgisayarda bir kez şunu yapın:

1. Mendeley sayfasından veri paketini indirip açın.
2. `01_Data` ve `02_Scripts` klasörlerini `data/raw/` altına kopyalayın.
   Sonuçta şu dosya bulunmalı: `data/raw/01_Data/Base_Revisada_Tech4Aqua.xlsx`
3. Etiketi düzeltilmiş veri setini üretin:

```bash
python -m src.build_dataset
```

Bu komut `data/processed/tech4aqua_labeled.csv` dosyasını oluşturur.

4. Günlük hava verisini indirin (gecikmeli yağış deneyi için). Aşağıdaki bağlantı,
   Chaves, Montalegre ve Boticas için 2007-12-01 – 2025-12-31 arası günlük yağış ve
   sıcaklık verisini CSV olarak indirir. Dosyayı `data/external/open_meteo_daily.csv`
   adıyla kaydedin.

   https://archive-api.open-meteo.com/v1/archive?latitude=41.74,41.82,41.69&longitude=-7.47,-7.79,-7.67&start_date=2007-12-01&end_date=2025-12-31&daily=precipitation_sum,temperature_2m_max,temperature_2m_mean&timezone=Europe/Lisbon&format=csv

## Deneyleri çalıştırma

Bütün komutlar proje kök klasöründen çalıştırılır.

| Komut | Ne yapar? | Çıktı |
|---|---|---|
| `python -m src.data_quality_report` | Veri analizi ve etiket denetimi | `results/data_audit/` |
| `python -m experiments.e01_baseline` | 3 model × 3 özellik seti, arındırılmış ZAPE gruplu CV | `results/e01_baseline/` |
| `python -m experiments.e02_routine_and_chlorine` | Rutin numunelerde performans ve yalnız klor kıyası (e01 gerekli) | `results/e02_routine_and_chlorine/` |
| `python -m experiments.e03_temporal` | Zamana göre doğrulama: geçmişle eğit, sonraki yılları test et | `results/e03_temporal/` |
| `python -m experiments.e04_weather_lags` | Son 3/7/14 günün yağışı gibi gecikmeli hava özellikleri | `results/e04_weather_lags/` |
| `python -m experiments.e05_model_comparison` | LR, LightGBM, MLP, GroupDRO, CORAL; ZAPE CV, zamansal ve belediye dışarıda bırakma protokolleri | `results/e05_model_comparison/` |
| `python -m experiments.e06_alarm_budget` | Rutin numunelerde %5 / %10 / %20 alarm bütçesinde yakalanan pozitifler (e01 gerekli) | `results/e06_alarm_budget/` |
| `python -m experiments.e07_chlorine_temperature` | Klor, sıcaklık ve termal özellik ile 4 LR modeli (M1–M4) | `results/e07_chlorine_temperature/` |
| `python -m experiments.e07b_m3_vs_chlorine` | M3'ün eğitimsiz klora karşı testi; M1 havuzlama tanısı (e07 gerekli) | `results/e07_chlorine_temperature/7b_*` |
| `python -m experiments.e09_warm_start` | Warm-start: bölge geçmişi özellikleri, soğuk → sıcak başlangıç eğrisi | `results/e09_warm_start/` |
| `python -m experiments.e10_fractional_labels` | Kesirli koliform sonuçlu 5 numune için duyarlılık testi | `results/e10_fractional_labels/` |
| `python -m experiments.e11_sequence_models` | Bölge geçmişini dizi olarak okuyan GRU / 1D-CNN (sabit ayar) | `results/e11_sequence_models/` |
| `TABPFN_MODEL_PATH=... python -m experiments.e12_tabpfn_cnn` | TabPFN v2 ve tablo 1D-CNN, üç test senaryosu | `results/e12_tabpfn_cnn/` |
| `TABPFN_MODEL_PATH=... python -m experiments.e13_tabpfn_history` | TabPFN + bölge geçmişi; test dışı olasılıklar (oof.csv) | `results/e13_tabpfn_history/` |
| `python -m experiments.e14_sequence_selection` | Dizi modelleri: dizi uzunluğu ve epoch eğitim içinde seçilir; GRU'lar için gelecek yıl testi | `results/e14_sequence_selection/` |
| `python -m experiments.e15_error_calibration` | Hata analizi ve kalibrasyon (E13 çıktısını kullanır) | `results/e15_error_calibration/` |
| `TABPFN_MODEL_PATH=... python -m experiments.e16_routine_history` | Bölge geçmişi yalnız rutin numunelerden hesaplanırsa (LR, TabPFN) | `results/e16_routine_history/` |
| `python -m experiments.e17_decision_analysis` | Alarm bütçesi, eşik eğrileri, başarı eğrisi (E13, E14, E16 çıktılarını kullanır) | `results/e17_decision_analysis/` |

E08 numarası, henüz yapılmamış "ZAPE-ay örnekleme önceliklendirmesi" önerisine ayrılmıştır.

## Toplantı dokümanları

- `docs/2_toplanti_model_secimi.pdf`: 2. toplantı (10 Kasım). Hocanın sorularına cevaplar,
  model seçimi, doğrulama planı ve metrikler. İçindeki bütün sayılar `experiments/` altındaki
  deneylerden üretildi.

## Klasör yapısı

```
src/
  config.py           dosya yolları
  build_dataset.py    ham kayıtlardan etiketi düzeltilmiş veri setini üretir
  data.py             veriyi yükler, özellik setlerini (A, B, C) tanımlar
  validation.py       doğrulama protokolleri (ZAPE gruplu + arındırılmış CV, zamansal bölme)
  models.py           model tanımları (LR, RF, LightGBM)
  deep.py             MLP (derin öğrenme) + alan genelleme (GroupDRO, CORAL), PyTorch
  history.py          bölge geçmişi (warm-start) özellikleri; yalnızca en az 2 gün önce alınmış numuneler
  weather.py          günlük hava verisinden gecikmeli özellikler (yalnızca numune gününden önceki günler)
  evaluation.py       deney döngüsü, eşik seçimi, metrikler, ZAPE bootstrap
  data_quality_report.py, preprocessing.py, feature_groups.py   veri analizi raporu
experiments/          her deney ayrı bir dosya (e01_, e02_, ...)
docs/                 toplantı dokümanları (PDF)
results/              deney çıktıları
archive/              ara rapora kadar kullanılan eski betikler ve sonuçlar (yalnızca kayıt için)
app/                  demo arayüzü (henüz yeni hatta bağlanmadı)
```

## Doğrulama protokolü

- **ZAPE gruplu 5 katlı CV:** Aynı ZAPE hem eğitimde hem testte bulunamaz.
- **Arındırma:** Test numunesiyle aynı belediye-günü paylaşan numuneler o katta
  eğitimden çıkarılır. Aynı gün alınan numunelerin hava verisi neredeyse aynıdır.
- **Eşik seçimi:** Karar eşiği yalnızca eğitim verisi içinde, iç gruplu CV ile seçilir.
- **Tekrar:** Her deney 5 farklı tohumla tekrarlanır.
- Bu kuralların her biri `src/validation.py` içinde kodla doğrulanır (`assert`).

### E18 - Yayımlanmış orijinal 1D-CNN (Kaggle MoA 2. sıra, baosenguo)
Kendi 1D-CNN'imizin düşük sonucunu sınamak için tablo verisine özgü "soft-ordering" 1D-CNN,
orijinal mimari ve eğitim ayarlarıyla (`src/moa_cnn.py`) ZAPE gruplu CV'de çalıştırıldı.
Kaynak: https://github.com/baosenguo/Kaggle-MoA-2nd-Place-Solution (commit bda770c)

| Özellik | Tüm (ROC / PR) | Rutin (ROC / PR) |
|---|---|---|
| A (klor, hava, ay) | 0.684 / 0.267 | 0.722 / 0.179 |
| A + bölge geçmişi | 0.839 / 0.529 | 0.746 / 0.322 |

Sonuç kendi 1D-CNN'imizle (0.686 / 0.276) neredeyse aynı: düşük sonuç uygulama hatası değil.

## Üç aşamalı deney planı (Aralık 2026, danışman önerisi)
Rapor: `docs/Tech4Aqua_Uc_Asamali_Deney_Raporu.docx`

| Komut | Ne yapar | Çıktı |
|---|---|---|
| `python -m experiments.e19_reproduce_authors` | Aşama 1: yazar betiklerinin yeniden üretimi, V0-V4 adım adım karşılaştırma | `results/e19_reproduce_authors/` |
| `TABPFN_MODEL_PATH=... python -m experiments.e20_feature_ablation` | Aşama 2: 5 grup × 5 model × 3 rejim, eşit ayar bütçesi | `results/e20_feature_ablation/oof/` |
| `python -m experiments.e20_summarize` | Özet, ZAPE bootstrap GA, artımlı kazanç, modeller arası farklar | `results/e20_feature_ablation/*.csv` |
| `python -m experiments.e21_repeat_samples` | Numuneler arası gün farkı, tekrar numune etkisi | `results/e21_repeat_samples/` |
| `python -m experiments.e22_weather_window_cnn` | Aşama 3: 30 günlük günlük hava serisi üzerinde 1D-CNN | `results/e20_feature_ablation/oof/` (W* grupları) |
| `TABPFN_MODEL_PATH=... python -m experiments.e23_decision_explain` | Kalibrasyon, %5/%10/%20 uyarı bütçesi, SHAP ve permütasyon önemi | `results/e23_decision_explain/` |

Ayar seçimi: her modele 4 aday ayar, dış rejimi taklit eden 3 katlı iç doğrulama (ilk sürümün tek iç bölmeli sonuçları `results/e20_tek_ic_bolme_arsiv/`). GRU (bölgenin son k numunesi) aynı çerçevede G5'te çalışır: `python -m experiments.e20_feature_ablation GRU`.

Veri sürümü: Mendeley sürüm 2'nin 10 dosyası sürüm 1 ile MD5 olarak aynıdır (`results/e19_reproduce_authors/NOTLAR.md`).
