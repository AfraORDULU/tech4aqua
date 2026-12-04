"""
Deney 23 - Asama 3: karar odakli degerlendirme ve aciklanabilirlik.

  kalibrasyon : test-disi olasiliklarla guvenilirlik egrisi (10 esit dolu
                kutu), ECE, Brier; her rejim icin secili modeller.
  uyari       : sabit uyari butcesi (en riskli %5 / %10 / %20) icinde
                yakalanan uygunsuz numune orani; egitimsiz klor siralamasi
                taban cizgisi.
  onem        : (a) LightGBM TreeSHAP (G5, tum veri; yazarlarin 03 betigi
                gibi tum veriyle) ortalama |SHAP|; (b) ZAPE gruplu katlarda
                test katinda permutasyon onemi (PR-AUC dususu, 5 tekrar) -
                LightGBM, LR, TabPFN (G5). Yazarlarin SHAP sirasiyla
                karsilastirilir.

Calistirma: python -m experiments.e23_decision_explain [kalibrasyon|uyari|onem]
Ciktilar: results/e23_decision_explain/
"""

import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss

from src.ablation import (GROUPS, build_dataset, candidate_configs, make)
from src.config import RESULTS_DIR
from src.data import CHLORINE
from src.validation import grouped_splits

ABL = RESULTS_DIR / "e20_feature_ablation"
OUT = RESULTS_DIR / "e23_decision_explain"
SELECTED = [("LR", "G5_bolge_bellegi"), ("LGBM", "G5_bolge_bellegi"),
            ("XGB", "G5_bolge_bellegi"), ("TABPFN", "G5_bolge_bellegi"),
            ("CNN1D", "G5_bolge_bellegi"), ("GRU", "G5_bolge_bellegi"),
            ("WCNN", "W5_pencere_bellek"),
            ("LGBM", "G1_temel5"), ("TABPFN", "G1_temel5")]
REGIMES = ("tabakali", "zape_gruplu", "ileri_zincir")
BUDGETS = (0.05, 0.10, 0.20)


def load_prob(model, regime, group):
    f = ABL / "oof" / f"{model}__{regime}__{group}.csv"
    if not f.exists():
        return None
    return pd.read_csv(f).groupby("row")["prob"].mean()


def ece(y, p, bins=10):
    q = np.quantile(p, np.linspace(0, 1, bins + 1))
    idx = np.clip(np.searchsorted(q, p, side="right") - 1, 0, bins - 1)
    e, rows = 0.0, []
    for b in range(bins):
        m = idx == b
        if m.any():
            e += m.mean() * abs(p[m].mean() - y[m].mean())
            rows.append((b, m.sum(), p[m].mean(), y[m].mean()))
    return e, rows


def calibration(df):
    y = df["y"].values
    res, curves = [], []
    for regime in REGIMES:
        for model, group in SELECTED:
            p = load_prob(model, regime, group)
            if p is None:
                continue
            yy, pp = y[p.index.values], p.values
            e, rows = ece(yy, pp)
            res.append({"rejim": regime, "model": model, "grup": group,
                        "ECE": e, "Brier": brier_score_loss(yy, pp),
                        "ort_tahmin": pp.mean(), "gercek_oran": yy.mean()})
            for b, n, mp, my in rows:
                curves.append({"rejim": regime, "model": model, "grup": group,
                               "kutu": b, "n": n, "ort_tahmin": mp,
                               "gozlenen_oran": my})
    pd.DataFrame(res).round(4).to_csv(OUT / "kalibrasyon.csv", index=False)
    pd.DataFrame(curves).round(4).to_csv(OUT / "guvenilirlik_egrisi.csv",
                                         index=False)
    print(pd.DataFrame(res).round(3).to_string(index=False))


def capture(y, score, frac):
    k = int(np.ceil(frac * len(y)))
    top = np.argsort(-score, kind="stable")[:k]
    return y[top].sum(), y.sum(), k


def alerts(df):
    y = df["y"].values
    cl = df[CHLORINE]
    chlorine = -cl.fillna(cl.median()).values
    routine = ~df["is_investigation"].values
    res = []
    for regime in REGIMES:
        ref = load_prob("LR", regime, "G1_temel5")
        rows = ref.index.values
        cands = [("Egitimsiz klor", None, chlorine[rows])]
        for model, group in SELECTED:
            p = load_prob(model, regime, group)
            if p is not None:
                cands.append((model, group, p.reindex(rows).values))
        for name, group, s in cands:
            for sub, mask in (("Tumu", np.ones(len(rows), bool)),
                              ("Rutin", routine[rows])):
                for frac in BUDGETS:
                    got, tot, k = capture(y[rows][mask], s[mask], frac)
                    res.append({"rejim": regime, "model": name, "grup": group,
                                "alt_kume": sub, "butce": frac, "uyari": k,
                                "yakalanan": int(got), "toplam_uygunsuz": int(tot),
                                "yakalama_orani": got / tot if tot else np.nan})
    out = pd.DataFrame(res)
    out.round(4).to_csv(OUT / "uyari_butcesi.csv", index=False)
    print(out[(out.butce == 0.20)].round(3).to_string(index=False))


def importance(df):
    import shap
    feats = GROUPS["G5_bolge_bellegi"]
    X = df[feats].to_numpy(float)
    y = df["y"].values
    # (a) TreeSHAP, tum veri (yazar 03 betigiyle ayni kurulum)
    m = make("LGBM", candidate_configs("LGBM")[0], 0, y).fit(X, y)
    sv = shap.TreeExplainer(m).shap_values(X)
    sv = sv[1] if isinstance(sv, list) else sv
    shap_imp = pd.Series(np.abs(sv).mean(0), index=feats)
    # (b) permutasyon onemi, ZAPE gruplu test katlarinda
    rng = np.random.default_rng(0)
    perm = {}
    for model in ("LGBM", "LR", "TABPFN"):
        if model == "TABPFN" and not os.environ.get("TABPFN_MODEL_PATH"):
            continue
        cfg = candidate_configs(model)[1 if model == "LR" else 0]
        drops = np.zeros(len(feats))
        for tr, te in grouped_splits(df, 5, 0, True):
            mdl = make(model, cfg, 0, y[tr]).fit(X[tr], y[tr])
            base = average_precision_score(y[te], mdl.predict_proba(X[te])[:, 1])
            for j in range(len(feats)):
                d = []
                for _ in range(5 if model != "TABPFN" else 3):
                    Xp = X[te].copy()
                    Xp[:, j] = rng.permutation(Xp[:, j])
                    d.append(base - average_precision_score(
                        y[te], mdl.predict_proba(Xp)[:, 1]))
                drops[j] += np.mean(d) / 5
        perm[model] = drops
        print(model, "bitti", flush=True)
    imp = pd.DataFrame({"LGBM_ort_abs_SHAP": shap_imp,
                        **{f"{k}_perm_PR_dusus": v for k, v in perm.items()}},
                       index=feats)
    imp["SHAP_sira"] = imp["LGBM_ort_abs_SHAP"].rank(ascending=False)
    for k in perm:
        imp[f"{k}_perm_sira"] = imp[f"{k}_perm_PR_dusus"].rank(ascending=False)
    imp.sort_values("SHAP_sira").round(4).to_csv(OUT / "ozellik_onemi.csv")
    print(imp.sort_values("SHAP_sira").round(3).to_string())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    df = build_dataset()
    for what in (sys.argv[1:] or ["kalibrasyon", "uyari", "onem"]):
        {"kalibrasyon": calibration, "uyari": alerts,
         "onem": importance}[what](df)
