# Tech4Aqua · Koliform riski izleme ve karar destek (web uygulaması)

Bitirme projesinin sonuçlarını üç ekranda gösteren tarayıcı uygulaması. Kurulum ve çalıştırma
adımları depo kökündeki [README](../README.md) dosyasındadır.

## Ekranlar

| Ekran | İçerik |
|---|---|
| Genel bakış | Seçilen ayın numuneleri, modelin riskine göre sıralı. Laboratuvara önce gönderilecek numuneler için öneri. "Laboratuvar sonucunu göster" ile gerçek sonuçlar. Örnek aylar: Ekim 2024, Temmuz 2017, Ocak 2024 |
| Risk | Belediye, bölge, tarih, serbest klor ve numune türü ile yeni numune girişi. Kalibre risk, seviye, lojistik regresyonun ikinci görüşü, yalnız klor kuralı. Riski artıran ve azaltan bilgiler. Örnekleme davranışı değiştiğinde riskin nasıl değiştiği |
| Model | Model karşılaştırması (rutin, soruşturma, gelecek yıllar), güvenilirlik eğrisi, yıllara göre politika değişimi, modelin güvenilmediği durumlar |

## Risk nasıl hesaplanır?

1. Özellikler (`src/lib/features.ts`) yalnızca numune anında bilinen bilgilerden üretilir: serbest klor,
   ay, klor < 0,2 bayrağı, belediye için D−1 ve önceki günlerin hava pencereleri, aynı bölgenin en az
   2 gün önce alınmış ve sonucu bilinen numunelerinden bölge belleği. Numune türü modele girmez.
2. Ana model (`src/lib/model.ts`): 200 ağaçlı LightGBM (KATI + KALİTE + DAVRANIŞ), Platt kalibrasyonu.
   İkinci görüş: aynı özelliklerle lojistik regresyon, Platt kalibrasyonu.
3. Genel bakıştaki riskler bölge-gruplu test-dışı tahminlerdir (model o numuneyi eğitimde görmemiştir).
4. Açıklamalar Saabas yöntemiyle, ağaçlardaki karar yolundan hesaplanır.

## Doğrulama

`npm run verify`, 522 numunenin tamamında tarayıcıdaki özellik, LightGBM ve lojistik regresyon
hesaplamasının Python (`experiments/f_web_veri.py`) ile aynı sonucu verdiğini sınar.

Veri dosyaları `public/data/` içinde hazırdır. Yeniden üretmek için proje kökünde
`python -m experiments.f_web_veri` çalıştırılır.
