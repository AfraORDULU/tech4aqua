import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "/home/claude/tech4aqua/results/"
OUT = "/home/claude/figs_e3/"
import os; os.makedirs(OUT, exist_ok=True)
C = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#008300"]
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True, "legend.frameon": False})
REG = {"tabakali": "Tabakalı (gözetim)", "zape_gruplu": "ZAPE gruplu (yeni yer)",
       "ileri_zincir": "İleri zincirleme (gelecek)"}
MOD = {"LR": "Lojistik R.", "LGBM": "LightGBM", "XGB": "XGBoost", "TABPFN": "TabPFN", "CNN1D": "1D-CNN"}
GL = ["G1_temel5", "G2_klor_bozunma", "G3_hava_pencere", "G4_hidrolik", "G5_bolge_bellegi"]
GLAB = ["G1\ntemel 5", "G2\n+klor/\nbozunma", "G3\n+hava\npencere", "G4\n+hidrolik", "G5\n+bölge\nbelleği"]

# F1 Aşama 1 adımları
a = pd.read_csv(R + "e19_reproduce_authors/adim_adim.csv")
steps = ["V0", "V1", "V2", "V3", "V4"]
lab = ["V0\nyazar", "V1\netiket\ndüzeltme", "V2\narındırma\n3 tohum", "V3\nanında\nbilinen", "V4\ngecikmeli\nbellek"]
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.0))
for ax, met, t in zip(axs, ["kat_ort_ROC_AUC", "kat_ort_PR_AUC"], ["(a) ROC-AUC", "(b) PR-AUC"]):
    x = np.arange(5)
    for i, (reg, nm) in enumerate([("stratified", "Tabakalı"), ("grouped", "ZAPE gruplu")]):
        v = [a[(a.rejim == reg) & a.adim.str.startswith(s)][met].values[0] for s in steps]
        ax.bar(x + (i - .5) * .36, v, .34, color=C[i], label=nm)
        for xi, vi in zip(x + (i - .5) * .36, v):
            ax.text(xi, vi + .01, f"{vi:.2f}".replace(".", ","), ha="center", fontsize=6.5, color=INK2)
    ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=6.8); ax.set_title(t, fontsize=9, color=INK, loc="left")
    ax.set_ylim(0.4 if "PR" in met else 0.7, 0.95 if "ROC" in met else 0.75)
    if "PR" in met: ax.set_ylim(0.4, 0.75)
axs[0].legend(loc="upper left", fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT + "f1_asama1.png", dpi=200); plt.close()

# F2 ablasyon
o = pd.read_csv(R + "e20_feature_ablation/ozet.csv")
fig, axs = plt.subplots(1, 3, figsize=(7.8, 3.0), sharey=True)
for ax, reg in zip(axs, REG):
    d = o[o.rejim == reg]
    for i, m in enumerate(MOD):
        v = [d[(d.grup == g) & (d.model == m)].PR_AUC.values[0] for g in GL]
        ax.plot(range(5), v, "-o", color=C[i], lw=2, ms=4, label=MOD[m])
    gru = d[(d.grup == "G5_bolge_bellegi") & (d.model == "GRU")].PR_AUC
    if len(gru):
        ax.plot([4], [gru.values[0]], marker="*", ms=10, color=INK, ls="none", label="GRU (bölge dizisi)")
    base = d.pozitif_orani.iloc[0]
    ax.axhline(base, ls="--", color=INK2, lw=1)
    ax.text(0, base - .045, f"pozitif oranı {base:.3f}".replace(".", ","), ha="left", fontsize=6.5, color=INK2)
    ax.set_xticks(range(5)); ax.set_xticklabels(GLAB, fontsize=6.3); ax.set_title(REG[reg], fontsize=8.5, color=INK, loc="left")
axs[0].set_ylabel("PR-AUC"); axs[0].set_ylim(0.1, 0.75)
axs[0].legend(fontsize=6.8, loc="upper left")
fig.tight_layout(); fig.savefig(OUT + "f2_ablasyon.png", dpi=200); plt.close()

# F3 gün farkı
g = pd.read_csv(R + "e21_repeat_samples/gun_farklari.csv").dropna(subset=["gun_farki"])
fig, axs = plt.subplots(2, 1, figsize=(5.6, 3.2), sharex=True)
bins = np.logspace(0, np.log10(g.gun_farki.max() + 1), 32)
for ax, (i, (t, nm)) in zip(axs, enumerate([("rutin", "Rutin"), ("sorusturma", "Soruşturma")])):
    ax.hist(g[g.tur == t].gun_farki.clip(lower=1), bins=bins, color=C[i], edgecolor="white", linewidth=.5)
    ax.set_title(f"{nm} numuneleri (n={int((g.tur==t).sum())})", fontsize=8.5, color=INK, loc="left")
    ax.axvline(14, ls="--", color=INK2, lw=1); ax.set_ylabel("Numune")
axs[1].text(15, axs[1].get_ylim()[1] * .8, "14 gün", fontsize=7, color=INK2)
axs[1].set_xscale("log"); axs[1].set_xlabel("Aynı ZAPE'de önceki numuneden bu yana geçen gün (log ölçek)")
fig.tight_layout(); fig.savefig(OUT + "f3_gun_farki.png", dpi=200); plt.close()

# F4 hava penceresi CNN
fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.8), sharey=True)
items = [("Ağaç, el yapımı pencere", lambda d, mem: d[(d.grup == ("G5_bolge_bellegi" if mem else "G3_hava_pencere")) & d.model.isin(["LGBM", "XGB"])].PR_AUC.max(), C[0]),
         ("Ağaç, ham 30 günlük seri", lambda d, mem: d[(d.grup == ("W5_pencere_bellek" if mem else "W3_pencere")) & d.model.isin(["LGBM", "XGB"])].PR_AUC.max(), C[1]),
         ("1D-CNN, ham 30 günlük seri", lambda d, mem: d[(d.grup == ("W5_pencere_bellek" if mem else "W3_pencere")) & (d.model == "WCNN")].PR_AUC.max(), C[2])]
for ax, reg in zip(axs, REG):
    d = o[o.rejim == reg]
    for j, (nm, f, c) in enumerate(items):
        v = [f(d, False), f(d, True)]
        xs = np.arange(2) + (j - 1) * .27
        ax.bar(xs, v, .25, color=c, label=nm)
        for xi, vi in zip(xs, v):
            ax.text(xi, vi + .01, f"{vi:.2f}".replace(".", ","), ha="center", fontsize=6.3, color=INK2)
    ax.axhline(d.pozitif_orani.iloc[0], ls="--", color=INK2, lw=1)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["bellek yok", "bölge belleği var"], fontsize=7.5)
    ax.set_title(REG[reg], fontsize=8.5, color=INK, loc="left")
axs[0].set_ylabel("PR-AUC"); axs[0].set_ylim(0, 0.8)
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, fontsize=7.5)
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig(OUT + "f4_pencere_cnn.png", dpi=200); plt.close()

# F5 kalibrasyon
k = pd.read_csv(R + "e23_decision_explain/guvenilirlik_egrisi.csv")
k = k[k.rejim == "zape_gruplu"]
cal = pd.read_csv(R + "e23_decision_explain/kalibrasyon.csv"); cal = cal[cal.rejim == "zape_gruplu"]
fig, ax = plt.subplots(figsize=(4.0, 3.4))
ax.plot([0, 1], [0, 1], ls="--", color=INK2, lw=1)
for i, (m, g_, nm) in enumerate([("LR", "G5_bolge_bellegi", "Lojistik R."), ("LGBM", "G5_bolge_bellegi", "LightGBM"),
                                 ("TABPFN", "G5_bolge_bellegi", "TabPFN"), ("WCNN", "W5_pencere_bellek", "Hava pencereli CNN")]):
    d = k[(k.model == m) & (k.grup == g_)]
    e = cal[(cal.model == m) & (cal.grup == g_)].ECE.values[0]
    ax.plot(d.ort_tahmin, d.gozlenen_oran, "-o", color=C[i], lw=2, ms=4, label=f"{nm} (ECE {e:.3f})".replace(".", ","))
ax.set_xlabel("Ortalama tahmin edilen olasılık"); ax.set_ylabel("Gözlenen uygunsuzluk oranı")
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.legend(fontsize=6.8, loc="upper left")
fig.tight_layout(); fig.savefig(OUT + "f5_kalibrasyon.png", dpi=200); plt.close()

# F6 önem: bizim SHAP vs yazar SHAP
ours = pd.read_csv(R + "e23_decision_explain/ozellik_onemi.csv", index_col=0)["LGBM_ort_abs_SHAP"].sort_values(ascending=False).head(10)
auth = pd.read_csv(R + "e19_reproduce_authors/authors_shap_mean_abs.csv", index_col=0).iloc[:, 0].sort_values(ascending=False).head(10)
NAME = {"PHI_TERMAL_KLOR": "Bozunma oranı Φ", "DEGRADACAO_TERMICA_CLORO": "Bozunma oranı Φ", "HIST_N": "Bilinen geçmiş numune sayısı",
        "HIST_LAST_POS": "Son bilinen numune uygunsuz mu", "TMAX_EWMA": "Sıcaklık EWMA", "HIST_POS_RATE": "Geçmiş uygunsuzluk oranı",
        "LOG_DELTA_DIAS": "log(önceki numuneden gün)", "Desinfetante residual": "Serbest klor", "RAIN_14D": "14 günlük yağış",
        "HIST_DAYS_LAST_POS": "Son uygunsuzdan bu yana gün", "UMIDADE MÉDIA (%)": "Nem", "TAXA_HISTORICA_FALHAS_ZAPE": "ZAPE tarihsel hata oranı",
        "DELTA_DIAS_ZAPE": "Önceki numuneden gün", "TEMP_EWMA_REGIONAL": "Sıcaklık EWMA (yazar)", "CLORO_RESIDUAL_PREV": "Önceki numunenin kloru",
        "DECAIMENTO_MICROBIO_PREV": "Önceki uygunsuzluğun sönümü", "TEMP_LAG1_REGIONAL": "Önceki numune günü sıcaklığı", "ZAPE VOLUME": "Depo hacmi",
        "TEMP_DIFF_REGIONAL": "Sıcaklık farkı", "PRECIP_EWMA_REGIONAL": "Yağış EWMA (yazar)", "WET_DAYS_7D": "7 günde yağışlı gün"}
fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.2))
for ax, s, t, c in ((axs[0], auth, "(a) Yazarlar (103 özellik)", C[1]), (axs[1], ours, "(b) Bu çalışma (G5, gecikmeli bellek)", C[0])):
    s = s[::-1]
    ax.barh([NAME.get(i, i) for i in s.index], s.values, color=c, height=.6)
    ax.set_title(t, fontsize=8.2, color=INK, loc="left"); ax.set_xlabel("Ortalama |SHAP|"); ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(OUT + "f6_onem.png", dpi=200); plt.close()
print("ok")
