import pandas as pd, json, numpy as np
R="/home/claude/tech4aqua/results/"
f=lambda v,d=3: ("—" if pd.isna(v) else f"{v:.{d}f}".replace(".",","))
J={}
a=pd.read_csv(R+"e19_reproduce_authors/adim_adim.csv")
J["t_adim"]=[[r.adim.split(" ")[0], " ".join(r.adim.split(" ")[1:]), "Tabakalı" if r.rejim=="stratified" else "ZAPE gruplu", f(r.kat_ort_ROC_AUC), f(r.kat_ort_PR_AUC), f(r.kat_ort_F1), f(r.kat_ort_Recall)] for r in a.itertuples()]
b=pd.read_csv(R+"e19_reproduce_authors/authors_02_all_models_published_csv.csv")
MN={"lightgbm":"LightGBM","xgboost":"XGBoost","rf":"Rastgele Orman"}
J["t_yazar"]=[[MN[r.model],"Tabakalı" if r.cv=="stratified" else "Mekânsal gruplu",f(r.auc_roc),f(r.pr_auc),f(r.f1),f(r.recall)] for r in b.itertuples()]
o=pd.read_csv(R+"e20_feature_ablation/ozet.csv")
REG={"tabakali":"Tabakalı","zape_gruplu":"ZAPE gruplu","ileri_zincir":"İleri zincirleme"}
GN={"G1_temel5":"G1 temel 5","G2_klor_bozunma":"G2 + klor/bozunma","G3_hava_pencere":"G3 + hava penceresi","G4_hidrolik":"G4 + hidrolik","G5_bolge_bellegi":"G5 + bölge belleği"}
M=["LR","LGBM","XGB","TABPFN","CNN1D"]
rows=[]
for reg in REG:
    for g in GN:
        d=o[(o.rejim==reg)&(o.grup==g)].set_index("model")
        vals=[d.loc[m,"PR_AUC"] for m in M]; best=int(np.argmax(vals))
        rows.append([REG[reg] if g=="G1_temel5" else "", GN[g]]+[("**"+f(v)+"**" if i==best else f(v)) for i,v in enumerate(vals)])
J["t_pr"]=rows
rows=[]
MNM={"LR":"Lojistik R.","LGBM":"LightGBM","XGB":"XGBoost","TABPFN":"TabPFN","CNN1D":"1D-CNN","GRU":"GRU (bölge dizisi)"}
for reg in REG:
    for m in M+["GRU"]:
        r=o[(o.rejim==reg)&(o.grup=="G5_bolge_bellegi")&(o.model==m)].iloc[0]
        rows.append([REG[reg] if m=="LR" else "", MNM[m], f(r.ROC_AUC), f"{f(r.PR_AUC)} [{f(r.PR_AUC_lo,2)}–{f(r.PR_AUC_hi,2)}]", f(r.F1), f(r.Recall), f(r.Brier)])
J["t_g5"]=rows
J["base"]={REG[k]:f(o[o.rejim==k].pozitif_orani.iloc[0]) for k in REG}
inc=pd.read_csv(R+"e20_feature_ablation/artimli_kazanc.csv"); inc=inc[inc.metrik=="PR_AUC"]
rows=[]
for reg in REG:
    for g in list(GN)[1:]:
        d=inc[(inc.rejim==reg)&(inc.eklenen==g)].set_index("model")
        cell=[]
        for m in M:
            r=d.loc[m]; s=("+" if r.point>0 else "")+f(r.point)
            if r.ci_low>0: s+=" ↑"
            elif r.ci_high<0: s+=" ↓"
            cell.append(s)
        rows.append([REG[reg] if g=="G2_klor_bozunma" else "", GN[g]]+cell)
J["t_inc"]=rows
gp=pd.read_csv(R+"e21_repeat_samples/gun_farki_dagilimi.csv")
NM={"tum":"Tümü","rutin":"Rutin","sorusturma":"Soruşturma","uygunsuz":"Uygunsuz","uygun":"Uygun"}
J["t_gap"]=[[NM[r.alt_kume],str(int(r.n_onceki_var)),f(r.medyan_gun,0),f"{f(r.q25,0)}–{f(r.q75,0)}",f(r._7,1),f(r._8,1),f(r._9,1)] for r in gp.itertuples()]
cd=pd.read_csv(R+"e21_repeat_samples/onceki_sonuca_gore.csv")
J["t_cond"]=[[str(r.pencere_gun),{"1":"Uygunsuz","0":"Uygun"}.get(str(r.onceki_sonuc),"Herhangi"),str(int(r.n)),f(r.uygunsuzluk_orani*100,1)] for r in cd.itertuples()]
tb=pd.read_csv(R+"e21_repeat_samples/tampon_cv.csv")
J["t_tampon"]=[[GN[r.grup],MNM[r.model],str(r.tampon_gun),f(r._6,1),f(r.ROC_AUC),f(r.PR_AUC)] for r in tb.itertuples()]
rows=[]
for reg in REG:
    for g,mm,lab in [("G3_hava_pencere","LGBM","LightGBM, el yapımı pencere (G3)"),("G3_hava_pencere","XGB","XGBoost, el yapımı pencere (G3)"),("W3_pencere","XGB","XGBoost, ham 30 gün (W3)"),("W3_pencere","WCNN","1D-CNN, ham 30 gün (W3)"),
                     ("G5_bolge_bellegi","LGBM","LightGBM, el yapımı + bellek (G5)"),("G5_bolge_bellegi","XGB","XGBoost, el yapımı + bellek (G5)"),("W5_pencere_bellek","XGB","XGBoost, ham 30 gün + bellek (W5)"),("W5_pencere_bellek","WCNN","1D-CNN, ham 30 gün + bellek (W5)")]:
        r=o[(o.rejim==reg)&(o.grup==g)&(o.model==mm)].iloc[0]
        rows.append([REG[reg] if lab.startswith("LightGBM, el yapımı pencere") else "", lab, f(r.ROC_AUC), f"{f(r.PR_AUC)} [{f(r.PR_AUC_lo,2)}–{f(r.PR_AUC_hi,2)}]", f(r.F1), f(r.Recall)])
J["t_wcnn"]=rows
v=pd.read_csv(R+"e20_feature_ablation/model_vs_agac.csv")
v=v[(v.metrik=="PR_AUC")&v.grup.str.contains(" vs ")]
J["t_wvs"]=[[REG[r.rejim], r.karsilastirma.replace("WCNN","1D-CNN (pencere)").replace("GRU","GRU (dizi)").replace("TABPFN","TabPFN").replace("XGB","XGBoost").replace("LGBM","LightGBM"), r.grup.replace("_pencere_bellek","").replace("_bolge_bellegi","").replace("_hava_pencere","").replace("_pencere",""), ("+" if r.point>0 else "")+f(r.point), f"{f(r.ci_low)} / {f(r.ci_high)}"] for r in v.itertuples()]
cal=pd.read_csv(R+"e23_decision_explain/kalibrasyon.csv")
GG={"G5_bolge_bellegi":"G5","W5_pencere_bellek":"W5","G1_temel5":"G1"}
MNM["WCNN"]="1D-CNN (pencere)"
J["t_cal"]=[[REG[r.rejim] if (i==0 or cal.rejim.iloc[i-1]!=r.rejim) else "", f"{MNM[r.model]} ({GG[r.grup]})", f(r.ECE), f(r.Brier), f(r.ort_tahmin), f(r.gercek_oran)] for i,r in enumerate(cal.itertuples())]
al=pd.read_csv(R+"e23_decision_explain/uyari_butcesi.csv"); al=al[al.butce==0.2]
rows=[]
for reg in REG:
    d=al[al.rejim==reg]
    for i,(m,g) in enumerate([("Egitimsiz klor",None),("LR","G5_bolge_bellegi"),("LGBM","G5_bolge_bellegi"),("XGB","G5_bolge_bellegi"),("TABPFN","G5_bolge_bellegi"),("CNN1D","G5_bolge_bellegi"),("GRU","G5_bolge_bellegi"),("WCNN","W5_pencere_bellek")]):
        t=d[(d.model==m)&(d.alt_kume=="Tumu")]; t=t[t.grup.isna()] if g is None else t[t.grup==g]
        u=d[(d.model==m)&(d.alt_kume=="Rutin")]; u=u[u.grup.isna()] if g is None else u[u.grup==g]
        t,u=t.iloc[0],u.iloc[0]
        rows.append([REG[reg] if i==0 else "", "Eğitimsiz klor sıralaması" if g is None else f"{MNM[m]} ({GG[g]})", f"{int(t.yakalanan)}/{int(t.toplam_uygunsuz)} (%{f(t.yakalama_orani*100,0)})", f"{int(u.yakalanan)}/{int(u.toplam_uygunsuz)} (%{f(u.yakalama_orani*100,0)})", str(int(t.uyari))])
J["t_alarm"]=rows
im=pd.read_csv(R+"e23_decision_explain/ozellik_onemi.csv",index_col=0)
J["imp"]=im.round(3).reset_index().rename(columns={"index":"f"}).to_dict("records")
json.dump(J,open("/home/claude/e3_nums.json","w"),ensure_ascii=False,indent=0)
print({k:len(v) for k,v in J.items() if isinstance(v,list)})
print(J["t_gap"][:2]); print(J["t_tampon"][:2])
