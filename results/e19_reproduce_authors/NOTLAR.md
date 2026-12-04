# Aşama 1 notları (yazar betiklerinin yeniden üretimi)

- Veri: Mendeley wsdv84866b sürüm 1 (yerel kopya). Ham dosya (Base_Revisada) 118 ZAPE, 2004-09-02 .. 2025-12-05;
  koliform ölçümü yalnızca 72 ZAPE'de ve 2008-01-17'den itibaren var (2004'te toplam 2 kayıt). 72/118 ve 2004/2008 farkı buradan.
- 01_feature_engineering.py çalıştı ama yayımlanmış CSV'yi birebir üretmiyor: (1540, 101) üretir, yayımlanan (1540, 113).
  Yalnız yayımlanan dosyada: MES, SIN_MES, COS_MES, FLAG_* (7), INDICE_* (2), DEMANDA_CLORO_PROXY. Betik bunun yerine DEMANDA_PARTICULADA_CLORO üretir.
  Eksik klorlu 15 numunede betik DEGRADACAO_TERMICA_CLORO = T/(0+0.1) (medyan 211) verir; yayımlanan dosyada bu hücreler boş.
- 02_model_training_optuna.py: adına rağmen Optuna kullanmıyor; sabit ayarlı LightGBM, eşik 0.30, tek bölme (seed 42). Aynı gün arındırma yok.
  Yayımlanan CSV ile: tabakalı ROC .883 / PR .668 / F1 .584 / Recall .654; mekânsal gruplu ROC .843 / PR .614 / F1 .503 / Recall .736.
  Betik 01 çıktısıyla: tabakalı .881 / .671 / .568 / .644; gruplu .857 / .637 / .532 / .737.
- 03_explainability_shap.py güncel sklearn/LightGBM ile çalışmıyor (tamamı boş sütunlar atılıyor; LightGBM özel karakterli sütun adını kabul etmiyor).
  En küçük düzeltme (keep_empty_features=True, .values ile eğitim) 03_explainability_shap_fixed.py; SHAP sırası: bozunma oranı, ZAPE tarihsel hata oranı, son numuneden geçen gün, klor.
- 04_forensic_audit.py: 5 vektörden yalnız 1, 2 ve 5 uygulanmış; vektör 2 çıktısı "33/72 (100.0%)" yazıyor (yüzde sabit metin). Kronolojik test (<=2022 / >2022): ROC .825, Recall .649, Precision .533 (yayımlanan CSV).
- Etiket: "<1" sonuçları pozitif sayılıyor (clean_numeric "<" işaretini siliyor) -> 84 pozitif; düzeltilmiş 82.
- Sürüm karşılaştırması (2026-12-04): Mendeley sürüm 2 sayfasından indirilen 10 dosyanın tamamı (README, requirements, 4 veri dosyası, 4 betik)
  projede kullanılan kopyayla MD5 olarak birebir aynı. Sürüm 2 yalnızca sayfa üst verisini değiştirmiş; analizler iki sürüm için de geçerli.
