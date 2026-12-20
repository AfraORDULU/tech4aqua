# Tech4Aqua · Su Kalitesi Risk İzleme (web uygulaması)

Bitirme projesinin sonuçlarını, bir su idaresinin günlük işinde kullanabileceği biçimde sunan
tarayıcı uygulaması. Kurulum ve çalıştırma adımları depo kökündeki [README](../README.md) dosyasındadır.

## Ekranlar

| Ekran | İçerik |
|---|---|
| Genel bakış | Çalışma tarihine göre son 365 günün özeti, yıllık numune türü ve uygunsuzluk oranı, belediye karşılaştırması, son numuneler, planlama özeti |
| Yeni numune | Tarih, belediye, bölge (ZAPE), kontrol türü, serbest klor, laboratuvar ve numuneyi alan personel ile kayıt; laboratuvar sonucu beklenmeden risk değerlendirmesi |
| Numune arşivi | Tarihsel ve sistemde oluşturulan tüm numuneler; filtreleme, ayrıntı paneli, laboratuvar sonucunun girilmesi |
| Dağıtım bölgeleri | Bölge profili, bellek durumu (soğuk/ılık), klor geçmişi grafiği, numune geçmişi, sonraki rutin numune |
| Planlama | Gecikmiş/yaklaşan rutin numuneler, uygunsuz sonuç sonrası takip, klor kontrolü, beklenen laboratuvar sonuçları |
| Hava durumu | Belediyelere göre günlük yağış ve sıcaklık, modelin kullandığı hava özellikleri, Open-Meteo arşivinden güncelleme |
| Numune alma politikası | Gözlenen numune aralıkları, yıllara göre kontrol türleri, düzenlenebilir kurum kuralları |
| Model ve kalibrasyon | Model kartı, doğrulama sonuçları (%95 güven aralığı), güvenilirlik eğrileri, alarm bütçesi simülasyonu |

**Çalışma tarihi:** Üst çubuktaki tarih, uygulamanın "bugün" kabul ettiği gündür. Bütün ekranlar,
bölge belleği ve planlama yalnızca bu tarihe kadar kayıtlı bilgiyi kullanır. Tarih geriye alınarak
geçmişteki bir günün durumu, o gün bilinenlerle yeniden görülebilir.

## Risk değerlendirmesi nasıl yapılır?

1. **Özellikler** (`src/lib/features.ts`) yalnızca numune anında bilinen bilgilerden üretilir:
   serbest klor, ay, klor < 0,2 bayrağı; belediye için D−1 ve önceki günlerin yağış/sıcaklık pencereleri;
   aynı bölgenin en az 2 gün önce alınmış ve sonucu bilinen numunelerinden bölge belleği
   (su kalitesi geçmişi ve örnekleme davranışı). Numune türü, laboratuvar ve personel modele girmez.
2. **Model** (`src/lib/model.ts`): 200 ağaçlı LightGBM, raporda "KATI + KALİTE + DAVRANIŞ" olarak geçen
   özellik setiyle 522 numunenin tamamında eğitilmiştir. Ağaçlar `public/data/model.json` içindedir ve
   tarayıcıda değerlendirilir.
3. **Kalibrasyon:** Ham çıktı, ZAPE-gruplu test-dışı tahminlerle öğrenilen Platt veya izotonik
   dönüşümle olasılığa çevrilir (Model ve kalibrasyon ekranından seçilir).
4. **Risk seviyesi:** Ham skorun test-dışı dağılımdaki yeri; ilk %5 Kritik, %5–15 Yüksek, %15–30 Orta.
5. **Açıklama:** Her ağaçta karar yolu boyunca düğüm değerindeki değişim, o düğümü bölen özelliğe
   yazılır (Saabas yöntemi). Katkıların toplamı modelin log-odds çıktısına eşittir.

Arşivdeki tarihsel numunelerde gösterilen risk, modelin o bölgeyi eğitimde görmediği ZAPE-gruplu
çapraz doğrulamadan gelen test-dışı tahmindir.

## Doğrulama

`npm run verify`, 522 numunenin her biri için özellikleri o numunenin tarihindeki bilgiyle tarayıcı
koduyla yeniden hesaplar ve Python çıktısıyla karşılaştırır (`scripts/fixtures/parity.json`).
Olasılık farkı 1e-15 düzeyindedir.

## Veri saklama

Sistemde oluşturulan numune kayıtları, kurum kuralları ve indirilen hava verisi tarayıcının yerel
deposunda (localStorage) tutulur; sunucuya gönderilmez. Tarayıcı verisi silinirse bu kayıtlar da silinir.

## Dosyalar

```
web/
├── public/data/            model.json, samples.json, weather.json, metrics.json, zones.json
├── scripts/verify.ts       Python ile eşitlik testi
├── src/lib/                features.ts, model.ts, schedule.ts, store.tsx, dates.ts, types.ts
├── src/pages/              ekranlar
└── src/components/         ortak bileşenler, risk paneli
```

Veri ve model dosyaları `experiments/f_web_veri.py` ile üretilir.

## Kaynaklar

- Veri: de Castro Paula, R. vd. (2026). Tech4Aqua. Mendeley Data, DOI 10.17632/wsdv84866b. Lisans: CC BY 4.0.
- Hava: Open-Meteo geçmiş hava arşivi (ERA5 tabanlı), https://open-meteo.com
- Model: Ke, G. vd. (2017). LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30.
