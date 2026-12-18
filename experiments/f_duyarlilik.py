"""Duyarlilik: yalnizca numune aninda KESIN bilinen bilgilerle (KATI set).

TABAN setinden cikarilanlar ve nedenleri:
  * TEMP MAX, PRECIPITACAO, UMIDADE (numune gunu): gun sonu degerleridir,
    sabah alinan numunede tam bilinmez.
  * PHI_TERMAL_KLOR: numune gunu TEMP MAX'i kullanir.
  * DEMANDA_CLORO_PROXY = Turbidite / (klor + 0.05): bulaniklik laboratuvar
    panelinden gelir; ayrica yalniz 132 rutin numunede dolu, hic bir
    sorusturma numunesinde dolu degil (eksiklik deseni numune turunu ele verir).
  * FLAG_CLORO_NULO: tum satirlarda 0 (bilgi tasimaz).
Kalanlar: serbest klor (sahada olculur), ay, klor<0.2 bayragi, D-1 ve oncesi
gunluk hava (Open-Meteo) ozellikleri.

Cikti: results/f_son_asama/oof/duy__{model}__zape_gruplu__{set}__tum.csv
       results/f_son_asama/ozet/duyarlilik_kati.csv
Calistirma: python3 -m experiments.f_duyarlilik
"""
import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from lightgbm import LGBMClassifier

import src.final as F
from experiments import f_ozet as Z

OUT = "results/f_son_asama/"
KATI = ["Desinfetante residual", "MES", "FLAG_CLORO_CRITICO", "RAIN_3D", "RAIN_7D",
        "RAIN_14D", "WET_DAYS_7D", "DAYS_SINCE_RAIN", "TMEAN_7D", "RAIN_EWMA", "TMAX_EWMA"]
SETS = {"KATI": KATI,
        "KATI+KALITE+DAVRANIS": KATI + F.FEATURE_SETS["TABAN+KALITE+DAVRANIS"][17:]}


def main():
    df = F.build_final_dataset()
    assert F.FEATURE_SETS["TABAN+KALITE+DAVRANIS"][17] == "HIST_POS_RATE"
    y, z = df["y"].values, df["zape"].values
    inv = df["is_investigation"].values.astype(bool)
    res = {}
    for name, feats in SETS.items():
        for model in ("LR", "LGBM", "XGB"):
            f = f"{OUT}oof/duy__{model}__zape_gruplu__{name}__tum.csv"
            if os.path.exists(f):
                o = pd.read_csv(f)
            else:
                o = F.run(df, feats, model, "zape_gruplu")
                o.to_csv(f, index=False)
                print("bitti", name, model, flush=True)
            res[(name, model)] = o.groupby("row")["prob"].mean()
    # karsilastirma: ayni model, TABAN tabanli esdegeriyle
    rows = []
    for name, ref in (("KATI", "TABAN"), ("KATI+KALITE+DAVRANIS", "TABAN+KALITE+DAVRANIS")):
        for model in ("LR", "LGBM", "XGB"):
            a = res[(name, model)]
            b = pd.read_csv(f"{OUT}oof/bellek__{model}__zape_gruplu__{ref}__tum.csv")
            b = b.groupby("row")["prob"].mean()
            for sub, mask in (("tum", None), ("rutin", ~inv), ("sorusturma", inv)):
                r = a.index.values if mask is None else a.index.values[mask[a.index.values]]
                rows.append(dict(set=name, referans=ref, model=model, test=sub, n=len(r),
                                 uygunsuz=int(y[r].sum()),
                                 ROC_AUC=Z.roc_auc(y[r], a.loc[r].values),
                                 PR_AUC=Z.pr_auc(y[r], a.loc[r].values),
                                 ref_ROC_AUC=Z.roc_auc(y[r], b.loc[r].values),
                                 ref_PR_AUC=Z.pr_auc(y[r], b.loc[r].values)))
    out = pd.DataFrame(rows)
    # vekil testi: KATI setler numune turunu ne kadar ele veriyor?
    splits = [(tr, te) for _, tr, te in F.outer_splits(df, "zape_gruplu", 0)]
    vek = []
    for name, feats in SETS.items():
        p = np.full(len(df), np.nan)
        for tr, te in splits:
            m = LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=15,
                               min_child_samples=10, verbose=-1, random_state=0)
            m.fit(df.iloc[tr][feats], inv[tr])
            p[te] = m.predict_proba(df.iloc[te][feats])[:, 1]
        vek.append(dict(set=name, tur_tahmini_ROC_AUC=roc_auc_score(inv, p),
                        tur_tahmini_PR_AUC=average_precision_score(inv, p)))
    vek = pd.DataFrame(vek)
    print(out.round(3).to_string(index=False))
    print(vek.round(3).to_string(index=False))
    out.to_csv(OUT + "ozet/duyarlilik_kati.csv", index=False)
    vek.to_csv(OUT + "ozet/duyarlilik_kati_vekil.csv", index=False)


if __name__ == "__main__":
    main()
