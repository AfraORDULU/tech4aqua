"""
Deney 19 - Asama 1: yazarlarin boru hattini ayni veride yeniden uretmek ve
bizim boru hattimizla adim adim karsilastirmak.

Yazar betikleri (data/raw/02_Scripts) ayrica olduğu gibi calistirildi;
ciktilari results/e19_reproduce_authors/authors_*.txt dosyalarindadir.
Bu betik, yazarlarin LightGBM ayarini (100 agac, lr 0.05, scale_pos_weight,
esik 0.30) sabit tutup farklari tek tek ekler:

  V0  Yazar verisi + yazar etiketi (84 pozitif) + yazar CV'si (tek bolme, seed 42)
  V1  + duzeltilmis etiket (82 pozitif)
  V2  + bizim protokol: ZAPE gruplu, ayni belediye-gun arindirmali, 3 tohum
  V3  + yalnizca numune aninda bilinen bilgiler: ayni laboratuvar raporunda
        gelen fizikokimyasal panel (pH, iletkenlik, metaller vb.) cikarilir;
        eksik klorda bozunma orani 0 yerine eksik birakilir
  V4  + bolge bellegi laboratuvar gecikmesiyle (yalnizca sonucu gelmis
        numuneler; HIST_*) yazar bellegi yerine

Metrikler: ROC-AUC, PR-AUC, F1, Recall (esik 0.30, yazarlardaki gibi).
Calistirma: python -m experiments.e19_reproduce_authors
"""

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.impute import SimpleImputer
from sklearn.metrics import (average_precision_score, f1_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

from src.config import RESULTS_DIR
from src.data import CHLORINE, load_dataset
from src.history import HISTORY_FEATURES, add_history_features
from src.validation import grouped_splits

OUT = RESULTS_DIR / "e19_reproduce_authors"
RAW_FEATURES = "data/raw/01_Data/Base_Tech4Aqua_Features_Avancadas.csv"

LEAK = ['Bactérias coliformes', 'Escherichia coli (E. coli)', 'Enterococos',
        'Clostridium perfringens', 'Número de colónias a 22 ºC',
        'Número de colónias a 37 ºC', 'Target_Coliformes', 'Alvo_Coliformes',
        'Y_BIN', 'DATA AMOSTRAGEM', 'FREGUESIA', 'ZAPE NOME', 'PA NOME',
        'PA CODE', 'ZAPE CODE', 'ZAPE EGCODE', 'FICHEIRO FONTE', 'LAB NOME']
AUTHOR_MEMORY = ['FALHA_MICROBIO_PREV', 'TAXA_HISTORICA_FALHAS_ZAPE',
                 'STREAK_FALHAS_PREVIAS', 'DECAIMENTO_MICROBIO_PREV',
                 'CLORO_RESIDUAL_PREV', 'TURVACAO_PREV']
# Numune aninda bilinen / turetilen sutunlar (V3'te tutulanlar)
KNOWN_AT_SAMPLING = [
    CHLORINE, 'TEMP MÁX (ºC)', 'PRECIPITAÇÃO (mm)', 'UMIDADE MÉDIA (%)',
    'ZAPE VOLUME', 'ZAPE POPULACAO', 'Proxy_Tempo_Retencao',
    'DELTA_DIAS_ZAPE', 'LOG_DELTA_DIAS', *AUTHOR_MEMORY,
    'PRECIP_LAG1_REGIONAL', 'PRECIP_DIFF_REGIONAL', 'TEMP_LAG1_REGIONAL',
    'TEMP_DIFF_REGIONAL', 'PRECIP_EWMA_REGIONAL', 'TEMP_EWMA_REGIONAL',
    'FLAG_CLORO_CRITICO', 'FLAG_CLORO_NULO', 'FLAG_CALOR_EXTREMO',
    'FLAG_RUNOFF_RISCO', 'INDICE_ESTRESSE_CONJUNTO',
    'DEGRADACAO_TERMICA_CLORO', 'MES', 'SIN_MES', 'COS_MES', 'FLAG_VERAO']
SEEDS = (0, 1, 2)
THR = 0.30


def lgbm(y_train):
    sp = (len(y_train) - y_train.sum()) / y_train.sum()
    return lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05,
                              scale_pos_weight=sp, random_state=42,
                              verbose=-1)


def run(X, y, splits):
    """Kat bazinda metrikler (yazarlar gibi) + birlestirilmis test-disi."""
    folds, oof = [], []
    for rep, tr, te in splits:
        imp = SimpleImputer(strategy="median", keep_empty_features=True)
        Xtr = imp.fit_transform(X.iloc[tr])
        Xte = imp.transform(X.iloc[te])
        p = lgbm(y[tr]).fit(Xtr, y[tr]).predict_proba(Xte)[:, 1]
        pred = (p >= THR).astype(int)
        folds.append({"rep": rep, "ROC_AUC": roc_auc_score(y[te], p),
                      "PR_AUC": average_precision_score(y[te], p),
                      "F1": f1_score(y[te], pred),
                      "Recall": recall_score(y[te], pred)})
        oof.append(pd.DataFrame({"rep": rep, "row": te, "prob": p}))
    f = pd.DataFrame(folds)
    o = pd.concat(oof)
    pooled = []
    for rep, g in o.groupby("rep"):
        pred = (g["prob"].values >= THR).astype(int)
        yy = y[g["row"].values]
        pooled.append({"ROC_AUC": roc_auc_score(yy, g["prob"]),
                       "PR_AUC": average_precision_score(yy, g["prob"]),
                       "F1": f1_score(yy, pred),
                       "Recall": recall_score(yy, pred)})
    pooled = pd.DataFrame(pooled).mean()
    out = {f"kat_ort_{k}": f[k].mean() for k in ["ROC_AUC", "PR_AUC", "F1",
                                                   "Recall"]}
    out.update({f"birlesik_{k}": v for k, v in pooled.items()})
    out["kat_sd_ROC_AUC"] = f["ROC_AUC"].std()
    out["kat_sd_PR_AUC"] = f["PR_AUC"].std()
    return out


def author_splits(X, y, groups, mode):
    if mode == "stratified":
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        return [(0, tr, te) for tr, te in cv.split(X, y)]
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    return [(0, tr, te) for tr, te in cv.split(X, y, groups)]


def our_splits(df, mode):
    out = []
    for s in SEEDS:
        if mode == "stratified":
            cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=s)
            out += [(s, tr, te) for tr, te in cv.split(df, df["y"])]
        else:
            out += [(s, tr, te) for tr, te in grouped_splits(df, 5, s, True)]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = add_history_features(load_dataset())
    raw = pd.read_csv(RAW_FEATURES)
    raw = raw[raw["Target_Coliformes"].notnull()].reset_index(drop=True)
    # Satir eslesmesi: ayni sira ve ayni (ZAPE, tarih)
    assert (raw["ZAPE NOME"].values == df["zape"].values).all()
    assert (pd.to_datetime(raw["DATA AMOSTRAGEM"]).values
            == pd.to_datetime(df["date"]).values).all()
    y_author = raw["Target_Coliformes"].astype(int).values
    y_ours = df["y"].values
    groups = df["zape"].values
    print(f"Yazar etiketi: {y_author.sum()} pozitif | duzeltilmis: "
          f"{y_ours.sum()} | farkli satir: {(y_author != y_ours).sum()}")

    all_cols = [c for c in raw.columns if c not in LEAK and
                raw[c].dtype in [np.float64, np.int64, float, int]]
    X_all = raw[all_cols]
    X_known = raw[KNOWN_AT_SAMPLING].copy()
    # Eksik klorda oran 0 kabulu yerine eksik birakilir
    X_known["DEGRADACAO_TERMICA_CLORO"] = (
        raw["TEMP MÁX (ºC)"] / (raw[CHLORINE] + 0.10))
    X_hist = X_known.drop(columns=AUTHOR_MEMORY).join(df[HISTORY_FEATURES])

    rows = []
    for mode in ("stratified", "grouped"):
        cfg = [
            ("V0 yazar verisi, etiketi ve CV'si", X_all, y_author,
             author_splits(X_all, y_author, groups, mode)),
            ("V1 + duzeltilmis etiket", X_all, y_ours,
             author_splits(X_all, y_ours, groups, mode)),
            ("V2 + bizim protokol (3 tohum, arindirma)", X_all, y_ours,
             our_splits(df, mode)),
            ("V3 + yalniz numune aninda bilinen ozellikler", X_known, y_ours,
             our_splits(df, mode)),
            ("V4 + laboratuvar gecikmeli bolge bellegi", X_hist, y_ours,
             our_splits(df, mode)),
        ]
        for name, X, y, sp in cfg:
            r = run(X, y, sp)
            rows.append({"rejim": mode, "adim": name, "n_ozellik": X.shape[1],
                         **r})
            print(f"{mode:10s} {name:48s} ROC={r['kat_ort_ROC_AUC']:.3f} "
                  f"PR={r['kat_ort_PR_AUC']:.3f} F1={r['kat_ort_F1']:.3f} "
                  f"Rec={r['kat_ort_Recall']:.3f}")
    pd.DataFrame(rows).round(4).to_csv(OUT / "adim_adim.csv", index=False)

    # Eksiklik orüntüsü: eksik klor ve bozunma orani
    miss = raw[CHLORINE].isna()
    pd.DataFrame([{
        "eksik_klor_n": int(miss.sum()),
        "eksik_klor_pozitif": int(y_ours[miss].sum()),
        "eksik_klor_pozitif_orani": y_ours[miss].mean(),
        "dolu_klor_pozitif_orani": y_ours[~miss].mean(),
        "eksik_klorda_yazar_PHI_medyan": raw.loc[miss,
                                                 "DEGRADACAO_TERMICA_CLORO"
                                                 ].median(),
        "dolu_klorda_yazar_PHI_medyan": raw.loc[~miss,
                                                "DEGRADACAO_TERMICA_CLORO"
                                                ].median(),
    }]).round(4).to_csv(OUT / "eksik_klor.csv", index=False)
    print(f"Kaydedildi: {OUT}")


if __name__ == "__main__":
    main()
