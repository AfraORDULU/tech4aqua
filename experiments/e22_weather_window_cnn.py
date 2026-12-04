"""
Deney 22 - Asama 3: gunluk hava penceresi uzerinde 1D-CNN (WCNN) ve ayni
girdiyle agac modelleri.

Girdi: statik ozellikler + numune gunundan onceki 30 gunun gunluk yagis,
en yuksek ve ortalama sicaklik serisi (yalnizca D-30..D-1).
  W3_pencere        : G2 (temel 5 + klor/bozunma) + ham pencere
  W5_pencere_bellek : G2 + hidrolik + bolge bellegi + ham pencere
Modeller: WCNN (pencereyi dizi olarak okur; W 14/30 ayar butcesinde),
LGBM ve XGB (ayni sutunlari duz tablo olarak). Ayar butcesi ve rejimler
Asama 2 ile ayni (src/ablation.py). Karsilastirma: Asama 2'deki el yapimi
pencere ozellikli G3/G5 agac modelleri.

Calistirma: python -m experiments.e22_weather_window_cnn [MODEL ...]
Ciktilar: results/e20_feature_ablation/oof/ (ayni klasor, W* gruplari)
"""

import sys
import time

from src.ablation import GROUPS_W, REGIMES, build_dataset, run
from src.config import RESULTS_DIR

OUT = RESULTS_DIR / "e20_feature_ablation"


def main(models):
    df = build_dataset()
    for model in models:
        for regime in REGIMES:
            for group in GROUPS_W:
                tag = f"{model}__{regime}__{group}"
                f = OUT / "oof" / f"{tag}.csv"
                lock = f.with_suffix(".lock")
                if f.exists() or lock.exists():
                    continue
                lock.touch()
                t = time.time()
                oof, chosen = run(df, group, model, regime)
                oof.to_csv(f, index=False)
                chosen.to_csv(OUT / "secilen_ayarlar" / f"{tag}.csv", index=False)
                lock.unlink()
                print(f"{tag:45s} {time.time() - t:6.0f} sn", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["LGBM", "XGB", "WCNN"])
