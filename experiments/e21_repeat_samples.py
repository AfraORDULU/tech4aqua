"""
Deney 21 - Tekrar numune etkisi.

1) Ayni ZAPE'de ardisik numuneler arasindaki gun farki dagilimi (rutin /
   sorusturma, uygun / uygunsuz).
2) Uygunsuz bir numuneden sonra kisa surede alinan numunelerin uygunsuzluk
   orani.
3) Tabakali CV'de tekrar numune etkisi: test numunesiyle ayni ZAPE'de
   +-14 / +-30 gun icinde alinmis numuneler egitimden cikarilinca (tampon)
   LightGBM ve LR basarimi ne kadar dusuyor? (G1 ve G5 ozellikleri)

Calistirma: python -m experiments.e21_repeat_samples
Ciktilar: results/e21_repeat_samples/
"""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from src.ablation import GROUPS, build_dataset, candidate_configs, make
from src.config import RESULTS_DIR

OUT = RESULTS_DIR / "e21_repeat_samples"


def gap_table(df):
    d = df.sort_values(["zape", "date"]).copy()
    d["gun_farki"] = d.groupby("zape")["date"].diff().dt.days
    d["onceki_y"] = d.groupby("zape")["y"].shift(1)
    d["tur"] = np.where(d["is_investigation"], "sorusturma", "rutin")
    rows = []
    for name, g in [("tum", d), ("rutin", d[d.tur == "rutin"]),
                    ("sorusturma", d[d.tur == "sorusturma"]),
                    ("uygunsuz", d[d.y == 1]), ("uygun", d[d.y == 0])]:
        gf = g["gun_farki"].dropna()
        rows.append({"alt_kume": name, "n_onceki_var": len(gf),
                     "ilk_numune_n": int(g["gun_farki"].isna().sum()),
                     "medyan_gun": gf.median(),
                     "q25": gf.quantile(.25), "q75": gf.quantile(.75),
                     "<=7_gun_%": (gf <= 7).mean() * 100,
                     "<=14_gun_%": (gf <= 14).mean() * 100,
                     "<=30_gun_%": (gf <= 30).mean() * 100})
    cond = []
    for w in (7, 14, 30, 90):
        for prev in (1, 0):
            m = (d["gun_farki"] <= w) & (d["onceki_y"] == prev)
            cond.append({"pencere_gun": w, "onceki_sonuc": prev,
                         "n": int(m.sum()),
                         "uygunsuzluk_orani": d.loc[m, "y"].mean()})
    m = d["gun_farki"] > 90
    cond.append({"pencere_gun": ">90", "onceki_sonuc": "herhangi",
                 "n": int(m.sum()), "uygunsuzluk_orani": d.loc[m, "y"].mean()})
    return pd.DataFrame(rows), pd.DataFrame(cond), d


def buffered_cv(df, group, model, buffer_days, seeds=(0, 1, 2)):
    X = df[GROUPS[group]].to_numpy(float)
    y = df["y"].values
    z, t = df["zape"].values, df["date"].values.astype("datetime64[D]")
    cfg = candidate_configs(model)[1 if model == "LR" else 0]
    out = []
    removed = []
    for s in seeds:
        oof = np.full(len(df), np.nan)
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=s).split(X, y):
            if buffer_days:
                bad = np.zeros(len(tr), bool)
                for zz in np.unique(z[te]):
                    te_t = t[te][z[te] == zz]
                    m = z[tr] == zz
                    if m.any():
                        dt = np.abs(t[tr][m][:, None] - te_t[None, :]).astype(int)
                        bad[np.where(m)[0]] = (dt <= buffer_days).any(1)
                removed.append(bad.mean())
                tr = tr[~bad]
            oof[te] = make(model, cfg, s, y[tr]).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        out.append((roc_auc_score(y, oof), average_precision_score(y, oof)))
    a = np.array(out).mean(0)
    return {"grup": group, "model": model, "tampon_gun": buffer_days,
            "ROC_AUC": a[0], "PR_AUC": a[1],
            "egitimden_cikan_%": np.mean(removed) * 100 if removed else 0.0}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = build_dataset()
    gaps, cond, d = gap_table(df)
    gaps.round(2).to_csv(OUT / "gun_farki_dagilimi.csv", index=False)
    cond.round(3).to_csv(OUT / "onceki_sonuca_gore.csv", index=False)
    d[["zape", "date", "y", "tur", "gun_farki"]].to_csv(OUT / "gun_farklari.csv",
                                                       index=False)
    print(gaps.round(1).to_string(index=False))
    print(cond.round(3).to_string(index=False))
    rows = []
    for group in ("G1_temel5", "G5_bolge_bellegi"):
        for model in ("LR", "LGBM"):
            for b in (0, 14, 30):
                r = buffered_cv(df, group, model, b)
                rows.append(r)
                print(r)
    pd.DataFrame(rows).round(4).to_csv(OUT / "tampon_cv.csv", index=False)


if __name__ == "__main__":
    main()
