"""
Son asama deneyleri (danisman istekleri, Aralik 2026). Ayrintilar src/final.py.

  bellek : 4 ozellik seti (TABAN, +KALITE, +DAVRANIS, +KALITE+DAVRANIS) x
           LR, LightGBM, XGBoost, TabPFN (+ yalniz klor) x 3 rejim
           (tabakali, zape_gruplu, ileri_zincir). ZAPE gruplu rejimde ayni
           model, test bolgesinin bellegi silinerek de tahmin yapar
           (soguk baslangic).
  tur    : ayni dis katlar icinde egitim yalniz rutin veya yalniz sorusturma
           numuneleriyle; test butun numunelerde yapilir, ozette rutin ve
           sorusturma olarak ayrilir (tumuyle egitim = bellek deneyi).
  olay   : tabakali 5 kat, ayni olaydaki numuneler (ayni ZAPE'de aralari
           7 / 14 / 30 gunden kisa ardisik numuneler) ayni katta.
  kal    : Platt ve izotonik kalibre LightGBM ve XGBoost, butun bellek.

Calistirma (paralel surecler icin kilit dosyalari kullanilir):
  TABPFN_MODEL_PATH=... python -m experiments.f_son_asama TABPFN
  python -m experiments.f_son_asama KLOR LR LGBM XGB LGBM_SIG LGBM_ISO XGB_SIG XGB_ISO
Ciktilar: results/f_son_asama/oof/<deney>__<model>__<rejim>__<set>__<egitim>.csv
"""

import sys
import time

from src.config import RESULTS_DIR
from src.final import FEATURE_SETS, build_final_dataset, run

OUT = RESULTS_DIR / "f_son_asama"
REGIMES = ("zape_gruplu", "tabakali", "ileri_zincir")
FULL = "TABAN+KALITE+DAVRANIS"


def jobs():
    J = []
    # bellek
    for regime in REGIMES:
        J.append(("bellek", "KLOR", regime, "TABAN", "tum"))
        for s in FEATURE_SETS:
            for m in ("LR", "LGBM", "XGB", "TABPFN"):
                J.append(("bellek", m, regime, s, "tum"))
    # numune turu
    for train in ("rutin", "sorusturma"):
        for regime in ("zape_gruplu", "ileri_zincir"):
            J.append(("tur", "KLOR", regime, "TABAN", train))
            for s in ("TABAN", FULL):
                for m in ("LR", "LGBM", "XGB", "TABPFN"):
                    if m == "TABPFN" and s != FULL:
                        continue
                    J.append(("tur", m, regime, s, train))
    # olay gruplama
    for w in (7, 14, 30):
        regime = f"olay_{w}"
        J.append(("olay", "KLOR", regime, "TABAN", "tum"))
        for s in ("TABAN", FULL):
            for m in ("LR", "LGBM", "XGB", "TABPFN"):
                if m == "TABPFN" and s != FULL:
                    continue
                J.append(("olay", m, regime, s, "tum"))
    # kalibre agaclar
    for regime in REGIMES:
        for m in ("LGBM_SIG", "LGBM_ISO", "XGB_SIG", "XGB_ISO", "LR_SIG", "LR_ISO"):
            J.append(("kal", m, regime, FULL, "tum"))
    return J


def main(models):
    (OUT / "oof").mkdir(parents=True, exist_ok=True)
    df = build_final_dataset()
    df.to_csv(OUT / "veri_seti_son.csv", index_label="row")
    inv = df["is_investigation"].values.astype(bool)
    for exp, m, regime, s, train in jobs():
        if m not in models:
            continue
        tag = f"{exp}__{m}__{regime}__{s}__{train}"
        f = OUT / "oof" / f"{tag}.csv"
        lock = f.with_suffix(".lock")
        if f.exists() or lock.exists():
            continue
        lock.touch()
        t = time.time()
        mask = None if train == "tum" else (~inv if train == "rutin" else inv)
        oof = run(df, FEATURE_SETS[s], m, regime, train_mask=mask,
                  cold_test=(exp == "bellek" and regime == "zape_gruplu"))
        oof.to_csv(f, index=False)
        lock.unlink()
        print(f"{tag:70s} {time.time() - t:6.0f} sn", flush=True)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
