"""Web uygulamasi (web/) icin veri, model ve dogrulama dosyalarini uretir.

Uretilenler (web/public/data/):
  samples.json  : 522 numune (tarih, bolge, belediye, laboratuvar, kontrol turu,
                  klor, koliform sonucu, ZAPE-gruplu test-disi risk tahmini)
  weather.json  : 3 belediye icin gunluk yagis / en yuksek / ortalama sicaklik
  model.json    : LightGBM agaclari (KATI + KALITE + DAVRANIS), kalibrasyon
                  (izotonik ve Platt), alarm butcesi esikleri
  metrics.json  : dogrulama sonuclari, guvenilirlik egrileri, gozlenen numune
                  alma politikasi istatistikleri
  zones.json    : bolge listesi (belediye, hacim, nufus)
Ayrica web/scripts/fixtures/parity.json: tarayici hesaplamasinin Python ile
ayni sonucu verdigini sinamak icin ozellikler ve model ciktilari.

Veri lisansi: Tech4Aqua veri seti CC BY 4.0 (de Castro Paula vd., 2026).
Calistirma: python3 -m experiments.f_web_veri
"""
import json
import os
import io

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold

import src.final as F
from experiments.f_duyarlilik import KATI
from experiments import f_ozet as Z

OUT = "web/public/data/"
FIX = "web/scripts/fixtures/"
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIX, exist_ok=True)

MEM = F.FEATURE_SETS["TABAN+KALITE+DAVRANIS"][17:]
FEATS = KATI + MEM
CFG = {"num_leaves": 15, "min_child_samples": 15}  # ic dogrulamada en sik secilen ayar
CL = "Desinfetante residual"


def jnum(x, nd=4):
    if x is None:
        return None
    try:
        if np.isnan(x):
            return None
    except TypeError:
        pass
    return round(float(x), nd)


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


df = F.build_final_dataset()
df = df.sort_values(["date", "zape"]).reset_index(drop=False).rename(columns={"index": "orig_row"})
y = df["y"].values
X = df[FEATS].astype(float).round(6)  # 6 ondalik: tarayici ile bit duzeyinde ayni girdiler

# ------------------------------------------------------------------ nihai model
pos = int(y.sum())
model = LGBMClassifier(n_estimators=200, learning_rate=0.05, max_depth=4, reg_lambda=1.0,
                       scale_pos_weight=(len(y) - pos) / pos, random_state=0, verbose=-1,
                       n_jobs=1, **CFG)
model.fit(X, y)
dump = model.booster_.dump_model()
raw_full = model.predict_proba(X)[:, 1]


def slim(node):
    if "leaf_value" in node:
        return {"v": node["leaf_value"]}
    return {"f": node["split_feature"], "t": node["threshold"], "d": node["decision_type"],
            "dl": node["default_left"], "m": node["missing_type"], "iv": node["internal_value"],
            "l": slim(node["left_child"]), "r": slim(node["right_child"])}


trees = [slim(t["tree_structure"]) for t in dump["tree_info"]]
base_iv = [t["tree_structure"].get("internal_value", 0.0) for t in dump["tree_info"]]

# ------------------------------------------------------------------ test-disi tahminler
oof = pd.read_csv("results/f_son_asama/oof/duy__LGBM__zape_gruplu__KATI+KALITE+DAVRANIS__tum.csv")
oof = oof.groupby("row")["prob"].mean()
p_raw = oof.reindex(df["orig_row"].values).values  # build_final_dataset sirasina gore
assert np.isfinite(p_raw).all()

# Kalibrasyon: yeni tahminler icin tum test-disi tahminlerle; arsivde gosterilen
# degerler icin ZAPE gruplu capraz uydurma (ayni bolge kendi kalibrasyonunu gormez)
iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p_raw, y)
pl = LogisticRegression(C=1e6).fit(logit(p_raw).reshape(-1, 1), y)
p_iso, p_pl = np.zeros(len(y)), np.zeros(len(y))
for tr, te in GroupKFold(5).split(p_raw, y, df["zape"].values):
    i_ = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p_raw[tr], y[tr])
    p_iso[te] = i_.predict(p_raw[te])
    l_ = LogisticRegression(C=1e6).fit(logit(p_raw[tr]).reshape(-1, 1), y[tr])
    p_pl[te] = l_.predict_proba(logit(p_raw[te]).reshape(-1, 1))[:, 1]

# ------------------------------------------------------------------ lojistik regresyon (ikinci gorus)
import src.ablation as A
oof_lr_all = pd.read_csv("results/f_son_asama/oof/duy__LR__zape_gruplu__KATI+KALITE+DAVRANIS__tum.csv")
LR_C = float(oof_lr_all["cfg"].value_counts().index[0].split(":")[1].strip(" }"))
lr = A.make("LR", {"C": LR_C}, 0, y).fit(X.values, y)
imp, sc, lrm = lr.named_steps["imp"], lr.named_steps["sc"], lr.named_steps["m"]
lr_full = lr.predict_proba(X.values)[:, 1]
q_raw = oof_lr_all.groupby("row")["prob"].mean().reindex(df["orig_row"].values).values
assert np.isfinite(q_raw).all()
pl_lr = LogisticRegression(C=1e6).fit(logit(q_raw).reshape(-1, 1), y)
q_pl = np.zeros(len(y))
for tr, te in GroupKFold(5).split(q_raw, y, df["zape"].values):
    l_ = LogisticRegression(C=1e6).fit(logit(q_raw[tr]).reshape(-1, 1), y[tr])
    q_pl[te] = l_.predict_proba(logit(q_raw[te]).reshape(-1, 1))[:, 1]

# Ornekleme ritmi: rutin ve sorusturma numunelerinde davranis ozelliklerinin medyanlari
RHYTHM = {}
for name, m_ in (("rutin", ~df["is_investigation"].astype(bool)), ("sorusturma", df["is_investigation"].astype(bool))):
    g = df[m_]
    RHYTHM[name] = {c: float(np.nanmedian(g[c])) for c in ("HIST_N", "SAMP_90D", "SAMP_365D", "HIST_DAYS_LAST")}

# Alarm butcesi esikleri: test-disi ham skorlarin ust yuzdelikleri (siralama
# kalibrasyondan bagimsiz oldugu icin ham skor kullanilir)
BUDGETS = [5, 10, 15, 20, 30]
budget_thr = {str(b): float(np.quantile(p_raw, 1 - b / 100)) for b in BUDGETS}

# ------------------------------------------------------------------ hava
text = open("data/external/open_meteo_daily.csv", encoding="utf-8").read()
locs = pd.read_csv(io.StringIO(text.split("\n\n", 1)[0]))
w = pd.read_csv(io.StringIO(text.split("\n\n", 1)[1]))
w.columns = ["location_id", "date", "rain", "tmax", "tmean"]
LOC = {0: "CHAVES", 1: "MONTALEGRE", 2: "BOTICAS"}
weather = {}
for lid, g in w.groupby("location_id"):
    g = g.sort_values("date")
    l = locs[locs.location_id == lid].iloc[0]
    weather[LOC[lid]] = {"start": g.date.iloc[0], "lat": float(l.latitude), "lon": float(l.longitude),
                         "elevation": float(l.elevation),
                         "rain": [jnum(v, 2) for v in g.rain], "tmax": [jnum(v, 1) for v in g.tmax],
                         "tmean": [jnum(v, 1) for v in g.tmean]}
json.dump(weather, open(OUT + "weather.json", "w"), separators=(",", ":"))

# ------------------------------------------------------------------ numuneler
CT = {"CR1": "CR1", "CR2": "CR2", "CI": "CI", "Outras Análises - Investigação": "INV",
      "- | CR1": "CR1", "- | CR2": "CR2", "- | CI": "CI"}
samples = []
for i, r in df.iterrows():
    orig = str(r["META_COLIFORM_ORIGINAL"])
    samples.append({
        "id": f"T4A-{r['date']:%Y%m%d}-{i:03d}",
        "date": f"{r['date']:%Y-%m-%d}", "zape": r["zape"], "municipality": r["municipality"],
        "lab": None if r["META_LAB"] in ("-", None) or pd.isna(r["META_LAB"]) else r["META_LAB"],
        "control": CT.get(r["META_CONTROL_TYPE"], "CR1"),
        "investigation": bool(r["is_investigation"]),
        "chlorine": None if pd.isna(r[CL]) else float(r[CL]), "coliform": jnum(r["Bactérias coliformes"], 2),
        "coliformRaw": orig, "y": int(r["y"]),
        "risk": {"raw": jnum(p_raw[i]), "iso": jnum(p_iso[i]), "platt": jnum(p_pl[i])},
        "riskLr": jnum(q_pl[i]),
    })
json.dump({"source": "Tech4Aqua (de Castro Paula vd., 2026), Mendeley Data, DOI 10.17632/wsdv84866b, CC BY 4.0",
           "samples": samples}, open(OUT + "samples.json", "w"), ensure_ascii=False, separators=(",", ":"))

zones = (df.groupby("zape").agg(municipality=("municipality", "first"), volume=("ZAPE VOLUME", "first"),
                                population=("ZAPE POPULACAO", "first")).reset_index())
json.dump([{"zape": z.zape, "municipality": z.municipality, "volume": jnum(z.volume, 1),
            "population": jnum(z.population, 0)} for z in zones.itertuples()],
          open(OUT + "zones.json", "w"), ensure_ascii=False, separators=(",", ":"))

# ------------------------------------------------------------------ model.json
FEAT_TR = {
    "Desinfetante residual": "Serbest klor (mg/L)", "MES": "Ay", "FLAG_CLORO_CRITICO": "Klor < 0.2 mg/L",
    "RAIN_3D": "Son 3 gün yağış (mm)", "RAIN_7D": "Son 7 gün yağış (mm)", "RAIN_14D": "Son 14 gün yağış (mm)",
    "WET_DAYS_7D": "Son 7 günde yağışlı gün", "DAYS_SINCE_RAIN": "Son yağıştan bu yana gün",
    "TMEAN_7D": "Son 7 gün ort. sıcaklık (°C)", "RAIN_EWMA": "Yağış eğilimi (EWMA)",
    "TMAX_EWMA": "Sıcaklık eğilimi (EWMA)", "HIST_POS_RATE": "Bölgenin geçmiş uygunsuzluk oranı",
    "HIST_LAST_POS": "Bölgenin son sonucu uygunsuz", "HIST_DAYS_LAST_POS": "Son uygunsuzluktan bu yana gün",
    "HIST_CL_MEAN": "Bölgenin geçmiş klor ortalaması", "HIST_CL_LAST": "Bölgenin son klor değeri",
    "HIST_N": "Bilinen geçmiş numune sayısı", "HIST_DAYS_LAST": "Son numuneden bu yana gün",
    "SAMP_90D": "Son 90 günde numune sayısı", "SAMP_365D": "Son 365 günde numune sayısı"}
GROUP = {f: ("Anlık ölçüm ve hava" if f in KATI else
             "Su kalitesi geçmişi" if f in MEM[:5] else "Örnekleme davranışı") for f in FEATS}
json.dump({
    "name": "LightGBM — KATI + KALİTE + DAVRANIŞ",
    "version": "2026.12",
    "features": FEATS, "featureLabels": FEAT_TR, "featureGroups": GROUP,
    "params": {"n_estimators": 200, "learning_rate": 0.05, "max_depth": 4, "reg_lambda": 1.0, **CFG,
               "scale_pos_weight": round((len(y) - pos) / pos, 4)},
    "trainedOn": {"n": int(len(y)), "positives": pos, "from": f"{df.date.min():%Y-%m-%d}",
                  "to": f"{df.date.max():%Y-%m-%d}"},
    "trees": trees,
    "calibration": {"iso": {"x": [float(v) for v in iso.X_thresholds_], "y": [float(v) for v in iso.y_thresholds_]},
                    "platt": {"a": float(pl.coef_[0][0]), "b": float(pl.intercept_[0])}},
    "budgets": budget_thr,
    "labDelayDays": 2, "chlorineRule": {"center": 0.3, "scale": 0.1, "critical": 0.2},
    "lr": {"C": LR_C, "median": [float(v) for v in imp.statistics_], "mean": [float(v) for v in sc.mean_],
           "scale": [float(v) for v in sc.scale_], "coef": [float(v) for v in lrm.coef_[0]],
           "intercept": float(lrm.intercept_[0]),
           "platt": {"a": float(pl_lr.coef_[0][0]), "b": float(pl_lr.intercept_[0])}},
    "rhythm": RHYTHM,
}, open(OUT + "model.json", "w"), ensure_ascii=False, separators=(",", ":"))

# ------------------------------------------------------------------ metrics.json
T = pd.read_csv("results/f_son_asama/ozet/tam_sonuc_tablosu.csv")


def mrow(dep, model, rejim, fs, test):
    x = T[(T.deney == dep) & (T.model == model) & (T.rejim == rejim) & (T.ozellik_seti == fs) &
          (T.egitim == "tum") & (T.test_alt_kume == test)]
    if not len(x):
        return None
    r = x.iloc[0]
    return {k: jnum(r[k], 3) for k in ["ROC_AUC", "ROC_AUC_lo", "ROC_AUC_hi", "PR_AUC", "PR_AUC_lo",
                                         "PR_AUC_hi", "F1", "Recall", "pozitif_orani"]} | {"n": int(r.n_test)}


perf = {}
for test in ("tum", "rutin", "sorusturma"):
    perf[test] = {"app": mrow("duy", "LGBM", "zape_gruplu", "KATI+KALITE+DAVRANIS", test),
                  "klor": mrow("bellek", "KLOR", "zape_gruplu", "TABAN", test),
                  "noMemory": mrow("duy", "LGBM", "zape_gruplu", "KATI", test)}


def rel_curve(p):
    q = pd.qcut(p, 10, labels=False, duplicates="drop")
    g = pd.DataFrame({"p": p, "y": y, "q": q}).groupby("q")
    return [{"pred": jnum(a.p.mean()), "obs": jnum(a.y.mean()), "n": int(len(a))} for _, a in g]


def ece(p):
    q = pd.qcut(p, 10, labels=False, duplicates="drop")
    g = pd.DataFrame({"p": p, "y": y, "q": q}).groupby("q")
    return float(sum(len(a) * abs(a.p.mean() - a.y.mean()) for _, a in g) / len(p))


calib = {k: {"curve": rel_curve(v), "ece": round(ece(v), 4), "brier": round(float(np.mean((v - y) ** 2)), 4),
             "meanPred": round(float(v.mean()), 4)}
         for k, v in (("raw", p_raw), ("platt", p_pl), ("iso", p_iso))}

# Gozlenen numune alma politikasi
gaps = []
for z, g in df.groupby("zape"):
    g = g.sort_values("date")
    dd = g.date.diff().dt.days.values
    for k in range(1, len(g)):
        gaps.append({"type": "INV" if g.is_investigation.iloc[k] else "RUT", "gap": dd[k],
                     "afterPos": int(g.y.iloc[k - 1])})
gaps = pd.DataFrame(gaps)


def gstats(s):
    return {"n": int(len(s)), "median": jnum(s.median(), 1), "q25": jnum(s.quantile(.25), 1),
            "q75": jnum(s.quantile(.75), 1), "le7": jnum((s <= 7).mean(), 3), "le14": jnum((s <= 14).mean(), 3),
            "le30": jnum((s <= 30).mean(), 3)}


year_ct = (pd.crosstab(df.date.dt.year, df["META_CONTROL_TYPE"].map(CT)).reset_index()
           .rename(columns={"date": "year"}))
yp = df.groupby(df.date.dt.year).y.agg(["size", "sum"])
policy = {
    "routineGap": gstats(gaps[gaps.type == "RUT"].gap),
    "investigationGap": gstats(gaps[gaps.type == "INV"].gap),
    "afterPositiveGap": gstats(gaps[gaps.afterPos == 1].gap),
    "byYear": [{"year": int(r.year), **{c: int(r[c]) for c in ("CR1", "CR2", "CI", "INV") if c in r},
                "n": int(yp.loc[r.year, "size"]), "pos": int(yp.loc[r.year, "sum"])} for _, r in year_ct.iterrows()],
}
# belediye bazinda test-disi basari
muni = []
for m, g in df.groupby("municipality"):
    idx = g.index.values
    muni.append({"municipality": m, "n": int(len(g)), "pos": int(g.y.sum()),
                 "investigation": int(g.is_investigation.sum()), "zones": int(g.zape.nunique()),
                 "chlorineMedian": jnum(g[CL].median(), 3),
                 "rocAuc": jnum(Z.roc_auc(y[idx], p_raw[idx]), 3) if 0 < g.y.sum() < len(g) else None,
                 "prAuc": jnum(Z.pr_auc(y[idx], p_raw[idx]), 3) if 0 < g.y.sum() < len(g) else None,
                 "labs": sorted({str(v) for v in g.META_LAB if str(v) != "-"})})
K = pd.read_csv("results/f_son_asama/ozet/kalibrasyon.csv")
YB = pd.read_csv("results/f_son_asama/ozet/yillik_basari.csv")
YO = pd.read_csv("results/f_son_asama/ozet/yillik_ozet.csv")
FULLS = "TABAN+KALITE+DAVRANIS"


def cmp_row(label, dep, m, fs=FULLS):
    r = {"label": label}
    for test in ("tum", "rutin", "sorusturma"):
        x = mrow(dep, m, "zape_gruplu", fs, test)
        r[test] = {"pr": x["PR_AUC"], "prLo": x["PR_AUC_lo"], "prHi": x["PR_AUC_hi"], "roc": x["ROC_AUC"]}
    fw = mrow(dep, m, "ileri_zincir", fs, "tum")
    r["forwardPr"] = fw["PR_AUC"] if fw else None
    e = K[(K.rejim == "zape_gruplu") & (K.model == m)]
    r["ece"] = jnum(e.ECE.iloc[0], 3) if len(e) else None
    return r


comparison = [cmp_row("Yalnız klor kuralı", "bellek", "KLOR", "TABAN"),
              cmp_row("Lojistik regresyon + Platt", "kal", "LR_SIG"),
              cmp_row("LightGBM + Platt", "kal", "LGBM_SIG"),
              cmp_row("XGBoost + Platt", "kal", "XGB_SIG"),
              cmp_row("TabPFN", "bellek", "TABPFN")]
yearly = []
for yr, g in YO.groupby("yil"):
    r = g.iloc[0]
    def yb(m):
        x = YB[(YB.yil == yr) & (YB.model == m)]
        return jnum(x.ROC_AUC.iloc[0], 3) if len(x) else None
    yearly.append({"year": int(yr), "n": int(r.n), "investigationShare": jnum(r["sorusturma_%"] / 100, 3),
                   "posRate": jnum(r["uygunsuzluk_%"] / 100, 3), "rocLgbm": yb("LGBM"), "rocKlor": yb("KLOR")})
app_ece = {"raw": calib["raw"]["ece"], "platt": calib["platt"]["ece"]}
json.dump({"comparison": comparison, "yearly": yearly, "appEce": app_ece,
           "performance": perf, "calibration": calib, "policy": policy, "municipalities": muni,
           "validation": "ZAPE-gruplu 5 kat çapraz doğrulama, 3 tohum; güven aralıkları ZAPE düzeyinde bootstrap (1000)"},
          open(OUT + "metrics.json", "w"), ensure_ascii=False, separators=(",", ":"))

# ------------------------------------------------------------------ esitlik testi verisi
json.dump({"features": FEATS,
           "rows": [{"id": samples[i]["id"], "x": [None if pd.isna(v) else float(v) for v in X.iloc[i].values],
                     "p": float(raw_full[i]), "pLr": float(lr_full[i])} for i in range(len(df))]},
          open(FIX + "parity.json", "w"), separators=(",", ":"))
print("tamam:", len(samples), "numune,", len(trees), "agac; butce esikleri", budget_thr)
print("ECE ham/platt/iso:", calib["raw"]["ece"], calib["platt"]["ece"], calib["iso"]["ece"])
