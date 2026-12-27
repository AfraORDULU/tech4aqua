"""
Tech4Aqua - Son asama deney altyapisi (danisman istekleri, Aralik 2026).

Arastirma sorusu: Modeller gercekten su kalitesindeki uygunsuzluk riskini mi
ogreniyor, yoksa numune alma ve sorusturma politikasini da onemli olcude mi
ogreniyor?

OZELLIK GRUPLARI (hepsi numune aninda bilinebilir)
  TABAN  : serbest klor, gunun en yuksek sicakligi, yagis, nem, ay;
           klor bozunma oranlari ve bayraklari; numune gununden ONCEKI
           gunlerin yagis/sicaklik pencereleri ve EWMA'si (D-1'e kadar).
  KALITE (Q, gecmis su kalitesi): ayni bolgenin sonucu bilinen onceki
           numunelerinden - yumusatilmis uygunsuzluk orani, son bilinen
           sonuc, son uygunsuzluktan bu yana gun, gecmis klor ortalamasi,
           son bilinen numunenin kloru.
  DAVRANIS (S, numune alma davranisi): sonucu bilinen gecmis numune sayisi,
           son bilinen numuneden bu yana gun, son 90 ve 365 gunde bolgeden
           alinan numune sayisi.

"Sonucu bilinen" = ayni ZAPE'de numune gununden en az 2 gun (laboratuvar
suresi) once alinmis numune (src/history.py). Davranis sayimlari numune
gununden ONCE alinan numuneleri sayar (ayni gun haric).

MODELLER: Lojistik Regresyon (LR), LightGBM, XGBoost, TabPFN v2 ve yalniz
klor taban cizgisi (KLOR: tek degiskenli lojistik regresyon; siralamasi
serbest klorun tersiyle ayni). Ayar butcesi ve ic dogrulama src/ablation.py
ile ayni: model basina 4 aday, dis rejimi taklit eden 3 katli ic dogrulama,
PR-AUC ile secim; F1/Recall esigi ic dogrulamada F1'i en buyuten deger.
Kalibre agaclar (LGBM_SIG, LGBM_ISO, XGB_SIG, XGB_ISO): secilen ayarla egitim
verisi icinde ZAPE gruplu 3 katli test-disi tahmin uretilir, bunlara Platt
(sigmoid) veya izotonik regresyon uydurulur; son model tum egitimle egitilip
kalibrator uygulanir.
"""

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold

import src.ablation as A
from src.data import CHLORINE
from src.validation import purge_same_day

BASE = A.BASE5 + A.KINETIC + A.WEATHER_WIN
QUALITY = ["HIST_POS_RATE", "HIST_LAST_POS", "HIST_DAYS_LAST_POS",
           "HIST_CL_MEAN", "HIST_CL_LAST"]
# Not: veride ayni bolgede iki numune arasi en kisa sure 2 gundur; bu yuzden
# "onceki numuneden bu yana gun" ile HIST_DAYS_LAST birebir aynidir ve
# yalnizca biri kullanilir (DAYS_PREV_SAMPLE yalnizca denetim icin uretilir).
SAMPLING = ["HIST_N", "HIST_DAYS_LAST", "SAMP_90D", "SAMP_365D"]
FEATURE_SETS = {
    "TABAN": BASE,
    "TABAN+KALITE": BASE + QUALITY,
    "TABAN+DAVRANIS": BASE + SAMPLING,
    "TABAN+KALITE+DAVRANIS": BASE + QUALITY + SAMPLING,
}
MEMORY = QUALITY + SAMPLING
# Hic gecmisi olmayan bir bolgenin ilk numunesindeki degerler (soguk baslangic)
COLD_VALUES = {"HIST_N": 0.0, "SAMP_90D": 0.0, "SAMP_365D": 0.0}

MODELS = ("KLOR", "LR", "LGBM", "XGB", "TABPFN")
CAL_MODELS = ("LGBM_SIG", "LGBM_ISO", "XGB_SIG", "XGB_ISO", "LR_SIG", "LR_ISO")
SEEDS = (0, 1, 2)
LAB_DELAY_DAYS = 2


# ------------------------------------------------------------------ veri
def add_sampling_features(df, lab_delay_days=LAB_DELAY_DAYS):
    out = df.copy()
    for c in ("HIST_CL_LAST", "DAYS_PREV_SAMPLE", "SAMP_90D", "SAMP_365D"):
        out[c] = np.nan
    for _, g in df.groupby("zape"):
        g = g.sort_values("date")
        d = g["date"].values.astype("datetime64[D]")
        cl = g[CHLORINE].values
        for i, idx in enumerate(g.index):
            prev = d < d[i]
            if prev.any():
                out.at[idx, "DAYS_PREV_SAMPLE"] = min(
                    int((d[i] - d[prev].max()).astype(int)), 730)
            out.at[idx, "SAMP_90D"] = int((prev & (d >= d[i] - 90)).sum())
            out.at[idx, "SAMP_365D"] = int((prev & (d >= d[i] - 365)).sum())
            known = d <= d[i] - lab_delay_days
            if known.any():
                j = np.where(known)[0][-1]
                out.at[idx, "HIST_CL_LAST"] = cl[j]
    return out


def build_final_dataset():
    df = A.build_dataset()
    df = add_sampling_features(df)
    df["DAYS_PREV_SAMPLE"] = df["DAYS_PREV_SAMPLE"].clip(upper=730)
    return df.reset_index(drop=True)


def event_ids(df, window):
    """Ayni ZAPE'de ardisik numuneler arasi fark <= window gun ise ayni olay."""
    ev = np.empty(len(df), dtype=object)
    for z, g in df.groupby("zape"):
        g = g.sort_values("date")
        gaps = g["date"].diff().dt.days.fillna(np.inf).values
        k = np.cumsum(gaps > window)
        ev[g.index.values] = [f"{z}|{x}" for x in k]
    return ev


# ------------------------------------------------------------------ modeller
def candidate_configs(name):
    if name == "KLOR":
        return [{}]
    base = name.split("_")[0]
    return A.candidate_configs(base)


class _Klor:
    """Yalniz klor taban cizgisi: risk skoru serbest klorun sabit, azalan bir
    donusumu (p = 1 / (1 + exp((klor - 0,3) / 0,1))). Katlardan bagimsiz
    oldugu icin birlesik siralama, klorun tersine gore siralamayla aynidir.
    Egitimden yalnizca eksik klor icin medyan ogrenilir; bir olasilik
    tahmini degildir (kalibrasyon olcutlerine katilmaz)."""

    def fit(self, X, y):
        x = X[:, 0]
        # egitimde hic klor yoksa (cok kucuk alt kumeler) tum verinin tipik
        # degeri olan 0,3 mg/L kullanilir
        self.med_ = np.nanmedian(x) if np.isfinite(x).any() else 0.3
        return self

    def predict_proba(self, X):
        x = np.nan_to_num(X[:, 0], nan=self.med_)
        p = 1 / (1 + np.exp((x - 0.3) / 0.1))
        return np.column_stack([1 - p, p])


class _Calibrated:
    """Agac modeli + ZAPE gruplu ic test-disi tahminlerle Platt/izotonik."""

    def __init__(self, base, method, cfg, seed, groups_tr):
        self.base, self.method, self.cfg, self.seed = base, method, cfg, seed
        self.groups_tr = groups_tr

    def fit(self, X, y):
        p = np.full(len(y), np.nan)
        cv = StratifiedGroupKFold(3, shuffle=True, random_state=self.seed + 300)
        for a, b in cv.split(X, y, self.groups_tr):
            m = A.make(self.base, self.cfg, self.seed, y[a]).fit(X[a], y[a])
            p[b] = m.predict_proba(X[b])[:, 1]
        if self.method == "SIG":
            z = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
            self.cal_ = LogisticRegression(C=1e6).fit(z[:, None], y)
        else:
            self.cal_ = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p, y)
        self.m_ = A.make(self.base, self.cfg, self.seed, y).fit(X, y)
        return self

    def predict_proba(self, X):
        p = self.m_.predict_proba(X)[:, 1]
        if self.method == "SIG":
            z = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
            q = self.cal_.predict_proba(z[:, None])[:, 1]
        else:
            q = self.cal_.predict(p)
        return np.column_stack([1 - q, q])


def make_model(name, cfg, seed, X, y, groups_tr):
    if name == "KLOR":
        return _Klor().fit(X, y)
    if name in CAL_MODELS:
        base, method = name.split("_")
        return _Calibrated(base, method, cfg, seed, groups_tr).fit(X, y)
    return A.make(name, cfg, seed, y).fit(X, y)


# ------------------------------------------------------------------ bolmeler
def outer_splits(df, regime, seed):
    if regime.startswith("olay_"):
        w = int(regime.split("_")[1])
        ev = event_ids(df, w)
        cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
        return [(f"s{seed}k{k}", tr, te) for k, (tr, te) in
                enumerate(cv.split(df, df["y"].values, ev))]
    return A.outer_splits(df, regime, seed)


def inner_folds(df, regime, tr, seed):
    if regime.startswith("olay_"):
        w = int(regime.split("_")[1])
        ev = event_ids(df, w)[tr]
        y = df["y"].values
        cv = StratifiedGroupKFold(3, shuffle=True, random_state=seed + 100)
        return [(tr[a], tr[b]) for a, b in cv.split(tr, y[tr], ev)]
    folds = A.inner_folds(df, regime, tr, seed)
    return [(a, b) for a, b in folds if len(a) and len(b)]


# ------------------------------------------------------------------ calistirici
def run(df, feats, model, regime, seeds=SEEDS, train_mask=None, test_mask=None,
        cold_test=False):
    """Test-disi tahminler. train_mask/test_mask: egitim ve test numunelerini
    (ayni dis katlar icinde) filtreler. cold_test: ayni model test numunelerinde
    bir de bolge bellegi 'hic gecmis yok' degerlerine cevrilerek tahmin
    yapar (prob_soguk sutunu; prob = ilik baslangic, bilinen gecmisle)."""
    X = df[(["Desinfetante residual"] if model == "KLOR" else feats)].to_numpy(float)
    Xc = X.copy()
    if cold_test and model != "KLOR":
        for j, f in enumerate(feats):
            if f in MEMORY:
                Xc[:, j] = COLD_VALUES.get(f, np.nan)
    y = df["y"].values
    zape = df["zape"].values
    tm = np.ones(len(df), bool) if train_mask is None else np.asarray(train_mask)
    sm = np.ones(len(df), bool) if test_mask is None else np.asarray(test_mask)
    seed_list = seeds if regime != "ileri_zincir" else (seeds[0],)
    rows = []
    for seed in seed_list:
        for label, tr, te in outer_splits(df, regime, seed):
            tr, te = tr[tm[tr]], te[sm[te]]
            if len(te) == 0 or y[tr].sum() < 3:
                continue
            folds = [(a[tm[a]], b[tm[b]]) for a, b in inner_folds(df, regime, tr, seed)]
            folds = [(a, b) for a, b in folds if len(b) and y[a].sum() >= 2
                     and 0 < y[a].sum() < len(a)]
            if folds:
                iva_all = np.concatenate([b for _, b in folds])
                if len(np.unique(y[iva_all])) < 2:
                    folds = []
            best, best_s, best_p, iva = None, -1, None, None
            if folds:
                iva = np.concatenate([b for _, b in folds])
                for cfg in candidate_configs(model):
                    p = np.concatenate([
                        make_model(model, cfg, seed, X[a], y[a], zape[a]).predict_proba(X[b])[:, 1]
                        for a, b in folds])
                    s = average_precision_score(y[iva], p) if y[iva].sum() else 0
                    if s > best_s:
                        best, best_s, best_p = cfg, s, p
                thr = A._best_f1_threshold(y[iva], best_p)
            else:
                best, thr = candidate_configs(model)[0], 0.5
            m = make_model(model, best, seed, X[tr], y[tr], zape[tr])
            p = m.predict_proba(X[te])[:, 1]
            part = pd.DataFrame({"seed": seed, "split": label, "row": te,
                                 "prob": p, "thr": thr, "cfg": str(best)})
            if cold_test:
                part["prob_soguk"] = m.predict_proba(Xc[te])[:, 1]
            rows.append(part)
    return pd.concat(rows, ignore_index=True)
