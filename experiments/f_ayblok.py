"""Duyarlilik: takvim-ay bloklu dogrulama (ayni ay-yil icindeki TUM numuneler,
hangi bolgeden olursa olsun, ya hep egitimde ya hep testte). Amac: yakin
tarihli soruşturma kampanyalarinin ortak hava 'parmak izi' ile ezberlenip
ezberlenmedigini gormek. Ic dogrulama da ay bloklu. ZAPE gruplu sonuclarla
karsilastirilir.
Cikti: results/f_son_asama/oof/ayblok__{model}__ay_blok__{set}__tum.csv,
       results/f_son_asama/ozet/duyarlilik_ay_blok.csv"""
import os
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
import src.final as F
from experiments import f_ozet as Z

OUT = "results/f_son_asama/"
_orig_outer, _orig_inner = F.outer_splits, F.inner_folds


def _blocks(df):
    return (df["date"].dt.year * 12 + df["date"].dt.month).values


def outer(df, regime, seed):
    if regime != "ay_blok":
        return _orig_outer(df, regime, seed)
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
    return [(f"s{seed}k{k}", tr, te) for k, (tr, te) in
            enumerate(cv.split(df, df["y"].values, _blocks(df)))]


def inner(df, regime, tr, seed):
    if regime != "ay_blok":
        return _orig_inner(df, regime, tr, seed)
    cv = StratifiedGroupKFold(3, shuffle=True, random_state=seed + 100)
    y = df["y"].values
    return [(tr[a], tr[b]) for a, b in cv.split(tr, y[tr], _blocks(df)[tr])]


F.outer_splits, F.inner_folds = outer, inner


def main():
    df = F.build_final_dataset()
    y = df["y"].values
    inv = df["is_investigation"].values.astype(bool)
    rows = []
    for fs in ("TABAN", "TABAN+KALITE+DAVRANIS"):
        for model in (["KLOR"] if fs == "TABAN" else []) + ["LR", "LGBM", "XGB"]:
            f = f"{OUT}oof/ayblok__{model}__ay_blok__{fs}__tum.csv"
            if os.path.exists(f):
                o = pd.read_csv(f)
            else:
                o = F.run(df, F.FEATURE_SETS[fs], model, "ay_blok")
                o.to_csv(f, index=False)
            a = o.groupby("row")["prob"].mean()
            b = pd.read_csv(f"{OUT}oof/bellek__{model}__zape_gruplu__{fs}__tum.csv")
            b = b.groupby("row")["prob"].mean()
            for sub, mask in (("tum", np.ones(len(df), bool)), ("rutin", ~inv),
                              ("sorusturma", inv)):
                r = a.index.values[mask[a.index.values]]
                rows.append(dict(set=fs, model=model, test=sub, n=len(r),
                                 uygunsuz=int(y[r].sum()),
                                 ay_blok_ROC=Z.roc_auc(y[r], a.loc[r].values),
                                 ay_blok_PR=Z.pr_auc(y[r], a.loc[r].values),
                                 zape_ROC=Z.roc_auc(y[r], b.loc[r].values),
                                 zape_PR=Z.pr_auc(y[r], b.loc[r].values)))
            print("bitti", fs, model, flush=True)
    out = pd.DataFrame(rows)
    print(out.round(3).to_string(index=False))
    out.to_csv(OUT + "ozet/duyarlilik_ay_blok.csv", index=False)


if __name__ == "__main__":
    main()
