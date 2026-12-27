"""
Son asama ozeti: tam sonuc tablolari, guven araliklari, eslestirilmis testler,
alarm butceleri, kalibrasyon, soguk/ilik baslangic, olay gruplari ve yillik
politika analizi.

ISTATISTIK BIRIMLERI
  * Nokta tahminleri, tohumlarin (0, 1, 2) ortalama test-disi olasiligi
    uzerinden hesaplanir (ileri zincirleme tek bolmedir).
  * Guven araliklari: ZAPE (su dagitim bolgesi) duzeyinde bootstrap;
    bolgeler yerine koyarak 1000 kez yeniden orneklenir, bir bolgenin butun
    numuneleri birlikte secilir. Gozlem birimi bolgedir, numune degil;
    ayni bolgenin numuneleri birbirinden bagimsiz sayilmaz.
  * Eslestirilmis karsilastirmalar ayni bootstrap orneklerinde iki modelin
    farkiyla yapilir; iki yonlu p = 2 * min(P(fark <= 0), P(fark >= 0)).
    Aileler icinde Holm duzeltmesi uygulanir.

Calistirma: python -m experiments.f_ozet
Ciktilar: results/f_son_asama/ozet/*.csv
"""

import glob
import itertools
import os

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import rankdata

from src.config import RESULTS_DIR
from src.data import CHLORINE
from src.final import BASE, event_ids

OUT = RESULTS_DIR / "f_son_asama"
OZ = OUT / "ozet"
NB = 1000
RNG = np.random.default_rng(2026)


# ------------------------------------------------------------- hizli olcutler
def roc_auc(y, p):
    n1 = y.sum(); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(p)
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def pr_auc(y, p):
    n1 = y.sum()
    if n1 == 0:
        return np.nan
    o = np.argsort(-p, kind="mergesort")
    ys, ps = y[o], p[o]
    tp = np.cumsum(ys)
    # esit skorlari tek esik say
    last = np.r_[ps[1:] != ps[:-1], True]
    tp, k = tp[last], np.arange(1, len(ys) + 1)[last]
    prec, rec = tp / k, tp / n1
    return np.sum(np.diff(np.r_[0, rec]) * prec)


def f1_rec(y, p, thr):
    pred = p >= thr
    tp = np.sum(pred & (y == 1)); fp = np.sum(pred & (y == 0)); fn = np.sum(~pred & (y == 1))
    rec = tp / (tp + fn) if tp + fn else np.nan
    prec = tp / (tp + fp) if tp + fp else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) and not np.isnan(rec) else 0.0
    return f1, rec


def metrics(y, p, thr):
    f1, rec = f1_rec(y, p, thr)
    return np.array([roc_auc(y, p), pr_auc(y, p), f1, rec])


def boot_index(z, nb=NB, rng=RNG):
    groups = [np.where(z == g)[0] for g in np.unique(z)]
    for _ in range(nb):
        pick = rng.integers(0, len(groups), len(groups))
        yield np.concatenate([groups[k] for k in pick])


# ------------------------------------------------------------- yukleme
def load_all(df):
    res = {}
    for f in sorted(glob.glob(str(OUT / "oof" / "*.csv"))):
        exp, model, regime, fset, train = os.path.basename(f)[:-4].split("__")
        o = pd.read_csv(f)
        g = o.groupby("row").agg(prob=("prob", "mean"), thr=("thr", "mean"))
        if "prob_soguk" in o:
            g["prob_soguk"] = o.groupby("row")["prob_soguk"].mean()
        res[(exp, model, regime, fset, train)] = g
    return res


SUBSETS = {"tum": None, "rutin": False, "sorusturma": True}


def full_table(df, res):
    y_all, z_all = df["y"].values, df["zape"].values
    inv = df["is_investigation"].values.astype(bool)
    rows = []
    for key, g in res.items():
        r = g.index.values
        for sub, flag in SUBSETS.items():
            m = np.ones(len(r), bool) if flag is None else inv[r] == flag
            yy, pp, tt, zz = y_all[r][m], g["prob"].values[m], g["thr"].values[m], z_all[r][m]
            if yy.sum() < 2 or (1 - yy).sum() < 2:
                continue
            point = metrics(yy, pp, tt)
            bs = np.array([metrics(yy[i], pp[i], tt[i]) for i in boot_index(zz)])
            lo, hi = np.nanpercentile(bs, 2.5, 0), np.nanpercentile(bs, 97.5, 0)
            row = dict(zip(["deney", "model", "rejim", "ozellik_seti", "egitim"], key))
            row.update({"test_alt_kume": sub, "n_test": len(yy), "uygunsuz": int(yy.sum()),
                        "pozitif_orani": yy.mean(), "n_bolge": len(np.unique(zz))})
            for j, name in enumerate(["ROC_AUC", "PR_AUC", "F1", "Recall"]):
                row[name], row[name + "_lo"], row[name + "_hi"] = point[j], lo[j], hi[j]
            rows.append(row)
    t = pd.DataFrame(rows)
    t.round(4).to_csv(OZ / "tam_sonuc_tablosu.csv", index=False)
    return t


def paired(df, a, b, rows_mask=None, metric="PR", nb=2000):
    """a, b: (prob Series). Ortak satirlarda ZAPE eslestirilmis bootstrap."""
    r = a.index.intersection(b.index).values
    if rows_mask is not None:
        r = r[rows_mask[r]]
    y, z = df["y"].values[r], df["zape"].values[r]
    pa, pb = a.reindex(r).values, b.reindex(r).values
    fn = pr_auc if metric == "PR" else roc_auc
    point = fn(y, pa) - fn(y, pb)
    rng = np.random.default_rng(7)
    d = np.array([fn(y[i], pa[i]) - fn(y[i], pb[i]) for i in boot_index(z, nb, rng)])
    d = d[~np.isnan(d)]
    p = min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))
    return point, np.percentile(d, 2.5), np.percentile(d, 97.5), p


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); adj = np.empty_like(p); run = 0
    for k, i in enumerate(o):
        run = max(run, (len(p) - k) * p[i]); adj[i] = min(run, 1.0)
    return adj


# ------------------------------------------------------------- testler
def memory_tests(df, res):
    rows = []
    FULL = "TABAN+KALITE+DAVRANIS"
    comps = [("TABAN+KALITE", "TABAN"), ("TABAN+DAVRANIS", "TABAN"), (FULL, "TABAN"),
             (FULL, "TABAN+KALITE"), (FULL, "TABAN+DAVRANIS"),
             ("TABAN+KALITE", "TABAN+DAVRANIS")]
    for regime in ("tabakali", "zape_gruplu", "ileri_zincir"):
        for m in ("LR", "LGBM", "XGB", "TABPFN"):
            fam = []
            for a, b in comps:
                ka, kb = ("bellek", m, regime, a, "tum"), ("bellek", m, regime, b, "tum")
                if ka not in res or kb not in res:
                    continue
                for metric in ("PR", "ROC"):
                    pt, lo, hi, p = paired(df, res[ka]["prob"], res[kb]["prob"], metric=metric)
                    fam.append({"rejim": regime, "model": m, "karsilastirma": f"{a} - {b}",
                                "olcut": metric + "-AUC", "fark": pt, "ci_low": lo,
                                "ci_high": hi, "p": p})
            if fam:
                for metric in ("PR-AUC", "ROC-AUC"):
                    sub = [f for f in fam if f["olcut"] == metric]
                    for f, q in zip(sub, holm([f["p"] for f in sub])):
                        f["p_holm"] = q
                rows += fam
    t = pd.DataFrame(rows); t["anlamli"] = t["p_holm"] < 0.05
    t.round(4).to_csv(OZ / "bellek_karsilastirma.csv", index=False)
    return t


def type_tests(df, res):
    """Rutin testte: tumuyle egitim vs yalniz rutin egitim; sorusturma testte:
    tumuyle vs yalniz sorusturma; capraz: rutin->sorusturma, sorusturma->rutin."""
    inv = df["is_investigation"].values.astype(bool)
    rows = []
    for regime in ("zape_gruplu", "ileri_zincir"):
        for fset in ("TABAN", "TABAN+KALITE+DAVRANIS"):
            for m in ("KLOR", "LR", "LGBM", "XGB", "TABPFN"):
                s = "TABAN" if m == "KLOR" else fset
                k_all = ("bellek", m, regime, s, "tum")
                for test_name, test_mask, train in (("rutin", ~inv, "rutin"),
                                                     ("sorusturma", inv, "sorusturma"),
                                                     ("rutin", ~inv, "sorusturma"),
                                                     ("sorusturma", inv, "rutin")):
                    k = ("tur", m, regime, s, train)
                    if k not in res or k_all not in res:
                        continue
                    for metric in ("PR", "ROC"):
                        try:
                            pt, lo, hi, p = paired(df, res[k]["prob"], res[k_all]["prob"],
                                                   rows_mask=test_mask, metric=metric)
                        except Exception:
                            continue
                        rows.append({"rejim": regime, "ozellik_seti": fset if m != "KLOR" else "KLOR",
                                     "model": m, "test": test_name,
                                     "karsilastirma": f"egitim={train} - egitim=tum",
                                     "olcut": metric + "-AUC", "fark": pt, "ci_low": lo,
                                     "ci_high": hi, "p": p})
    t = pd.DataFrame(rows)
    t["p_holm"] = np.nan
    for _, idx in t.groupby(["rejim", "olcut"]).groups.items():
        t.loc[idx, "p_holm"] = holm(t.loc[idx, "p"].values)
    t["anlamli"] = t["p_holm"] < 0.05
    t.round(4).to_csv(OZ / "numune_turu_karsilastirma.csv", index=False)
    return t


def cold_warm(df, res):
    y, z = df["y"].values, df["zape"].values
    hist_n = df["HIST_N"].values
    rows, comp = [], []
    bins = [(0, 0, "0"), (1, 2, "1-2"), (3, 5, "3-5"), (6, 10, "6-10"), (11, 10_000, "11+"),
            (0, 10_000, "tum")]
    for fset in ("TABAN+KALITE", "TABAN+DAVRANIS", "TABAN+KALITE+DAVRANIS"):
        for m in ("LR", "LGBM", "XGB", "TABPFN"):
            k = ("bellek", m, "zape_gruplu", fset, "tum")
            kb = ("bellek", m, "zape_gruplu", "TABAN", "tum")
            if k not in res:
                continue
            g = res[k]
            r = g.index.values
            for lo_, hi_, lab in bins:
                mm = (hist_n[r] >= lo_) & (hist_n[r] <= hi_)
                yy = y[r][mm]
                if yy.sum() < 3 or (1 - yy).sum() < 3:
                    continue
                row = {"ozellik_seti": fset, "model": m, "bilinen_gecmis": lab, "n": int(mm.sum()),
                       "uygunsuz": int(yy.sum()),
                       "sorusturma_payi": df["is_investigation"].values[r][mm].mean(),
                       "ilik_ROC": roc_auc(yy, g["prob"].values[mm]), "ilik_PR": pr_auc(yy, g["prob"].values[mm]),
                       "soguk_ROC": roc_auc(yy, g["prob_soguk"].values[mm]),
                       "soguk_PR": pr_auc(yy, g["prob_soguk"].values[mm])}
                if kb in res:
                    pb = res[kb]["prob"].reindex(r).values[mm]
                    row["bellek_yok_ROC"], row["bellek_yok_PR"] = roc_auc(yy, pb), pr_auc(yy, pb)
                rows.append(row)
            warm, cold = g["prob"], g["prob_soguk"]
            for metric in ("PR", "ROC"):
                pt, lo, hi, p = paired(df, warm, cold, metric=metric)
                comp.append({"ozellik_seti": fset, "model": m, "karsilastirma": "ilik - soguk",
                             "olcut": metric + "-AUC", "fark": pt, "ci_low": lo, "ci_high": hi, "p": p})
                if kb in res:
                    pt, lo, hi, p = paired(df, cold, res[kb]["prob"], metric=metric)
                    comp.append({"ozellik_seti": fset, "model": m,
                                 "karsilastirma": "soguk - bellek hic yok (TABAN modeli)",
                                 "olcut": metric + "-AUC", "fark": pt, "ci_low": lo, "ci_high": hi, "p": p})
    pd.DataFrame(rows).round(4).to_csv(OZ / "soguk_ilik_gecmise_gore.csv", index=False)
    c = pd.DataFrame(comp)
    c["p_holm"] = np.nan
    for _, idx in c.groupby(["olcut", "karsilastirma"]).groups.items():
        c.loc[idx, "p_holm"] = holm(c.loc[idx, "p"].values)
    c["anlamli"] = c["p_holm"] < 0.05
    c.round(4).to_csv(OZ / "soguk_ilik_karsilastirma.csv", index=False)


def calibration(df, res):
    y, z = df["y"].values, df["zape"].values
    rows, curves = [], []
    for key, g in res.items():
        exp, m, regime, fset, train = key
        if m == "KLOR" or train != "tum" or fset != "TABAN+KALITE+DAVRANIS" or exp not in ("bellek", "kal"):
            continue
        r = g.index.values
        yy, pp, zz = y[r], g["prob"].values, z[r]

        def calstats(yy, pp):
            q = np.quantile(pp, np.linspace(0, 1, 11))
            idx = np.clip(np.searchsorted(q, pp, side="right") - 1, 0, 9)
            ece = sum((idx == b).mean() * abs(pp[idx == b].mean() - yy[idx == b].mean())
                      for b in range(10) if (idx == b).any())
            brier = np.mean((pp - yy) ** 2)
            lg = np.log(np.clip(pp, 1e-6, 1 - 1e-6) / (1 - np.clip(pp, 1e-6, 1 - 1e-6)))
            try:
                import statsmodels.api as sm
                fit = sm.Logit(yy, sm.add_constant(lg)).fit(disp=0)
                icpt, slope = fit.params
            except Exception:
                icpt, slope = np.nan, np.nan
            return np.array([ece, brier, slope, icpt, pp.mean()])
        pt = calstats(yy, pp)
        bs = np.array([calstats(yy[i], pp[i]) for i in boot_index(zz, 500)])
        lo, hi = np.nanpercentile(bs, 2.5, 0), np.nanpercentile(bs, 97.5, 0)
        row = {"rejim": regime, "model": m}
        for j, n in enumerate(["ECE", "Brier", "kalibrasyon_egimi", "kalibrasyon_kesisimi", "ort_tahmin"]):
            row[n], row[n + "_lo"], row[n + "_hi"] = pt[j], lo[j], hi[j]
        row["gercek_oran"] = yy.mean()
        rows.append(row)
        q = np.quantile(pp, np.linspace(0, 1, 11))
        idx = np.clip(np.searchsorted(q, pp, side="right") - 1, 0, 9)
        for b in range(10):
            if (idx == b).any():
                curves.append({"rejim": regime, "model": m, "kutu": b, "n": int((idx == b).sum()),
                               "ort_tahmin": pp[idx == b].mean(), "gozlenen": yy[idx == b].mean()})
    t = pd.DataFrame(rows)
    t.round(4).to_csv(OZ / "kalibrasyon.csv", index=False)
    pd.DataFrame(curves).round(4).to_csv(OZ / "guvenilirlik_egrileri.csv", index=False)
    # TabPFN ile kalibre agaclar arasinda Brier farki (eslestirilmis)
    comp = []
    for regime in ("tabakali", "zape_gruplu", "ileri_zincir"):
        kt = ("bellek", "TABPFN", regime, "TABAN+KALITE+DAVRANIS", "tum")
        if kt not in res:
            continue
        for other in (("bellek", "LGBM"), ("bellek", "XGB"), ("kal", "LGBM_SIG"), ("kal", "LGBM_ISO"),
                      ("kal", "XGB_SIG"), ("kal", "XGB_ISO"), ("kal", "LR_SIG"), ("kal", "LR_ISO"), ("bellek", "LR")):
            ko = (other[0], other[1], regime, "TABAN+KALITE+DAVRANIS", "tum")
            if ko not in res:
                continue
            a, b = res[kt]["prob"], res[ko]["prob"]
            r = a.index.intersection(b.index).values
            yy, zz, pa, pb = y[r], z[r], a.reindex(r).values, b.reindex(r).values
            d0 = np.mean((pa - yy) ** 2) - np.mean((pb - yy) ** 2)
            d = np.array([np.mean((pa[i] - yy[i]) ** 2) - np.mean((pb[i] - yy[i]) ** 2)
                          for i in boot_index(zz, 2000, np.random.default_rng(11))])
            comp.append({"rejim": regime, "karsilastirma": f"TABPFN - {other[1]}", "olcut": "Brier",
                         "fark": d0, "ci_low": np.percentile(d, 2.5), "ci_high": np.percentile(d, 97.5),
                         "p": min(1, 2 * min((d <= 0).mean(), (d >= 0).mean()))})
    c = pd.DataFrame(comp)
    if c.empty:
        return
    c["p_holm"] = np.nan
    for _, idx in c.groupby("rejim").groups.items():
        c.loc[idx, "p_holm"] = holm(c.loc[idx, "p"].values)
    c["anlamli"] = c["p_holm"] < 0.05
    c.round(5).to_csv(OZ / "kalibrasyon_karsilastirma.csv", index=False)


def alarm_budgets(df, res):
    y = df["y"].values
    inv = df["is_investigation"].values.astype(bool)
    rows = []
    for key, g in res.items():
        exp, m, regime, fset, train = key
        if train != "tum" or exp not in ("bellek", "kal") or regime.startswith("olay"):
            continue
        if fset not in ("TABAN", "TABAN+KALITE+DAVRANIS"):
            continue
        r = g.index.values
        for sub, flag in SUBSETS.items():
            mm = np.ones(len(r), bool) if flag is None else inv[r] == flag
            yy, pp = y[r][mm], g["prob"].values[mm]
            if yy.sum() == 0:
                continue
            order = np.argsort(-pp, kind="mergesort")
            for frac in (0.05, 0.10, 0.15, 0.20, 0.30):
                k = int(np.ceil(frac * len(yy)))
                got = int(yy[order[:k]].sum())
                rows.append({"deney": exp, "rejim": regime, "model": m, "ozellik_seti": fset,
                             "alt_kume": sub, "butce": frac, "alarm": k, "yakalanan": got,
                             "toplam_uygunsuz": int(yy.sum()), "yakalama_orani": got / yy.sum(),
                             "alarm_kesinligi": got / k, "n": len(yy)})
    t = pd.DataFrame(rows)
    t.round(4).to_csv(OZ / "alarm_butceleri.csv", index=False)


def events(df):
    rows = []
    d = df.sort_values(["zape", "date"])
    gap = d.groupby("zape")["date"].diff().dt.days
    for w in (7, 14, 30):
        ev = pd.Series(event_ids(df, w), index=df.index)
        size = ev.map(ev.value_counts())
        multi = size > 1
        evpos = df.groupby(ev)["y"].max()
        evsize = ev.value_counts()
        rows.append({"pencere_gun": w, "olay_sayisi": ev.nunique(),
                     "cok_numuneli_olay": int((evsize > 1).sum()),
                     "en_buyuk_olay": int(evsize.max()),
                     "cok_numuneli_olaylardaki_numune": int(multi.sum()),
                     "bu_numunelerin_uygunsuz_orani": df.loc[multi, "y"].mean(),
                     "bu_numunelerin_sorusturma_payi": df.loc[multi, "is_investigation"].mean(),
                     "uygunsuz_iceren_cok_numuneli_olay": int(((evsize > 1) & (evpos.reindex(evsize.index) == 1)).sum())})
    pd.DataFrame(rows).round(4).to_csv(OZ / "olay_gruplari.csv", index=False)
    q = []
    for name, m in (("tum", np.ones(len(d), bool)), ("rutin", ~d["is_investigation"].values.astype(bool)),
                    ("sorusturma", d["is_investigation"].values.astype(bool))):
        g = gap[m].dropna()
        q.append({"alt_kume": name, "n": len(g), "min": g.min(), "q05": g.quantile(.05),
                  "q25": g.quantile(.25), "medyan": g.median(), "q75": g.quantile(.75),
                  "q95": g.quantile(.95), "max": g.max(), "<=7_%": (g <= 7).mean() * 100,
                  "<=14_%": (g <= 14).mean() * 100, "<=30_%": (g <= 30).mean() * 100})
    pd.DataFrame(q).round(2).to_csv(OZ / "gun_farki_dagilimi.csv", index=False)
    hist = pd.DataFrame({"gun_farki": gap.values, "tur": np.where(d["is_investigation"], "sorusturma", "rutin")}).dropna()
    hist.to_csv(OZ / "gun_farklari_ham.csv", index=False)


def yearly(df, res):
    rows = []
    miss_cols = [c for c in BASE if c in df]
    for yr, g in df.groupby("year"):
        inv = g["is_investigation"].astype(bool)
        cl = g[CHLORINE]
        rows.append({"yil": yr, "n": len(g), "rutin": int((~inv).sum()), "sorusturma": int(inv.sum()),
                     "sorusturma_%": inv.mean() * 100, "uygunsuz": int(g["y"].sum()),
                     "uygunsuzluk_%": g["y"].mean() * 100,
                     "rutin_uygunsuzluk_%": g.loc[~inv, "y"].mean() * 100 if (~inv).any() else np.nan,
                     "sorusturma_uygunsuzluk_%": g.loc[inv, "y"].mean() * 100 if inv.any() else np.nan,
                     "eksik_klor_%": cl.isna().mean() * 100,
                     "eksik_ozellik_%": g[miss_cols].isna().mean().mean() * 100,
                     "klor_medyan": cl.median(), "klor_q25": cl.quantile(.25), "klor_q75": cl.quantile(.75),
                     "bolge_sayisi": g["zape"].nunique()})
    t = pd.DataFrame(rows)
    # ileri zincirleme yillik basari
    y = df["y"].values
    perf = []
    for m in ("KLOR", "LR", "LGBM", "XGB", "TABPFN"):
        s = "TABAN" if m == "KLOR" else "TABAN+KALITE+DAVRANIS"
        k = ("bellek", m, "ileri_zincir", s, "tum")
        if k not in res:
            continue
        g = res[k]
        r = g.index.values
        yrs = df["year"].values[r]
        for yr in np.unique(yrs):
            mm = yrs == yr
            yy = y[r][mm]
            perf.append({"yil": yr, "model": m, "n": int(mm.sum()), "uygunsuz": int(yy.sum()),
                         "ROC_AUC": roc_auc(yy, g["prob"].values[mm]) if 0 < yy.sum() < len(yy) else np.nan,
                         "PR_AUC": pr_auc(yy, g["prob"].values[mm]) if 0 < yy.sum() < len(yy) else np.nan})
    perf = pd.DataFrame(perf)
    t.round(3).to_csv(OZ / "yillik_ozet.csv", index=False)
    perf.round(4).to_csv(OZ / "yillik_basari.csv", index=False)
    cors = []
    for m, g in perf.dropna().groupby("model"):
        mm = g.merge(t[["yil", "sorusturma_%", "uygunsuzluk_%"]], on="yil")
        for col in ("sorusturma_%", "uygunsuzluk_%"):
            rho, p = stats.spearmanr(mm[col], mm["ROC_AUC"])
            cors.append({"model": m, "degisken": col, "yil_sayisi": len(mm), "spearman_rho": rho, "p": p})
    pd.DataFrame(cors).round(4).to_csv(OZ / "yillik_iliski.csv", index=False)


def main():
    OZ.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(OUT / "veri_seti_son.csv", index_col="row", parse_dates=["date"])
    res = load_all(df)
    print(len(res), "deney dosyasi")
    events(df)
    yearly(df, res)
    alarm_budgets(df, res)
    calibration(df, res)
    cold_warm(df, res)
    memory_tests(df, res)
    type_tests(df, res)
    full_table(df, res)
    print("bitti")


if __name__ == "__main__":
    main()
