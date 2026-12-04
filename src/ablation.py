"""
Tech4Aqua - Asama 2: artimli ozellik ablasyonu altyapisi.

* Ozellik gruplari (artimli): G1 temel 5 -> G2 klor + bozunma oranlari ->
  G3 yagis/sicaklik pencereleri ve EWMA -> G4 hidrolik vekiller ->
  G5 bolge bellegi.
* Modeller: LR, LightGBM, XGBoost, TabPFN, 1D-CNN. Her modele AYNI ayar
  butcesi verilir: 4 aday ayar; ayar egitim verisi icindeki tek bir ic
  dogrulamada (3 katli ic CV) PR-AUC ile secilir, sonra tum egitim
  verisiyle yeniden egitilir. Ic CV dis rejimi taklit eder (tabakali /
  ZAPE gruplu + arindirma / son uc egitim yili ileri zincirleme).
* Rejimler: tabakali 5 kat (gozetim), ZAPE gruplu 5 kat + ayni belediye-gun
  arindirma (yeni yer), ileri zincirleme yillik test 2015-2025 (gelecek).
* F1 ve Recall icin esik, secilen ayarin ic dogrulama tahminlerinde F1'i
  en buyuten deger olarak secilir (test verisine bakilmaz).
* GRU: bolgenin son k bilinen numunesini (laboratuvar gecikmesiyle) dizi
  olarak okur; bugunku numune icin G5 statik ozelliklerini kullanir
  (src/sequence.py). Yalnizca G5 grubunda calistirilir.
"""

import os

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, precision_recall_curve
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.data import CHLORINE, load_dataset
from src.history import HISTORY_FEATURES, add_history_features
from src.validation import grouped_splits, purge_same_day
from src.weather import LAG_FEATURES, add_lag_features, load_daily_weather

BASE5 = [CHLORINE, "TEMP MÁX (ºC)", "PRECIPITAÇÃO (mm)", "UMIDADE MÉDIA (%)",
         "MES"]
KINETIC = ["PHI_TERMAL_KLOR", "DEMANDA_CLORO_PROXY", "FLAG_CLORO_CRITICO",
           "FLAG_CLORO_NULO"]
WEATHER_WIN = LAG_FEATURES + ["RAIN_EWMA", "TMAX_EWMA"]
HYDRAULIC = ["ZAPE VOLUME", "ZAPE POPULACAO", "Proxy_Tempo_Retencao"]
MEMORY = HISTORY_FEATURES + ["LOG_DELTA_DIAS"]

GROUPS = {
    "G1_temel5": BASE5,
    "G2_klor_bozunma": BASE5 + KINETIC,
    "G3_hava_pencere": BASE5 + KINETIC + WEATHER_WIN,
    "G4_hidrolik": BASE5 + KINETIC + WEATHER_WIN + HYDRAULIC,
    "G5_bolge_bellegi": BASE5 + KINETIC + WEATHER_WIN + HYDRAULIC + MEMORY,
}
MODELS = ("LR", "LGBM", "XGB", "TABPFN", "CNN1D")

# Asama 3: gunluk hava penceresi (D-30..D-1) ham seri olarak.
# Statik kisim + WIN_* sutunlari; WCNN pencereyi dizi olarak okur,
# agac modelleri ayni sutunlari duz tablo olarak gorur.
from src.weather_cnn import window_columns  # noqa: E402
STATIC_W3 = BASE5 + KINETIC
STATIC_W5 = BASE5 + KINETIC + HYDRAULIC + MEMORY
GROUPS_W = {
    "W3_pencere": STATIC_W3 + window_columns(),
    "W5_pencere_bellek": STATIC_W5 + window_columns(),
}
N_STATIC = {"W3_pencere": len(STATIC_W3), "W5_pencere_bellek": len(STATIC_W5)}
REGIMES = ("tabakali", "zape_gruplu", "ileri_zincir")
SEEDS = (0, 1)
FORWARD_YEARS = range(2015, 2026)


def add_daily_ewma(df):
    """Gunluk yagis ve en yuksek sicaklik EWMA'si (alfa 0.5), D-1'e kadar."""
    w = load_daily_weather()
    parts = []
    for town, g in w.groupby("municipality"):
        g = g.set_index("date").asfreq("D")
        f = pd.DataFrame({
            "RAIN_EWMA": g["rain"].shift(1).ewm(alpha=0.5).mean(),
            "TMAX_EWMA": g["tmax"].shift(1).ewm(alpha=0.5).mean()})
        f["municipality"] = town
        parts.append(f.reset_index())
    out = df.merge(pd.concat(parts), on=["municipality", "date"], how="left",
                   validate="many_to_one")
    assert len(out) == len(df)
    return out


def build_dataset():
    df = add_history_features(load_dataset())
    df = add_lag_features(df)
    df = add_daily_ewma(df)
    # Eksik klorda oran 0 kabul edilmez, eksik birakilir.
    df["PHI_TERMAL_KLOR"] = df["TEMP MÁX (ºC)"] / (df[CHLORINE] + 0.10)
    from src.weather_cnn import add_weather_window
    df = add_weather_window(df)
    return df.reset_index(drop=True)


# ------------------------------------------------------------------ modeller
def candidate_configs(name):
    if name == "LR":
        return [{"C": c} for c in (0.01, 0.1, 1.0, 10.0)]
    if name == "LGBM":
        return [{"num_leaves": nl, "min_child_samples": mc}
                for nl in (7, 15) for mc in (15, 30)]
    if name == "XGB":
        return [{"max_depth": d, "min_child_weight": w}
                for d in (2, 4) for w in (1, 5)]
    if name == "TABPFN":
        return [{"n_estimators": n, "softmax_temperature": t}
                for n in (2, 4) for t in (0.9, 0.75)]
    if name == "CNN1D":
        return [{"epochs": e, "weight_decay": wd}
                for e in (50, 150) for wd in (1e-3, 1e-2)]
    if name == "GRU":
        return [{"max_len": L, "epochs": e} for L in (4, 16) for e in (100, 200)]
    if name == "WCNN":
        return [{"window": w, "weight_decay": wd}
                for w in (14, 30) for wd in (1e-3, 1e-2)]
    raise ValueError(name)


def make(name, cfg, seed, y_train, n_static=None):
    pos = max(int(y_train.sum()), 1)
    spw = (len(y_train) - pos) / pos
    if name == "LR":
        return Pipeline([("imp", SimpleImputer(strategy="median",
                                               keep_empty_features=True)),
                         ("sc", StandardScaler()),
                         ("m", LogisticRegression(C=cfg["C"], max_iter=3000,
                                                  class_weight="balanced",
                                                  solver="liblinear"))])
    if name == "LGBM":
        from lightgbm import LGBMClassifier
        return LGBMClassifier(n_estimators=200, learning_rate=0.05,
                              max_depth=4, reg_lambda=1.0,
                              scale_pos_weight=spw, random_state=seed,
                              verbose=-1, n_jobs=1, **cfg)
    if name == "XGB":
        from xgboost import XGBClassifier
        return XGBClassifier(n_estimators=200, learning_rate=0.05,
                             subsample=0.8, colsample_bytree=0.8,
                             reg_lambda=1.0, scale_pos_weight=spw,
                             random_state=seed, n_jobs=1,
                             eval_metric="logloss", **cfg)
    if name == "TABPFN":
        from tabpfn import TabPFNClassifier
        return TabPFNClassifier(model_path=os.environ["TABPFN_MODEL_PATH"],
                                device="cpu", random_state=seed, **cfg)
    if name == "CNN1D":
        from src.deep import TorchTabularClassifier
        return TorchTabularClassifier(method="cnn1d", seed=seed, **cfg)
    if name == "GRU":
        return _GRUWrapper(cfg, seed)
    if name == "WCNN":
        from src.weather_cnn import WeatherCNNClassifier
        return WeatherCNNClassifier(n_static=n_static, seed=seed, **cfg)
    raise ValueError(name)


GRU_STORE = None


class _GRUWrapper:
    """X: tek sutun = satir numarasi; diziler GRU_STORE'dan okunur."""

    def __init__(self, cfg, seed):
        from src.sequence import SequenceClassifier
        self.m = SequenceClassifier(kind="gru", store=GRU_STORE, seed=seed,
                                    **cfg)

    def _df(self, X):
        return pd.DataFrame({"_row": np.asarray(X)[:, 0].astype(int)})

    def fit(self, X, y):
        self.m.fit(self._df(X), y)
        return self

    def predict_proba(self, X):
        return self.m.predict_proba(self._df(X))


def _fit_predict(name, cfg, seed, X, y, tr, te, n_static=None):
    m = make(name, cfg, seed, y[tr], n_static)
    m.fit(X[tr], y[tr])
    return m.predict_proba(X[te])[:, 1]


def _best_f1_threshold(y, p):
    if y.sum() == 0:
        return 0.5
    prec, rec, thr = precision_recall_curve(y, p)
    f1 = 2 * prec[:-1] * rec[:-1] / np.maximum(prec[:-1] + rec[:-1], 1e-12)
    return float(thr[int(np.argmax(f1))])


# ------------------------------------------------------------------ bolmeler
def outer_splits(df, regime, seed):
    y = df["y"].values
    if regime == "tabakali":
        cv = StratifiedKFold(5, shuffle=True, random_state=seed)
        return [(f"s{seed}k{k}", tr, te)
                for k, (tr, te) in enumerate(cv.split(df, y))]
    if regime == "zape_gruplu":
        return [(f"s{seed}k{k}", tr, te)
                for k, (tr, te) in enumerate(grouped_splits(df, 5, seed, True))]
    if regime == "ileri_zincir":
        years = df["year"].values
        out = []
        for t in FORWARD_YEARS:
            tr, te = np.where(years < t)[0], np.where(years == t)[0]
            if len(te) and y[tr].sum() >= 5:
                out.append((f"y{t}", tr, te))
        return out
    raise ValueError(regime)


INNER_FOLDS = 3


def inner_folds(df, regime, tr, seed, k=INNER_FOLDS):
    """Egitim icinde k katli ic dogrulama (dis rejimi taklit eder)."""
    y = df["y"].values
    if regime == "ileri_zincir":
        yrs = df["year"].values[tr]
        out = []
        for last in sorted(np.unique(yrs))[::-1]:
            va, itr = tr[yrs == last], tr[yrs < last]
            if y[va].sum() >= 3 and y[itr].sum() >= 5:
                out.append((itr, va))
            if len(out) == k:
                break
        if len(out) >= 2:
            return out
        regime = "tabakali"
    if regime == "tabakali":
        cv = StratifiedKFold(k, shuffle=True, random_state=seed + 100)
        return [(tr[a], tr[b]) for a, b in cv.split(tr, y[tr])]
    cv = StratifiedGroupKFold(k, shuffle=True, random_state=seed + 100)
    return [(purge_same_day(df, tr[a], tr[b]), tr[b])
            for a, b in cv.split(tr, y[tr], df["zape"].values[tr])]


def run(df, group, model, regime, seeds=SEEDS):
    feats = GROUPS[group] if group in GROUPS else GROUPS_W[group]
    n_static = N_STATIC.get(group)
    X = df[feats].to_numpy(dtype=float)
    if model == "GRU":
        global GRU_STORE
        from src.sequence import build_store
        GRU_STORE = build_store(df, GROUPS["G5_bolge_bellegi"])
        X = np.arange(len(df), dtype=float)[:, None]
    y = df["y"].values
    rows, chosen = [], []
    seed_list = seeds if regime != "ileri_zincir" else (seeds[0],)
    for seed in seed_list:
        for label, tr, te in outer_splits(df, regime, seed):
            folds = inner_folds(df, regime, tr, seed)
            iva = np.concatenate([va for _, va in folds])
            best, best_s, best_p = None, -1, None
            for cfg in candidate_configs(model):
                p = np.concatenate([
                    _fit_predict(model, cfg, seed, X, y, a, b, n_static)
                    for a, b in folds])
                s = (average_precision_score(y[iva], p)
                     if y[iva].sum() else 0)
                if s > best_s:
                    best, best_s, best_p = cfg, s, p
            thr = _best_f1_threshold(y[iva], best_p)
            p = _fit_predict(model, best, seed, X, y, tr, te, n_static)
            rows.append(pd.DataFrame({"seed": seed, "split": label, "row": te,
                                      "prob": p, "thr": thr}))
            chosen.append({"seed": seed, "split": label, **best,
                           "inner_pr": best_s})
    oof = pd.concat(rows, ignore_index=True)
    oof["group"], oof["model"], oof["regime"] = group, model, regime
    return oof, pd.DataFrame(chosen)
