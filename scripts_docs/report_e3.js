// TÜBİTAK 2209-A araştırma önerisi taslağı (Tech4Aqua) - sürüm 2
// Yapı, danışmanın istediği şablona (arkadaş taslağı) göre düzenlenmiştir.
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  AlignmentType, BorderStyle, ShadingType, ImageRun, LevelFormat, Footer, HeadingLevel,
  TableLayoutType } = require("docx");

const FONT = "Calibri", SZ = 19, SMALL = 17, BLUE = "1F4E79", HEAD_FILL = "D9E2F3", LABEL_FILL = "EEF3FA";
const FIG = "/home/claude/figs_e3/";
const OUTFILE = process.argv[2];
const J = JSON.parse(fs.readFileSync("/home/claude/e3_nums.json", "utf8"));

function runs(text, o = {}) {
  const out = [];
  for (const part of text.split(/(\*\*[^*]+\*\*)/)) {
    if (!part) continue;
    const b = part.startsWith("**"), it = !b && part.length > 2 && part.startsWith("_") && part.endsWith("_");
    out.push(new TextRun({ text: (b || it) ? part.slice(b ? 2 : 1, b ? -2 : -1) : part, bold: b || o.bold,
      italics: it || o.italics, font: FONT, size: o.size || SZ, color: o.color }));
  }
  return out;
}
const p = (t, o = {}) => new Paragraph({ children: runs(t, o), alignment: o.align || AlignmentType.JUSTIFIED,
  spacing: { after: o.after ?? 110, line: 264 }, keepNext: o.keepNext });
const h1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, bold: true, font: FONT, size: 26, color: BLUE })],
  spacing: { before: 260, after: 120 }, keepNext: true,
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "8EAADB", space: 2 } } });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, bold: true, font: FONT, size: 22, color: "2E74B5" })],
  spacing: { before: 200, after: 90 }, keepNext: true });
const bul = (t) => new Paragraph({ children: runs(t), numbering: { reference: "b", level: 0 },
  alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 252 } });
const cap = (t) => new Paragraph({ children: runs(t, { size: SMALL, bold: false }), alignment: AlignmentType.LEFT,
  spacing: { before: 80, after: 80 }, keepNext: true });
const figcap = (t) => new Paragraph({ children: runs(t, { size: SMALL }), alignment: AlignmentType.JUSTIFIED, spacing: { before: 40, after: 160 } });
const img = (file, w, h) => new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 80, after: 40 },
  children: [new ImageRun({ type: "png", data: fs.readFileSync(FIG + file), transformation: { width: w, height: h } })] });

const TW = 9241; // metin genişliği (DXA)
const border = { style: BorderStyle.SINGLE, size: 4, color: "B4C6E7" };
const borders = { top: border, bottom: border, left: border, right: border };
function cell(t, w, o = {}) {
  return new TableCell({ width: { size: w, type: WidthType.DXA }, borders,
    shading: o.fill ? { type: ShadingType.CLEAR, color: "auto", fill: o.fill } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ children: runs(t, { size: SMALL, bold: o.bold }), alignment: o.align || AlignmentType.LEFT })] });
}
function table(head, rows, widths, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, layout: TableLayoutType.FIXED,
    rows: [new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, widths[i], { fill: HEAD_FILL, bold: true })) }),
      ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], {
        fill: (o.labelCol && i === 0) ? LABEL_FILL : undefined, bold: o.labelCol && i === 0,
        align: (o.right || []).includes(i) ? AlignmentType.CENTER : AlignmentType.LEFT })) }))] });
}
const sp = () => new Paragraph({ children: [], spacing: { after: 60 } });

// ------------------------------------------------------------ RAPOR GÖVDESİ
const W = TW;
const children = [
  new Paragraph({ children: [new TextRun({ text: "Tech4Aqua - Üç Aşamalı Deney Raporu", bold: true, font: FONT, size: 32, color: BLUE })], spacing: { after: 40 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: "8EAADB", space: 4 } } }),
  p("Afra Ordulu, Nilüfer Öden | Danışman: Doç. Dr. Muhammet Emin Şahin | İzmir Bakırçay Üniversitesi, Bilgisayar Mühendisliği | Aralık 2026", { size: SMALL, align: AlignmentType.LEFT }),

  h1("Özet"),
  p("**Araştırma sorusu:** Küçük, gruplu ve zamansal yapıdaki bir içme suyu kalitesi verisinde derin modeller ve önceden eğitilmiş tablo modelleri, ağaç tabanlı temel modellere göre ne katıyor; hangi bilgi (klor, hava penceresi, bölge geçmişi) hangi doğrulama rejiminde işe yarıyor?"),
  p("Çalışma danışmanın önerdiği üç aşamada yürütüldü: (1) yazarların dört betiğinin yeniden üretilmesi ve kendi boru hattımızla aynı veride karşılaştırılması, (2) beş özellik grubunun artımlı eklendiği, beş modelin üç doğrulama rejiminde aynı ayar bütçesiyle karşılaştırıldığı ablasyon, (3) günlük hava serisi üzerinde 1D-CNN, kalibrasyon, sabit uyarı bütçesi ve özellik önemi analizleri. Veri 522 numune, 82 uygunsuz (pozitif oranı 0,157) ve 72 ZAPE'den oluşmaktadır."),
  bul("**Bilgi türü:** Bölge belleği (aynı bölgenin sonucu gelmiş önceki numuneleri) üç rejimin hepsinde en büyük kazancı sağlayan gruptur; tabakalı ve ileri zincirleme rejimlerinde çoğu modelde anlamlıdır (örneğin ileri zincirlemede LightGBM PR-AUC +0,216), ZAPE gruplu rejimde ise kazanç büyük ama güven aralıkları sıfırı içerir. Klor/bozunma oranları ve hava pencereleri yalnızca tek tük modelde küçük katkı verir; hidrolik vekiller (depo hacmi, nüfus) yeni yer ve gelecek senaryolarında başarıyı düşürür."),
  bul("**Model türü:** TabPFN, tabakalı ve ZAPE gruplu rejimlerde LightGBM/XGBoost ile istatistiksel olarak aynı düzeydedir ve en iyi kalibre olasılıkları üretir; ancak gelecek yıl testinde (ileri zincirleme) ağaç modellerinin anlamlı biçimde gerisinde kalır. Tablo 1D-CNN, bölgenin son numunelerini okuyan GRU ve günlük hava serisini okuyan 1D-CNN, ağaç modellerini hiçbir rejimde anlamlı biçimde geçmemiştir; GRU üç rejimde de anlamlı biçimde geridedir. Gelecek yıl testinde en yüksek PR-AUC'yi basit Lojistik Regresyon vermiştir (0,531; LightGBM 0,489, fark anlamlı değil)."),
  bul("**Yeniden üretim:** Yazarların sonuçları yeniden üretildi (ZAPE gruplu LightGBM: ROC-AUC 0,843, PR-AUC 0,614). Etiket düzeltmesi, aynı gün arındırması ve tekrarlı bölmelerle PR-AUC 0,529'a iner; laboratuvar gecikmesini dikkate alan bölge belleğiyle 0,613'e geri çıkar. Paylaşılan betiklerin yayımlanan özellik dosyasını birebir üretmediği ve SHAP betiğinin güncel kütüphanelerle çalışmadığı tespit edildi."),

  // ------------------------------------------------------------ AŞAMA 1
  h1("1. Aşama 1: Yazarların Sonuçlarının Yeniden Üretilmesi"),
  h2("1.1. Veri sürümü, 72/118 bölge ve 2004/2008 farkı"),
  p("Mendeley Data'daki veri setinin (de Castro Paula vd., 2026) 1. sürümü ile sayfadan indirilen 2. sürümün on dosyası (README, gereksinimler, dört veri ve dört betik dosyası) MD5 özetleriyle karşılaştırılmış ve tamamının birebir aynı olduğu görülmüştür; 2. sürüm yalnızca sayfa üst verisini değiştirmektedir. Bu nedenle aşağıdaki bütün sonuçlar iki sürüm için de geçerlidir."),
  p("Yazarların açıklamasındaki \"118 ZAPE, 2004-2025\" ifadesi ham kayıt dosyasının (Base_Revisada_Tech4Aqua.xlsx; 7.887 ölçüm satırı) tamamını tanımlar. Bu dosyada 118 ZAPE vardır ve ilk kayıt 2 Eylül 2004 tarihlidir; ancak 2004 yılında yalnızca 2 kayıt bulunur ve 2005-2007 arasında kayıt yoktur. Koliform ölçümü ise yalnızca 72 ZAPE'de ve 17 Ocak 2008'den itibaren yapılmıştır. Hedef değişken koliform olduğundan modellenen veri 72 ZAPE ve 2008-2025 dönemiyle sınırlıdır; 46 ZAPE yalnızca kimyasal parametre kayıtları içerir."),

  h2("1.2. Yazar betiklerinin çalıştırılması"),
  p("Dört betik, yazarların README dosyasındaki sırayla, değiştirilmeden çalıştırılmıştır. 02 numaralı betik yalnızca LightGBM'i çalıştırdığından, aynı betikteki XGBoost ve Rastgele Orman seçenekleri de çağrılmıştır (Tablo 1). Betiğin adı Optuna'dan söz etse de kodda hiperparametre araması yoktur; modeller sabit ayarlarla, tek bir bölmeyle (seed 42) ve 0,30 karar eşiğiyle değerlendirilir. 04 numaralı betikteki kronolojik test (eğitim ≤2022, test >2022; 130 test numunesi, 37 uygunsuz) LightGBM için ROC-AUC 0,825, duyarlılık 0,649 ve kesinlik 0,533 vermiştir."),
  cap("**Tablo 1.** Yazarların 02 betiğinin yayımlanan özellik dosyasıyla çıktıları (5 kat ortalaması, eşik 0,30)."),
  table(["Model", "Doğrulama", "ROC-AUC", "PR-AUC", "F1", "Recall"], J.t_yazar, [2200, 2241, 1200, 1200, 1200, 1200], { right: [2, 3, 4, 5] }),
  sp(),
  p("**Yeniden üretimde bulunan sorunlar:**"),
  bul("01 betiği yayımlanan özellik dosyasını birebir üretmez: betik 101 sütun üretirken yayımlanan dosyada 113 sütun vardır. Ay kodlamaları, yedi bayrak, iki etkileşim indeksi ve DEMANDA_CLORO_PROXY yalnızca yayımlanan dosyadadır. Klor değeri eksik 15 numunede betik termal-kimyasal bozunma oranını eksik kloru 0 kabul ederek hesaplar (medyan 211); yayımlanan dosyada bu hücreler boştur. Eksik klorlu 15 numunenin 12'si (%80) uygunsuzdur (dolu klorlu numunelerde %13,8); bu nedenle eksiklik başlı başına güçlü bir sinyaldir."),
  bul("Etiketleme \"<1\" gibi \"tespit edilmedi\" sonuçlarını pozitif sayar (işaret silinip 1 okunur). Bu nedenle yazarlarda 84, düzeltilmiş veride 82 uygunsuz numune vardır."),
  bul("03 (SHAP) betiği güncel scikit-learn ve LightGBM sürümleriyle hata verir (tamamen boş sütunların atılması ve özel karakterli sütun adları). İki satırlık en küçük düzeltmeyle çalıştırılmıştır; SHAP sıralamasında ilk dört özellik bozunma oranı, ZAPE tarihsel hata oranı, önceki numuneden geçen gün ve serbest klordur."),
  bul("04 (sızıntı denetimi) betiğinde beş vektörden yalnızca 1, 2 ve 5 uygulanmıştır; 2. vektörün çıktısı ölçülen değerden bağımsız olarak \"(100.0%) [PASS]\" yazar (ölçülen: 33/72)."),
  bul("Yazarların bölge belleği bir önceki numunenin sonucunu laboratuvar sonucunun gelip gelmediğine bakmadan kullanır; aynı belediyede aynı gün alınan numuneler eğitim ve testte birlikte bulunabilir."),

  h2("1.3. Aynı veride iki boru hattının adım adım karşılaştırılması"),
  p("Yazarların LightGBM ayarı ve 0,30 eşiği sabit tutularak farklar tek tek eklenmiştir (Tablo 2, Şekil 1). V0 yazarların sonucunu birebir yeniden üretir. Etiket düzeltmesi (V1) ve özellikle aynı belediye-gün arındırması ile 3 tohumlu tekrarlı bölmeler (V2), ZAPE gruplu PR-AUC'yi 0,614'ten 0,529'a düşürür. Yalnızca numune anında bilinen bilgilerin bırakılması (V3; 103 özellikten aynı laboratuvar raporuyla gelen fizikokimyasal panel ve ondan türetilen bayraklar çıkarılır, 31 özellik kalır) küçük bir düşüş daha getirir. Bölge belleği laboratuvar gecikmesine uygun hesaplandığında (V4; yalnızca sonucu en az 2 gün önce gelmiş numuneler) başarı 0,613'e geri çıkar. Yani yazarların başarısı büyük ölçüde gerçek bir sinyale (bölge geçmişi) dayanmaktadır; ancak tek bölmeli ve arındırmasız değerlendirme PR-AUC'yi yaklaşık 0,08 iyimser göstermektedir."),
  cap("**Tablo 2.** Yazar boru hattından bizim boru hattımıza adım adım geçiş (LightGBM, eşik 0,30; kat ortalaması)."),
  table(["Adım", "Değişiklik", "Rejim", "ROC-AUC", "PR-AUC", "F1", "Recall"], J.t_adim, [700, 3341, 1400, 950, 950, 950, 950], { right: [3, 4, 5, 6] }),
  sp(),
  img("f1_asama1.png", 600, 231),
  figcap("**Şekil 1.** Tablo 2'deki adımların ROC-AUC (a) ve PR-AUC (b) değerleri."),

  // ------------------------------------------------------------ AŞAMA 2
  h1("2. Aşama 2: Artımlı Özellik Ablasyonu"),
  h2("2.1. Kurulum"),
  p("**Özellik grupları** artımlı eklenmiştir: G1 temel 5 özellik (serbest klor, günlük en yüksek sıcaklık, yağış, nem, ay); G2 + klor ve bozunma oranları (Φ = T/(klor + 0,1), eksik klorda eksik bırakılır; partikül talep oranı; kritik ve sıfır klor bayrakları); G3 + yağış/sıcaklık pencereleri ve EWMA (numune gününden önceki 3, 7 ve 14 günlük yağış, 7 günde yağışlı gün sayısı, son yağıştan bu yana gün, 7 günlük ortalama sıcaklık, günlük seri üzerinde α = 0,5 ile yağış ve sıcaklık EWMA'sı; yalnızca D-1'e kadar); G4 + hidrolik vekiller (depo hacmi, nüfus, hacim/nüfus); G5 + bölge belleği (bilinen geçmiş numune sayısı, yumuşatılmış uygunsuzluk oranı, son bilinen numunenin sonucu, son numuneden ve son uygunsuzdan bu yana gün, geçmiş klor ortalaması, log(önceki numuneden gün)). Hava verisi Open-Meteo ERA5 günlük serisinden alınmıştır."),
  p("**Modeller:** Lojistik Regresyon, LightGBM, XGBoost, TabPFN v2 ve tablo 1D-CNN. Aşama 3'teki GRU da aynı çerçevede G5 grubunda çalıştırılmıştır (Bölüm 3.1). **Aynı ayar bütçesi:** her modele 4 aday ayar verilmiştir (LR: C ∈ {0,01; 0,1; 1; 10}; LightGBM: yaprak sayısı {7, 15} × yaprakta en az örnek {15, 30}; XGBoost: derinlik {2, 4} × en az çocuk ağırlığı {1, 5}; TabPFN: topluluk sayısı {2, 4} × softmax sıcaklığı {0,9; 0,75}; 1D-CNN: tur sayısı {50, 150} × ağırlık azaltma {0,001; 0,01}; GRU: dizi uzunluğu {4, 16} × tur sayısı {100, 200}). Ayar, eğitim verisi içinde dış rejimi taklit eden **3 katlı iç doğrulamayla** (tabakalı / ZAPE gruplu + arındırma / son üç eğitim yılı) PR-AUC'ye göre seçilmiş ve model tüm eğitim verisiyle yeniden eğitilmiştir. F1 ve Recall için eşik, seçilen ayarın iç doğrulama tahminlerinde F1'i en büyüten değerdir; test verisine bakılmaz. (İlk sürümde tek iç bölme kullanılmıştı; o sonuçlar results/e20_tek_ic_bolme_arsiv klasöründe saklanmıştır.)"),
  p("**Rejimler:** (1) Tabakalı 5 kat (gözetim; aynı bölgenin numuneleri eğitimde de bulunabilir); (2) ZAPE gruplu 5 kat + aynı belediye-gün arındırması (yeni yer); (3) ileri zincirleme (gelecek): 2015-2025 arasındaki her yıl, yalnızca önceki yıllarla eğitilen modelle test edilir (373 test numunesi, 64 uygunsuz, pozitif oranı 0,172). Tabakalı ve gruplu rejimler 2 tohumla tekrarlanmıştır. Güven aralıkları ZAPE düzeyinde 2.000 yeniden örneklemeli bootstrap ile hesaplanmıştır; PR-AUC için rastgele bir modelin düzeyi pozitif oranıdır (tabakalı ve gruplu 0,157; ileri zincirleme 0,172). Aşama 2'de 75 (5 grup × 5 model × 3 rejim), Aşama 3 ile birlikte toplam 96 kombinasyon çalıştırılmıştır."),

  h2("2.2. Sonuçlar"),
  p("Tablo 3 ve Şekil 2 PR-AUC değerlerini, Tablo 4 en geniş özellik grubunda (G5) bütün ölçütleri vermektedir. Bütün kombinasyonların ROC-AUC, PR-AUC, F1, Recall, Precision, Brier değerleri ve güven aralıkları ekteki ozet.csv dosyasındadır."),
  cap("**Tablo 3.** PR-AUC (test dışı tahminler; kalın: satırdaki en yüksek). Rastgele model düzeyi: tabakalı ve gruplu 0,157, ileri zincirleme 0,172."),
  table(["Rejim", "Özellik grubu", "Lojistik R.", "LightGBM", "XGBoost", "TabPFN", "1D-CNN"], J.t_pr, [1350, 2141, 1150, 1150, 1150, 1150, 1150], { right: [2, 3, 4, 5, 6] }),
  sp(),
  img("f2_ablasyon.png", 600, 231),
  figcap("**Şekil 2.** Özellik grupları artımlı eklendikçe PR-AUC; kesikli çizgi pozitif oranıdır."),
  cap("**Tablo 4.** G5 (bütün gruplar) ile ölçütler; PR-AUC yanında ZAPE düzeyinde %95 bootstrap güven aralığı. GRU satırı Aşama 3'tendir."),
  table(["Rejim", "Model", "ROC-AUC", "PR-AUC [%95 GA]", "F1", "Recall", "Brier"], J.t_g5, [1450, 1450, 1000, 2041, 1100, 1100, 1100], { right: [2, 3, 4, 5, 6] }),
  sp(),
  cap("**Tablo 5.** Her grubun bir önceki gruba göre PR-AUC kazancı (aynı model, aynı rejim). ↑ / ↓: eşleştirilmiş ZAPE bootstrap %95 güven aralığı sıfırı içermiyor."),
  table(["Rejim", "Eklenen grup", "Lojistik R.", "LightGBM", "XGBoost", "TabPFN", "1D-CNN"], J.t_inc, [1350, 2141, 1150, 1150, 1150, 1150, 1150], { right: [2, 3, 4, 5, 6] }),
  sp(),
  p("**Hangi bilgi hangi rejimde işe yarıyor?**"),
  bul("**Bölge belleği (G5)** her rejimde ve her modelde en büyük kazancı verir. Tabakalı rejimde LR +0,164, LightGBM +0,118, XGBoost +0,110 ve 1D-CNN +0,182; ileri zincirlemede LR +0,250, LightGBM +0,216, XGBoost +0,174 ve TabPFN +0,153 (hepsi anlamlı). ZAPE gruplu rejimde kazanç +0,13 ile +0,22 arasındadır ama bölge sayısı az olduğundan güven aralıkları sıfırı içerir. Bu, bir bölgenin yakın geçmişindeki uygunsuzluğun en güçlü öncül olduğunu gösterir. Önceki ara raporumuzda (E16) gösterildiği gibi bu kazancın bir kısmı rutin ve soruşturma numunelerinin ayrışmasından gelir."),
  bul("**Klor ve bozunma oranları (G2)** ağaç modellerinde küçük bir katkı sağlar (anlamlı yalnız ZAPE gruplu XGBoost'ta, +0,044); ileri zincirlemede katkı yoktur, LR'de anlamlı kayıp vardır (-0,188)."),
  bul("**Hava pencereleri ve EWMA (G3)** yalnızca ZAPE gruplu LightGBM'de anlamlı bir kazanç verir (+0,061); diğer model ve rejimlerde fark küçüktür, ileri zincirlemede TabPFN'de anlamlı kayıp vardır (-0,045)."),
  bul("**Hidrolik vekiller (G4)** yalnızca tabakalı rejimde (aynı bölge eğitimde varken) PR-AUC'yi artırma eğilimindedir; ZAPE gruplu rejimde beş modelin hepsinde düşürür (-0,013 ile -0,088), ileri zincirlemede LightGBM'de anlamlı biçimde düşürür (-0,045). Bu değişkenler yalnızca bölgeye ait sabit değerlerdir ve %38 eksiktir; tabakalı rejimde bölgeyi tanımaya yarayıp genellenmemektedir."),
  bul("**Rejim farkı:** Aynı model ve özelliklerle tabakalı doğrulama ZAPE gruplu doğrulamadan belirgin biçimde iyimserdir (G1 LightGBM 0,488'e karşı 0,426; G5 XGBoost 0,691'e karşı 0,599). Gelecek yılı tahmin etmek en zor senaryodur; burada en yüksek PR-AUC'yi Lojistik Regresyon verir (G5 0,531; G1 0,461)."),
  p("**Hangi model?** Her model LightGBM ile aynı grup ve rejimde eşleştirilmiş bootstrap ile karşılaştırılmıştır (model_vs_agac.csv). TabPFN tabakalı ve ZAPE gruplu rejimlerde hiçbir grupta LightGBM'den anlamlı biçimde farklı değildir; ileri zincirlemede G3 ve G5 gruplarında anlamlı biçimde geridedir (G5: TabPFN - LightGBM -0,112; TabPFN - XGBoost -0,099). G1-G5 gruplarında XGBoost ile LightGBM arasında anlamlı fark yoktur. Lojistik Regresyon tabakalı rejimde bütün gruplarda anlamlı biçimde geridedir, ileri zincirlemede ise hiçbir grupta geride değildir (G5'te +0,042, anlamlı değil). Tablo 1D-CNN 15 karşılaştırmanın 8'inde anlamlı biçimde geridedir, hiçbirinde önde değildir."),

  h2("2.3. Numuneler arası gün farkı ve tekrar numune etkisi"),
  p("Aynı ZAPE'de ardışık numuneler arasındaki gün farkı Tablo 6 ve Şekil 3'te verilmiştir. Rutin numuneler neredeyse sabit aralıkla alınır (medyan 63 gün, çeyrekler 56-63; yalnızca %0,3'ü 14 gün içinde). Soruşturma numunelerinin ise %37,3'ü önceki numuneden sonraki 14 gün içinde alınmıştır; bunlar büyük ölçüde uygunsuz bir sonucun ardından yapılan tekrar numuneleridir. Uygunsuz bir sonuçtan sonraki 14 gün içinde aynı bölgeden alınan 17 numunenin %76,5'i yine uygunsuzdur; uygun bir sonuçtan sonraki 14 gün içinde alınan 9 numunenin hiçbiri uygunsuz değildir (Tablo 7)."),
  cap("**Tablo 6.** Aynı ZAPE'de önceki numuneden bu yana geçen gün (her bölgenin ilk numunesi hariç)."),
  table(["Alt küme", "n", "Medyan gün", "Çeyrekler", "≤7 gün (%)", "≤14 gün (%)", "≤30 gün (%)"], J.t_gap, [1641, 900, 1300, 1300, 1300, 1400, 1400], { right: [1, 2, 3, 4, 5, 6] }),
  sp(),
  img("f3_gun_farki.png", 450, 257),
  figcap("**Şekil 3.** Rutin ve soruşturma numunelerinde önceki numuneden bu yana geçen gün dağılımı."),
  cap("**Tablo 7.** Önceki numunenin sonucuna ve aradan geçen süreye göre uygunsuzluk oranı."),
  table(["En fazla gün", "Önceki sonuç", "n", "Uygunsuzluk (%)"], J.t_cond, [2300, 2300, 2300, 2341], { right: [2, 3] }),
  sp(),
  p("Tekrar numunelerin tabakalı doğrulamayı ne kadar iyimser gösterdiğini ölçmek için, her test numunesiyle aynı ZAPE'de ±14 veya ±30 gün içinde alınmış numuneler eğitimden çıkarılmıştır (Tablo 8). Eğitimden yalnızca %2,0 (14 gün) ve %3,5 (30 gün) numune çıkmakta, PR-AUC en fazla 0,02 düşmektedir (G5 LightGBM: 0,679 → 0,658). Dolayısıyla tabakalı ve gruplu rejimler arasındaki büyük fark kısa aralıklı tekrar numunelerinden değil, aynı bölgenin uzun dönemli numunelerinin eğitimde bulunmasından kaynaklanmaktadır."),
  cap("**Tablo 8.** Tabakalı 5 katlı doğrulamada zaman tamponu (3 tohum; sabit ayar)."),
  table(["Özellik grubu", "Model", "Tampon (gün)", "Eğitimden çıkan (%)", "ROC-AUC", "PR-AUC"], J.t_tampon, [2141, 1500, 1300, 1700, 1300, 1300], { right: [2, 3, 4, 5] }),
  sp(),

  // ------------------------------------------------------------ AŞAMA 3
  h1("3. Aşama 3: Hava Penceresiyle 1D-CNN ve Karar Odaklı Değerlendirme"),
  h2("3.1. Günlük hava serisi üzerinde 1D-CNN"),
  p("Her numune için numune gününden önceki 30 günün (D-30 ... D-1; numune günü ve sonrası kullanılmaz) günlük yağış, en yüksek sıcaklık ve ortalama sıcaklık serisi oluşturulmuştur (Open-Meteo tarihsel arşivi, ERA5; belediye noktası). 1D-CNN bu üç kanallı seriyi iki evrişim katmanı (16 kanal, çekirdek 3) ve global ortalama havuzlamayla okur; çıktı numunenin statik özellikleriyle birleştirilip 32 nöronlu bir katmandan geçirilir. Pencere uzunluğu (14 veya 30 gün) ve ağırlık azaltma, Aşama 2 ile aynı 4 adaylı ayar bütçesinin parçasıdır; iç doğrulama 62 bölmenin 35'inde 30 günü, 27'sinde 14 günü seçmiştir. Karşılaştırma için aynı ham seri ağaç modellerine düz tablo olarak da verilmiştir. W3: G2 + ham pencere; W5: G2 + hidrolik + bölge belleği + ham pencere."),
  cap("**Tablo 9.** Hava penceresi: el yapımı özellikler (G3/G5) ile ham 30 günlük seri (W3/W5)."),
  table(["Rejim", "Model ve girdi", "ROC-AUC", "PR-AUC [%95 GA]", "F1", "Recall"], J.t_wcnn, [1350, 3191, 1000, 1900, 900, 900], { right: [2, 3, 4, 5] }),
  sp(),
  img("f4_pencere_cnn.png", 600, 215),
  figcap("**Şekil 4.** Her rejimde el yapımı pencereli en iyi ağaç modeli, ham seriyle en iyi ağaç modeli ve ham seriyle 1D-CNN (PR-AUC)."),
  cap("**Tablo 10.** Eşleştirilmiş ZAPE bootstrap ile PR-AUC farkları (fark ve %95 güven aralığı): hava penceresi 1D-CNN, TabPFN ve GRU."),
  table(["Rejim", "Karşılaştırma", "Girdi", "Fark", "%95 GA"], J.t_wvs, [1500, 2800, 1841, 1300, 1800], { right: [3, 4] }),
  sp(),
  p("Bellek olmadan hava serisini okuyan 1D-CNN, el yapımı pencereli ağaç modellerinin üç rejimde de anlamlı biçimde gerisindedir (örneğin ZAPE gruplu: 0,345'e karşı LightGBM 0,507). Bölge belleği eklendiğinde fark kapanır ve hiçbir rejimde anlamlı değildir; ileri zincirlemede 1D-CNN (0,497) ağaçlarla aynı düzeydedir (LightGBM G5 0,489; fark +0,008, güven aralığı -0,086 / +0,108). Ağaç modellerine ham seri verilmesi de el yapımı özelliklerden belirgin biçimde iyi sonuç vermemiştir."),
  p("**Bölge dizisini okuyan GRU.** Hocanın önerdiği \"bölgenin son k numunesi için GRU\" bu aşamada Aşama 2 ile aynı rejimler ve aynı ayar bütçesiyle çalıştırılmıştır. GRU, bölgede sonucu en az 2 gün önce bilinen son k numuneyi (k ∈ {4, 16}; her adımda klor, sıcaklık, yağış, nem, ay ve sonuç) sırasıyla okur; bugünkü numune için G5 statik özelliklerini kullanır (src/sequence.py). PR-AUC: tabakalı 0,578, ZAPE gruplu 0,433, ileri zincirleme 0,368. Üç rejimde de LightGBM ve XGBoost'un anlamlı biçimde gerisindedir (örneğin ZAPE gruplu GRU - LightGBM -0,160; Tablo 10). Yani bölge geçmişini el yapımı özetlerle vermek, dizi olarak okutmaktan daha iyi sonuç vermektedir."),

  h2("3.2. Kalibrasyon ve Brier skoru"),
  p("Test dışı olasılıkların güvenilirliği 10 eşit doluluklu kutuyla ölçülmüştür (Tablo 11, Şekil 5). TabPFN tabakalı ve ZAPE gruplu rejimlerde en düşük beklenen kalibrasyon hatasını (ECE 0,022 ve 0,073) ve en düşük Brier skorunu (0,075 ve 0,092) verir. Sınıf ağırlıklı eğitilen Lojistik Regresyon ve 1D-CNN riski sistematik olarak abartır (ZAPE gruplu rejimde ortalama tahmin 0,37-0,43; gerçek oran 0,157). İleri zincirlemede en düşük ECE XGBoost'ta (0,077), en düşük Brier hava penceresi 1D-CNN'indedir (0,126)."),
  cap("**Tablo 11.** Kalibrasyon (ECE, 10 kutu) ve Brier skoru."),
  table(["Rejim", "Model (grup)", "ECE", "Brier", "Ort. tahmin", "Gerçek oran"], J.t_cal, [1500, 2741, 1250, 1250, 1250, 1250], { right: [2, 3, 4, 5] }),
  sp(),
  img("f5_kalibrasyon.png", 330, 280),
  figcap("**Şekil 5.** ZAPE gruplu rejimde güvenilirlik eğrileri (G5 / W5). Kesikli çizgi mükemmel kalibrasyondur."),

  h2("3.3. Sabit uyarı bütçesinde yakalama oranı"),
  p("Su idaresinin numunelerin yalnızca en riskli %20'sine alarm verebildiği varsayılmıştır (Tablo 12). ZAPE gruplu rejimde eğitimsiz klor sıralaması 82 uygunsuz numunenin 27'sini (%33) yakalarken TabPFN 58'ini (%71), LightGBM ve XGBoost 55'ini (%67) yakalar. Rutin numunelerde ise klor sıralaması 25 uygunsuzun 16'sını (%64) yakalar ve hiçbir model bunu geçemez (en iyi %60). İleri zincirlemede rutin test kümesinde yalnızca 7 uygunsuz numune bulunduğundan bu alt grup yorumlanamaz."),
  cap("**Tablo 12.** En riskli %20'ye alarm verildiğinde yakalanan uygunsuz numuneler."),
  table(["Rejim", "Sıralama", "Tümü", "Rutin", "Alarm sayısı"], J.t_alarm, [1500, 2841, 1800, 1800, 1300], { right: [2, 3, 4] }),
  sp(),

  h2("3.4. SHAP ve permütasyon önemi; yazarlarla karşılaştırma"),
  p("LightGBM için tüm veride TreeSHAP (yazarların 03 betiğiyle aynı kurulum) ve ZAPE gruplu test katlarında permütasyon önemi (PR-AUC düşüşü; LightGBM, LR ve TabPFN) hesaplanmıştır (Şekil 6; ayrıntılar ozellik_onemi.csv). İki çalışmada da ilk sıralar klordan türetilen bozunma oranı ve bölge geçmişidir; yazarların bulgusu bu açıdan doğrulanmıştır. Farklar şunlardır: (i) bizde bölge geçmişi tek bir hata oranı yerine bilinen numune sayısı ve son numunenin sonucu olarak öne çıkar; permütasyon öneminde TabPFN ve LR için en önemli özellik bunlardır; (ii) bozunma oranı Φ sabit sıcaklıkta klorun tekdüze bir dönüşümü olduğundan klorla aynı bilgiyi taşır; Lojistik Regresyon'da Φ'nin permütasyon önemi sıfıra yakındır, yani sıcaklık-klor etkileşimi olarak yorumlanması için ek kanıt gerekir; (iii) hidrolik vekillerin ağaç modellerindeki SHAP önemi sıfırdır."),
  img("f6_onem.png", 600, 246),
  figcap("**Şekil 6.** Ortalama |SHAP| ile ilk 10 özellik: (a) yazarların yayımlanan dosyadaki 103 özellikli modeli, (b) bu çalışmanın G5 LightGBM modeli."),

  // ------------------------------------------------------------ SONUÇ
  h1("4. Sonuç ve Sınırlılıklar"),
  p("Bu veride önceden eğitilmiş tablo modeli (TabPFN) ve derin modeller (tablo 1D-CNN, bölge dizisi GRU, hava serisi 1D-CNN), aynı ayar bütçesi verildiğinde ağaç tabanlı temel modelleri hiçbir rejimde anlamlı biçimde geçmemektedir. TabPFN'in katkısı başarı değil, kalibrasyondur: aynı bölge ve yeni bölge senaryolarında en güvenilir risk yüzdelerini üretir; gelecek yıl senaryosunda ise ağaçların gerisinde kalır. Derin modeller bellek olmadan belirgin biçimde zayıftır; hava serisi 1D-CNN'i bellekle birlikte ağaçlarla aynı düzeye gelir, GRU ise gelmez. Gelecek yıl senaryosunda en yüksek PR-AUC'yi basit Lojistik Regresyon verir; küçük ve zamanla değişen veride basit modellerin dayanıklı olduğunu gösterir. Bilgi türleri açısından en büyük ve en tutarlı katkı bölge belleğidir; klor ve bozunma oranları ile hava pencereleri küçük ve tutarsız katkı verir; hidrolik vekiller yalnızca aynı bölgeler eğitimde varken yardımcı olur, yeni yer ve gelecek senaryolarında zarar verir."),
  p("**Sınırlılıklar:** (1) Veri küçüktür (82 uygunsuz; rutin numunelerde 25) ve güven aralıkları geniştir. (2) Ayar bütçesi model başına 4 adayla sınırlıdır; tabakalı ve gruplu rejimler 2 tohumla tekrarlanmıştır. (3) Bölge belleği kazancının bir kısmı soruşturma bağlamını yansıtır (E16). (4) İleri zincirlemede 2025 yılının tamamı soruşturma numunesidir; F1 ve Recall eşikleri son eğitim yılında seçildiğinden kararsızdır. (5) Hava verisi belediye merkezi için ERA5 yeniden analizidir, bölge düzeyinde değildir."),

  h1("5. Yeniden Üretim"),
  p("Bütün kod ve sonuçlar GitHub deposundadır (github.com/AfraORDULU/tech4aqua, afra-dev dalı). TabPFN için TABPFN_MODEL_PATH ortam değişkeni model dosyasını göstermelidir. Komutlar (sonuçlar results/ altındaki aynı adlı klasörlere yazılır):"),
  ...["python -m experiments.e19_reproduce_authors      (Aşama 1)",
      "python -m experiments.e20_feature_ablation       (Aşama 2, modeller)",
      "python -m experiments.e20_summarize              (Aşama 2, özet ve bootstrap)",
      "python -m experiments.e21_repeat_samples         (Aşama 2, tekrar numune)",
      "python -m experiments.e22_weather_window_cnn     (Aşama 3, hava penceresi CNN)",
      "python -m experiments.e23_decision_explain       (Aşama 3, kalibrasyon, uyarı, önem)"]
    .map(t => new Paragraph({ children: [new TextRun({ text: t, font: "Consolas", size: SMALL })], spacing: { after: 20 }, indent: { left: 360 } })),
  h1("Kaynaklar"),
  ...[
    "Chen, T., Guestrin, C. 2016. “XGBoost: A scalable tree boosting system”, Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. DOI: 10.1145/2939672.2939785.",
    "de Castro Paula, R., Sakurada, L., Varanda, M. J., Leitão, P., Soares, J., Teixeira, C. 2026. “Tech4Aqua: Multiparametric physicochemical and meteorological dataset with domain-driven feature engineering for microbiological water quality early warning in Northern Portuguese reservoirs”, Mendeley Data, sürüm 1. DOI: 10.17632/wsdv84866b.1.",
    "Efron, B., Tibshirani, R. J. 1993. An Introduction to the Bootstrap. Chapman & Hall, New York.",
    "Guo, C., Pleiss, G., Sun, Y., Weinberger, K. Q. 2017. “On calibration of modern neural networks”, Proceedings of the 34th International Conference on Machine Learning, PMLR 70, 1321-1330.",
    "Hersbach, H., Bell, B., Berrisford, P. vd. 2020. “The ERA5 global reanalysis”, Quarterly Journal of the Royal Meteorological Society, 146 (730), 1999-2049. DOI: 10.1002/qj.3803.",
    "Hollmann, N., Müller, S., Purucker, L., Krishnakumar, A., Körfer, M., Hoo, S. B., Schirrmeister, R. T., Hutter, F. 2025. “Accurate predictions on small data with a tabular foundation model”, Nature, 637 (8045), 319-326. DOI: 10.1038/s41586-024-08328-6.",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., Liu, T.-Y. 2017. “LightGBM: A highly efficient gradient boosting decision tree”, Advances in Neural Information Processing Systems 30, 3146-3154.",
    "Lundberg, S. M., Lee, S.-I. 2017. “A unified approach to interpreting model predictions”, Advances in Neural Information Processing Systems 30, 4765-4774.",
    "Roberts, D. R., Bahn, V., Ciuti, S. vd. 2017. “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure”, Ecography, 40 (8), 913-929. DOI: 10.1111/ecog.02881.",
    "Saito, T., Rehmsmeier, M. 2015. “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets”, PLOS ONE, 10 (3), e0118432. DOI: 10.1371/journal.pone.0118432.",
  ].map(t => new Paragraph({ children: runs(t, { size: SMALL + 1 }), alignment: AlignmentType.LEFT, indent: { left: 360, hanging: 360 }, spacing: { after: 70 } })),
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: SZ } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: BLUE }, paragraph: { spacing: { before: 260, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 22, bold: true, color: "2E74B5" }, paragraph: { spacing: { before: 200, after: 90 }, keepNext: true, outlineLevel: 1 } },
    ] },
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 400, hanging: 240 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1219, bottom: 1134, left: 1361, right: 1304 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: "Tech4Aqua | Üç Aşamalı Deney Raporu", font: FONT, size: 16, color: "595959" })] })] }) },
    children }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUTFILE, b); console.log("ok"); });
