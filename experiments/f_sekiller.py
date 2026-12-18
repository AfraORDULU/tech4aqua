"""Son asama sekilleri (statik PNG, acik zemin).
Girdi: results/f_son_asama/ozet/*.csv  Cikti: results/f_son_asama/sekiller/*.png
Calistirma: python3 -m experiments.f_sekiller"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

O = "results/f_son_asama/ozet/"
S = "results/f_son_asama/sekiller/"
os.makedirs(S, exist_ok=True)

# Dogrulanmis varsayilan kategorik sira (dataviz palette.md)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
GRAY = "#9a9a9a"
INK, INK2 = "#191919", "#666666"
MODEL_COLOR = {"LR": C[0], "LGBM": C[1], "XGB": C[2], "TABPFN": C[3]}
MODEL_NAME = {"KLOR": "Yalnız klor", "LR": "LR", "LGBM": "LightGBM", "XGB": "XGBoost",
              "TABPFN": "TabPFN"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#c8c8c8",
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlecolor": INK, "savefig.dpi": 200,
})

T = pd.read_csv(O + "tam_sonuc_tablosu.csv")


def save(fig, name):
    fig.savefig(S + name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("yazildi", name)


def bars(ax, xs, vals, lo, hi, color, width, label=None):
    yerr = np.vstack([np.array(vals) - np.array(lo), np.array(hi) - np.array(vals)])
    ax.bar(xs, vals, width=width, color=color, edgecolor="white", linewidth=1.5,
           label=label, zorder=2)
    ax.errorbar(xs, vals, yerr=yerr, fmt="none", ecolor=INK2, elinewidth=0.9,
                capsize=2, zorder=3)


# ---------------------------------------------------------------- S1 numune turu matrisi
def s1():
    d = T[(T.deney.isin(["bellek", "tur"])) & (T.rejim == "zape_gruplu") &
          (T.ozellik_seti == "TABAN") & (T.test_alt_kume.isin(["rutin", "sorusturma"]))]
    models = ["KLOR", "LR", "LGBM", "XGB"]
    trains = [("tum", "Tüm veriyle eğitim", C[0]), ("rutin", "Yalnız rutinle eğitim", C[1]),
              ("sorusturma", "Yalnız soruşturmayla eğitim", C[2])]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.4), sharey=True)
    for ax, sub, title in zip(axes, ["rutin", "sorusturma"],
                              ["Test: rutin numuneler", "Test: soruşturma numuneleri"]):
        w = 0.26
        for j, (tr, lab, col) in enumerate(trains):
            r = [d[(d.model == m) & (d.egitim == tr) & (d.test_alt_kume == sub)] for m in models]
            ok = [len(x) > 0 for x in r]
            xs = [i + (j - 1) * w for i, k in enumerate(ok) if k]
            rr = [x.iloc[0] for x in r if len(x)]
            bars(ax, xs, [x.PR_AUC for x in rr], [x.PR_AUC_lo for x in rr],
                 [x.PR_AUC_hi for x in rr], col, w * 0.95, lab if sub == "rutin" else None)
        base = d[d.test_alt_kume == sub].pozitif_orani.iloc[0]
        ax.axhline(base, color=GRAY, lw=1, ls="--", zorder=1)
        ax.text(-0.45, base + 0.012, f"rastgele tahmin = {base:.2f}", color=INK2,
                fontsize=7.5, ha="left", bbox=dict(fc="white", ec="none", pad=0.5))
        ax.set_xticks(range(len(models)), [MODEL_NAME[m] for m in models])
        ax.set_title(title, loc="left")
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("PR-AUC (95% GA)")
    fig.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Eğitim ve test numune türüne göre başarı (ZAPE-gruplu, TABAN)",
                 x=0.01, ha="left", fontsize=10, fontweight="bold", color=INK, y=1.02)
    save(fig, "S1_numune_turu.png")


# ---------------------------------------------------------------- S2 bellek gruplari
def s2():
    sets = ["TABAN", "TABAN+DAVRANIS", "TABAN+KALITE", "TABAN+KALITE+DAVRANIS"]
    labels = ["Bellek yok", "Yalnız\nörnekleme davranışı", "Yalnız\nsu kalitesi geçmişi",
              "İkisi birlikte"]
    models = ["LR", "LGBM", "XGB", "TABPFN"]
    d = T[(T.deney == "bellek") & (T.rejim == "zape_gruplu") & (T.test_alt_kume == "tum")]
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    w = 0.2
    for j, m in enumerate(models):
        rr = [d[(d.model == m) & (d.ozellik_seti == s)].iloc[0] for s in sets]
        xs = [i + (j - 1.5) * w for i in range(len(sets))]
        bars(ax, xs, [r.PR_AUC for r in rr], [r.PR_AUC_lo for r in rr],
             [r.PR_AUC_hi for r in rr], MODEL_COLOR[m], w * 0.95, MODEL_NAME[m])
    k = d[d.model == "KLOR"].iloc[0]
    ax.axhline(k.PR_AUC, color=GRAY, lw=1, ls="--")
    ax.text(-0.45, k.PR_AUC + 0.012, f"yalnız klor = {k.PR_AUC:.2f}", color=INK2,
            fontsize=7.5, ha="left", bbox=dict(fc="white", ec="none", pad=0.5))
    ax.set_xticks(range(len(sets)), labels)
    ax.set_ylabel("PR-AUC (95% GA)")
    ax.set_ylim(0, 1)
    ax.legend(loc="upper left", ncol=4)
    ax.set_title("Bölge belleğinin iki grubu ayrı ayrı ve birlikte (ZAPE-gruplu)",
                 loc="left")
    save(fig, "S2_bellek_gruplari.png")


# ---------------------------------------------------------------- S3 soguk / ilik
def s3():
    g = pd.read_csv(O + "soguk_ilik_gecmise_gore.csv")
    g = g[(g.ozellik_seti == "TABAN+KALITE+DAVRANIS") & (g.bilinen_gecmis == "tum")]
    models = ["LR", "LGBM", "XGB", "TABPFN"]
    cols = [("bellek_yok_PR", "Bellek hiç yok (TABAN modeli)", GRAY),
            ("soguk_PR", "Soğuk başlangıç (geçmiş gizli)", C[0]),
            ("ilik_PR", "Ilık başlangıç (geçmiş biliniyor)", C[1])]
    fig, ax = plt.subplots(figsize=(8, 3.2))
    w = 0.26
    for j, (c, lab, col) in enumerate(cols):
        v = [g[g.model == m][c].iloc[0] for m in models]
        xs = [i + (j - 1) * w for i in range(len(models))]
        ax.bar(xs, v, w * 0.95, color=col, edgecolor="white", linewidth=1.5, label=lab)
        for x, y in zip(xs, v):
            ax.text(x, y + 0.012, f"{y:.2f}", ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(models)), [MODEL_NAME[m] for m in models])
    ax.set_ylabel("PR-AUC")
    ax.set_ylim(0, 0.8)
    ax.legend(loc="upper left", ncol=1, fontsize=8)
    ax.set_title("Yeni bölgede soğuk ve ılık başlangıç (ZAPE-gruplu, tüm bellek)",
                 loc="left")
    save(fig, "S3_soguk_ilik.png")


# ---------------------------------------------------------------- S4 gun farki dagilimi
def s4():
    g = pd.read_csv(O + "gun_farklari_ham.csv")
    bins = np.logspace(np.log10(1.5), np.log10(4000), 30)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=False)
    for ax, t, col, title in zip(axes, ["rutin", "sorusturma"], [C[0], C[1]],
                                 ["Rutin numuneler", "Soruşturma numuneleri"]):
        v = g[g.tur == t].gun_farki
        ax.hist(v, bins=bins, color=col, edgecolor="white", linewidth=1)
        ax.set_xscale("log")
        top = ax.get_ylim()[1]
        for d, yy in ((7, 0.95), (14, 0.85), (30, 0.75)):
            ax.axvline(d, color=GRAY, lw=0.9, ls="--")
            ax.text(d * 0.93, top * yy, f"{d} gün", color=INK2, fontsize=7.5, ha="right")
        ax.set_title(f"{title} (n={len(v)}, medyan {v.median():.0f} gün)", loc="left")
    fig.supxlabel("Aynı bölgedeki bir önceki numuneden bu yana geçen gün (logaritmik eksen)",
                  fontsize=9, color=INK2, y=-0.04)
    axes[0].set_ylabel("Numune sayısı")
    fig.suptitle("Ardışık numuneler arasındaki gün farkı", x=0.01, ha="left",
                 fontsize=10, fontweight="bold", color=INK, y=1.03)
    save(fig, "S4_gun_farki.png")


# ---------------------------------------------------------------- S5 yillik ozet
def s5():
    y = pd.read_csv(O + "yillik_ozet.csv")
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 5), sharex=True)
    ax = axes[0]
    ax.bar(y.yil, y.rutin, color=C[0], edgecolor="white", linewidth=1.5, label="Rutin")
    ax.bar(y.yil, y.sorusturma, bottom=y.rutin, color=C[1], edgecolor="white",
           linewidth=1.5, label="Soruşturma")
    ax.set_ylabel("Numune sayısı")
    ax.legend(loc="upper left", ncol=2)
    ax.set_title("Yıllara göre numune türü", loc="left")
    ax = axes[1]
    ax.plot(y.yil, y["uygunsuzluk_%"], color=INK, lw=2, marker="o", ms=4)
    ax.set_ylabel("Uygunsuzluk oranı (%)")
    ax.set_title("Yıllara göre uygunsuzluk oranı (tüm numuneler)", loc="left")
    for yr in (2024, 2025):
        r = y[y.yil == yr].iloc[0]
        ax.annotate(f"{yr}: %{r['uygunsuzluk_%']:.0f}\n(soruşturma payı %{r['sorusturma_%']:.0f})",
                    (yr, r["uygunsuzluk_%"]), textcoords="offset points",
                    xytext=(-95 if yr == 2025 else -120, -2 if yr == 2025 else 12),
                    fontsize=7.5, color=INK2)
    ax.set_xticks(y.yil, [str(v) for v in y.yil], rotation=45)
    save(fig, "S5_yillik.png")


# ---------------------------------------------------------------- S6 guvenilirlik
def s6():
    r = pd.read_csv(O + "guvenilirlik_egrileri.csv")
    r = r[r.rejim == "zape_gruplu"]
    show = [("LGBM", "LightGBM (ham)", C[1], "-"), ("LGBM_ISO", "LightGBM + izotonik", C[1], "--"),
            ("XGB", "XGBoost (ham)", C[2], "-"), ("XGB_SIG", "XGBoost + Platt", C[2], "--"),
            ("LR", "LR", C[0], "-"), ("TABPFN", "TabPFN", C[3], "-")]
    fig, ax = plt.subplots(figsize=(5, 4.4))
    ax.plot([0, 1], [0, 1], color=GRAY, lw=1, ls=":")
    for m, lab, col, ls in show:
        x = r[r.model == m]
        if len(x) == 0:
            continue
        ax.plot(x.ort_tahmin, x.gozlenen, color=col, ls=ls, lw=2, marker="o", ms=4, label=lab)
    ax.set_xlabel("Modelin verdiği ortalama olasılık")
    ax.set_ylabel("Gerçekte gözlenen uygunsuzluk oranı")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper left", fontsize=7.5)
    ax.set_title("Güvenilirlik eğrileri (ZAPE-gruplu, tüm bellek)", loc="left")
    save(fig, "S6_guvenilirlik.png")


# ---------------------------------------------------------------- S7 alarm butceleri
def s7():
    a = pd.read_csv(O + "alarm_butceleri.csv")
    a = a[(a.deney == "bellek") & (a.rejim == "zape_gruplu")]
    lines = [("KLOR", "TABAN", "Yalnız klor", GRAY, "--"),
             ("LGBM", "TABAN", "LightGBM, bellek yok", C[1], ":"),
             ("LGBM", "TABAN+KALITE+DAVRANIS", "LightGBM, tüm bellek", C[1], "-"),
             ("XGB", "TABAN+KALITE+DAVRANIS", "XGBoost, tüm bellek", C[2], "-"),
             ("TABPFN", "TABAN+KALITE+DAVRANIS", "TabPFN, tüm bellek", C[3], "-")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), sharey=True)
    for ax, sub, title in zip(axes, ["tum", "rutin", "sorusturma"],
                              ["Tüm numuneler", "Rutin", "Soruşturma"]):
        for m, fs, lab, col, ls in lines:
            x = a[(a.model == m) & (a.ozellik_seti == fs) & (a.alt_kume == sub)].sort_values("butce")
            if len(x) == 0:
                continue
            ax.plot(x.butce * 100, x.yakalama_orani, color=col, ls=ls, lw=2, marker="o",
                    ms=4, label=lab)
        n = a[a.alt_kume == sub].toplam_uygunsuz.iloc[0]
        ax.set_title(f"{title} ({n} uygunsuz)", loc="left")
        ax.set_xticks([5, 10, 15, 20, 30])
        ax.set_xlabel("Alarm bütçesi (% numune)")
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("Yakalanan uygunsuzluk oranı")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.1), fontsize=8)
    fig.suptitle("Alarm bütçesine göre yakalama (ZAPE-gruplu)", x=0.01, ha="left",
                 fontsize=10, fontweight="bold", color=INK, y=1.03)
    save(fig, "S7_alarm.png")


# ---------------------------------------------------------------- S8 vekil testi
def s8():
    v = pd.read_csv(O + "vekil_testi.csv")
    v = v[v.test == "ozellikler -> numune_turu"]
    labels = {"TABAN": "Bellek yok", "TABAN+KALITE": "Su kalitesi geçmişi",
              "TABAN+DAVRANIS": "Örnekleme davranışı", "TABAN+KALITE+DAVRANIS": "İkisi birlikte"}
    fig, ax = plt.subplots(figsize=(6.5, 2.6))
    ys = np.arange(len(v))[::-1]
    ax.barh(ys, v.ROC_AUC, color=C[0], edgecolor="white", height=0.6)
    for y_, r in zip(ys, v.ROC_AUC):
        ax.text(r + 0.01, y_, f"{r:.3f}", va="center", fontsize=8, color=INK)
    ax.axvline(0.5, color=GRAY, ls="--", lw=1)
    ax.set_yticks(ys, [labels[s] for s in v.ozellik_seti])
    ax.set_xlim(0.4, 1.06)
    ax.set_xlabel("ROC-AUC (numune soruşturma mı, rutin mi?)")
    ax.set_title("Özellikler numune türünü ne kadar ele veriyor?", loc="left")
    save(fig, "S8_vekil.png")


if __name__ == "__main__":
    for f in (s1, s2, s3, s4, s5, s6, s7, s8):
        f()
