"""Vekil (proxy) testi: ozellikler numune turunu (rutin/sorusturma) ne kadar iyi
tahmin edebiliyor? Ve yalnizca 'sorusturma mi?' bilgisi uygunsuzlugu ne kadar
ayiriyor? Sonuc: results/f_son_asama/ozet/vekil_testi.csv"""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from lightgbm import LGBMClassifier
import src.final as F

import src.final as F2
d = F2.build_final_dataset()
y = d['y'].values
inv = d['META_IS_INVESTIGATION'].astype(int).values
rows = []
# 1) yalnizca numune turu bilgisi ile uygunsuzluk ayrimi
rows.append(dict(test='yalniz_numune_turu -> uygunsuzluk', ozellik_seti='-',
                 ROC_AUC=roc_auc_score(y, inv), PR_AUC=average_precision_score(y, inv),
                 pozitif_orani=y.mean()))
# 2) ozelliklerden numune turunu tahmin (ZAPE gruplu 5 kat, LGBM sabit ayar)
splits = [(tr, te) for _, tr, te in F.outer_splits(d, 'zape_gruplu', 0)]
for name, feats in F.FEATURE_SETS.items():
    p = np.full(len(d), np.nan)
    for tr, te in splits:
        m = LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=15,
                           min_child_samples=10, verbose=-1, random_state=0)
        m.fit(d.iloc[tr][feats], inv[tr]); p[te] = m.predict_proba(d.iloc[te][feats])[:, 1]
    k = ~np.isnan(p)
    rows.append(dict(test='ozellikler -> numune_turu', ozellik_seti=name,
                     ROC_AUC=roc_auc_score(inv[k], p[k]), PR_AUC=average_precision_score(inv[k], p[k]),
                     pozitif_orani=inv[k].mean()))
out = pd.DataFrame(rows); print(out.round(3).to_string(index=False))
out.to_csv('results/f_son_asama/ozet/vekil_testi.csv', index=False)
