"""
Deney 20 - Asama 2: artimli ozellik ablasyonu (5 grup x 5 model x 3 rejim).

Ayrintilar src/ablation.py'de. Her model ayri surecte calistirilabilir:
  TABPFN_MODEL_PATH=... python -m experiments.e20_feature_ablation LR LGBM XGB
  TABPFN_MODEL_PATH=... python -m experiments.e20_feature_ablation TABPFN
Yarida kalirsa tamamlanmis (grup, model, rejim) kombinasyonlari atlanir.
Ciktilar: results/e20_feature_ablation/oof/*.csv, secilen_ayarlar/*.csv
Ozet ve bootstrap: python -m experiments.e20_summarize
"""

import os
import sys
import time

from src.ablation import GROUPS, MODELS, REGIMES, build_dataset, run
from src.config import RESULTS_DIR

OUT = RESULTS_DIR / "e20_feature_ablation"


def main(models):
    (OUT / "oof").mkdir(parents=True, exist_ok=True)
    (OUT / "secilen_ayarlar").mkdir(parents=True, exist_ok=True)
    df = build_dataset()
    df[["zape", "date", "municipality", "year", "y", "is_investigation"]
       ].to_csv(OUT / "satirlar.csv", index_label="row")
    for model in models:
        regimes = os.environ.get("ABL_REGIMES", ",".join(REGIMES)).split(",")
        for regime in regimes:
            for group in GROUPS:
                if model == "GRU" and group != "G5_bolge_bellegi":
                    continue
                tag = f"{model}__{regime}__{group}"
                f = OUT / "oof" / f"{tag}.csv"
                lock = f.with_suffix(".lock")
                own = os.environ.get("OWN_LOCKS") == model
                if f.exists() or (lock.exists() and not own):
                    continue
                lock.touch()
                t = time.time()
                oof, chosen = run(df, group, model, regime)
                oof.to_csv(f, index=False)
                chosen.to_csv(OUT / "secilen_ayarlar" / f"{tag}.csv",
                              index=False)
                lock.unlink()
                print(f"{tag:45s} {time.time() - t:6.0f} sn", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(MODELS) + ["GRU"])
