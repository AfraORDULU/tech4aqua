"""
Tech4Aqua - Script 03: Model Explainability via TreeSHAP
Mendeley Data Repository Package: Tech4Aqua (DOI: 10.17632/XXXXXXXXX.1)

Description:
Computes global and local Shapley Additive exPlanations (TreeSHAP) for the optimized LightGBM
classifier, producing the Beeswarm Summary plot and the Non-Linear Degradation Dependence plot.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import lightgbm as lgb
import shap
from sklearn.impute import SimpleImputer

warnings.filterwarnings('ignore')

def run_shap_analysis(output_dir="figures"):
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(os.path.dirname(__file__), "..", "01_Data", "Base_Tech4Aqua_Features_Avancadas.csv")
    df = pd.read_csv(csv_path)
    df = df[df['Target_Coliformes'].notnull()].reset_index(drop=True)
    
    y = df['Target_Coliformes'].astype(int).values
    sintomas = [
        'Bactérias coliformes', 'Escherichia coli (E. coli)', 'Enterococos',
        'Clostridium perfringens', 'Número de colónias a 22 ºC', 'Número de colónias a 37 ºC',
        'Target_Coliformes', 'Alvo_Coliformes', 'Y_BIN', 'DATA AMOSTRAGEM', 'FREGUESIA', 'ZAPE NOME'
    ]
    feat_cols = [c for c in df.columns if c not in sintomas and df[c].dtype in [np.float64, np.int64, float, int]]
    X = df[feat_cols].copy()
    
    imputer = SimpleImputer(strategy="median", keep_empty_features=True)
    X_imp = pd.DataFrame(imputer.fit_transform(X), columns=feat_cols)
    
    scale_pos = (len(y) - sum(y)) / sum(y)
    model = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, scale_pos_weight=scale_pos, random_state=42, verbose=-1)
    model.fit(X_imp.values, y)
    
    print("Computing TreeSHAP values...")
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_imp.values)
    sv = shap_values[1] if isinstance(shap_values, list) else shap_values
    
    # 1. Beeswarm Plot
    plt.figure(figsize=(10, 7))
    shap.summary_plot(sv, X_imp, max_display=15, show=False)
    plt.title("TreeSHAP Global Summary (Feature Importance & Directional Risk)", fontsize=12, fontweight='bold', pad=12)
    plt.tight_layout()
    p1 = os.path.join(output_dir, "shap_summary_beeswarm.png")
    plt.savefig(p1, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {p1}")
    
    # 2. Dependence Plot
    if 'DEGRADACAO_TERMICA_CLORO' in feat_cols:
        plt.figure(figsize=(9, 6))
        shap.dependence_plot('DEGRADACAO_TERMICA_CLORO', sv, X_imp, show=False)
        plt.title("TreeSHAP Dependence: Thermal-Chemical Degradation Ratio (Phi)", fontsize=12, fontweight='bold', pad=12)
        plt.tight_layout()
        p2 = os.path.join(output_dir, "shap_dependence_degradacao_cloro.png")
        plt.savefig(p2, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {p2}")

if __name__ == "__main__":
    run_shap_analysis()
