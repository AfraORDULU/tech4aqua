"""
Deney 20 ozeti: her (rejim, grup, model) icin ROC-AUC, PR-AUC, F1, Recall,
Precision, Brier (tekrarlarin ortalamasi) + ZAPE duzeyinde bootstrap %95 GA.
Artimli kazanc: her grup bir oncekiyle eslestirilmis bootstrap ile
karsilastirilir. Taban cizgisi: pozitif orani (PR-AUC icin rastgele duzey).

Calistirma: python -m experiments.e20_summarize
Ciktilar: results/e20_feature_ablation/ozet.csv, artimli_kazanc.csv,
          model_vs_agac.csv
"""

import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, brier_score_loss,
                             f1_score, precision_score, recall_score,
                             roc_auc_score)

from src.ablation import GROUPS, GROUPS_W, MODELS, REGIMES

ALL_GROUPS = list(GROUPS) + list(GROUPS_W)
ALL_MODELS = list(MODELS) + ["GRU", "WCNN"]
from src.config import RESULTS_DIR
from src.evaluation import zape_bootstrap

OUT = RESULTS_DIR / "e20_feature_ablation"


def metrics(y, p, thr):
    pred = (p >= thr).astype(int)
    return {"ROC_AUC": roc_auc_score(y, p),
            "PR_AUC": average_precision_score(y, p),
            "F1": f1_score(y, pred, zero_division=0),
            "Recall": recall_score(y, pred, zero_division=0),
            "Precision": precision_score(y, pred, zero_division=0),
            "Brier": brier_score_loss(y, p)}


def main():
    rows_df = pd.read_csv(OUT / "satirlar.csv", index_col="row")
    y_all = rows_df["y"].values
    routine = ~rows_df["is_investigation"].values
    res, probs = [], {}
    for regime in REGIMES:
        for group in ALL_GROUPS:
            for model in ALL_MODELS:
                f = OUT / "oof" / f"{model}__{regime}__{group}.csv"
                if not f.exists():
                    continue
                oof = pd.read_csv(f)
                per = []
                for seed, g in oof.groupby("seed"):
                    yy = y_all[g["row"].values]
                    m = metrics(yy, g["prob"].values, g["thr"].values)
                    r = routine[g["row"].values]
                    m["Rutin_ROC_AUC"] = roc_auc_score(yy[r], g["prob"].values[r])
                    m["Rutin_PR_AUC"] = average_precision_score(
                        yy[r], g["prob"].values[r])
                    per.append(m)
                per = pd.DataFrame(per).mean()
                mp = oof.groupby("row")["prob"].mean()
                probs[(regime, group, model)] = mp
                rows = mp.index.values
                ci = {}
                for met in ("ROC_AUC", "PR_AUC"):
                    b = zape_bootstrap(rows_df, rows, mp.values, metric=met)
                    ci[f"{met}_lo"], ci[f"{met}_hi"] = b["ci_low"], b["ci_high"]
                res.append({"rejim": regime, "grup": group, "model": model,
                            "n_test": len(rows),
                            "pozitif_orani": y_all[rows].mean(),
                            **per.to_dict(), **ci})
    ozet = pd.DataFrame(res)
    ozet.round(4).to_csv(OUT / "ozet.csv", index=False)

    # Artimli kazanc: G(k) - G(k-1), ayni model ve rejim
    gl = list(GROUPS)
    inc = []
    for (regime, group, model), p in probs.items():
        if group not in gl:
            continue
        k = gl.index(group)
        if k == 0 or (regime, gl[k - 1], model) not in probs:
            continue
        q = probs[(regime, gl[k - 1], model)].reindex(p.index).values
        for met in ("ROC_AUC", "PR_AUC"):
            b = zape_bootstrap(rows_df, p.index.values, p.values, q, metric=met)
            inc.append({"rejim": regime, "model": model,
                        "eklenen": group, "metrik": met, **b})
    pd.DataFrame(inc).round(4).to_csv(OUT / "artimli_kazanc.csv", index=False)

    # Her model - LightGBM (ayni grup, ayni rejim)
    vs = []
    for (regime, group, model), p in probs.items():
        if model == "LGBM" or (regime, group, "LGBM") not in probs:
            continue
        q = probs[(regime, group, "LGBM")].reindex(p.index).values
        for met in ("ROC_AUC", "PR_AUC"):
            b = zape_bootstrap(rows_df, p.index.values, p.values, q, metric=met)
            vs.append({"rejim": regime, "grup": group,
                       "karsilastirma": f"{model} - LGBM", "metrik": met, **b})
    # Asama 3: hava penceresi CNN'i, el yapimi pencereli en iyi agaclarla
    for regime in REGIMES:
        for a, b in ((("WCNN", "W3_pencere"), ("LGBM", "G3_hava_pencere")),
                     (("WCNN", "W3_pencere"), ("XGB", "G3_hava_pencere")),
                     (("WCNN", "W5_pencere_bellek"), ("LGBM", "G5_bolge_bellegi")),
                     (("WCNN", "W5_pencere_bellek"), ("XGB", "G5_bolge_bellegi")),
                     (("TABPFN", "G5_bolge_bellegi"), ("XGB", "G5_bolge_bellegi")),
                     (("GRU", "G5_bolge_bellegi"), ("LGBM", "G5_bolge_bellegi")),
                     (("GRU", "G5_bolge_bellegi"), ("XGB", "G5_bolge_bellegi"))):
            pa, pb = probs.get((regime, a[1], a[0])), probs.get((regime, b[1], b[0]))
            if pa is None or pb is None:
                continue
            q = pb.reindex(pa.index).values
            for met in ("ROC_AUC", "PR_AUC"):
                bt = zape_bootstrap(rows_df, pa.index.values, pa.values, q,
                                    metric=met)
                vs.append({"rejim": regime, "grup": f"{a[1]} vs {b[1]}",
                           "karsilastirma": f"{a[0]} - {b[0]}", "metrik": met,
                           **bt})
    pd.DataFrame(vs).round(4).to_csv(OUT / "model_vs_agac.csv", index=False)

    pd.set_option("display.width", 220)
    print(ozet[["rejim", "grup", "model", "ROC_AUC", "PR_AUC", "F1", "Recall",
                "PR_AUC_lo", "PR_AUC_hi"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
