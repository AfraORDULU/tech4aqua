"""Bölümün bitirme projesi rapor şablonunu (3_bitirmeprojesiraporformati) doldurur.

Girdi : docs/bitirme_raporu/sablon.docx (bölüm şablonu), docs/bitirme_raporu/icerik.json
Çıktı : docs/bitirme_raporu/Tech4Aqua_Bitirme_Projesi_Raporu.docx
İçindekiler ve dizinlerdeki sayfa numaraları, belge LibreOffice ile PDF'e çevrilip
başlıkların bulunduğu sayfalar okunarak doldurulur (iki geçiş).
Çalıştırma: python3 -m experiments.f_tez_docx
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html import escape

from lxml import etree
from PIL import Image

D = "docs/bitirme_raporu/"
TEMPLATE = D + "sablon.docx"
OUTDOCX = D + "Tech4Aqua_Bitirme_Projesi_Raporu.docx"
SOFFICE = "/root/.claude/skills/synced/41ea25b3-d8b4-483e-9ad6-86a70bd6e602_fb6801af-40ce-44e4-95d5-47a77b6576c3/docx/scripts/office/soffice.py"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
q = lambda t: f"{{{W}}}{t}"
NSDECL = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
          'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
          'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
          'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')

C = json.load(open(D + "icerik.json"))

TITLE = "İÇME SUYUNDA KOLİFORM UYGUNSUZLUĞUNUN MAKİNE ÖĞRENMESİYLE TAHMİNİ VE NUMUNE ALMA YANLILIĞININ ANALİZİ"
TITLE_TC = "İçme Suyunda Koliform Uygunsuzluğunun Makine Öğrenmesiyle Tahmini ve Numune Alma Yanlılığının Analizi"
TITLE_EN = "MACHINE LEARNING PREDICTION OF COLIFORM NON-COMPLIANCE IN DRINKING WATER AND ANALYSIS OF SAMPLING BIAS"
STUDENTS = "Afra ORDULU (230601049)\nNilüfer ÖDEN (230601051)"
ADVISOR = "Doç. Dr. Muhammet Emin ŞAHİN"
AY_YIL = "Aralık 2026"

ONSOZ = [
    "Bu çalışma, İzmir Bakırçay Üniversitesi Mühendislik ve Mimarlık Fakültesi Bilgisayar Mühendisliği Bölümünde lisans "
    "bitirme projesi olarak hazırlanmıştır. Projede, içme suyu numunelerinin koliform açısından uygunsuz çıkma riskini "
    "laboratuvar sonucu gelmeden tahmin eden modeller geliştirdik ve bu modellerin gerçekte neyi öğrendiğini inceledik. "
    "Sonuçları, bir su idaresinin kullanabileceği bir web uygulamasına dönüştürdük.",
    "Proje boyunca yönlendirmeleri, eleştirileri ve sorularıyla çalışmanın kapsamını belirleyen danışmanımız Doç. Dr. "
    "Muhammet Emin Şahin'e teşekkür ederiz. Veri setini açık lisansla paylaşan Tech4Aqua ekibine ve Open-Meteo hava "
    "arşivini erişime açan geliştiricilere de teşekkür ederiz.",
    "Kod geliştirme ve metin düzenleme aşamalarında yapay zekâ tabanlı bir asistandan yararlandık. Deney tasarımı, "
    "sonuçların kontrolü ve yorumlanması tarafımızca yapılmıştır; rapordaki tüm sayılar proje deposundaki kodla yeniden "
    "üretilebilir.",
]

OZET = (
    "İçme suyunda koliform bakteri bulunması, dağıtım şebekesinde kirlenme olabileceğini gösterir. Laboratuvar sonucu "
    "24–48 saatte elde edildiği için numune alındığı anda bilinen bilgilerle riskin önceden kestirilmesi, laboratuvar "
    "kaynaklarının önceliklendirilmesine yardımcı olabilir. Bu projede Portekiz'in kuzeyindeki üç belediyeye ait 522 "
    "numunelik açık Tech4Aqua veri seti kullanılmış, serbest klor, numuneden önceki günlerin hava bilgisi ve aynı bölgenin "
    "geçmiş laboratuvar sonuçlarından oluşan özelliklerle lojistik regresyon, LightGBM, XGBoost ve TabPFN modelleri "
    "eğitilmiştir. Modeller, eğitimde görülmemiş dağıtım bölgelerinde test edilmiş; belirsizlik bölge düzeyinde bootstrap "
    "ile hesaplanmıştır. Bellekli LightGBM modeli bu testte 0,87 ROC-AUC ve 0,60 PR-AUC değerine ulaşmıştır. Veride rutin "
    "izleme numunelerinin uygunsuzluk oranı %6,4, bir sorun şüphesiyle alınan soruşturma numunelerininki ise %43,2'dir. "
    "Ayrıntılı analizler, genel başarının büyük bölümünün soruşturma numunelerinden geldiğini ve rutin numunelerde "
    "modellerin yalnız klor kuralını anlamlı biçimde geçemediğini göstermiştir. Bölge geçmişine ait özellikler numune "
    "türünü 0,99 ROC-AUC ile ayırt edebilmekte, numune alma politikasının değiştiği 2024 yılında ise öğrenen modellerin "
    "başarısı rastgele tahminin altına düşmektedir. Buna göre modeller su kalitesi riskinin yanında numune alma "
    "politikasını da öğrenmektedir. Ağaç modellerinin olasılıkları Platt ve izotonik kalibrasyonla düzeltilmiş, sonuçlar "
    "tarayıcıda çalışan bir risk izleme ve karar destek uygulamasına aktarılmıştır."
)
ANAHTAR = "Koliform; İçme Suyu Kalitesi; Makine Öğrenmesi; Numune Alma Yanlılığı; Kalibrasyon."

ABSTRACT = (
    "The presence of coliform bacteria in drinking water indicates possible contamination in the distribution network. "
    "Because laboratory results take 24–48 hours, estimating the risk with the information available at sampling time "
    "can help prioritise laboratory resources. This project uses the open Tech4Aqua dataset of 522 samples from three "
    "municipalities in northern Portugal. Logistic regression, LightGBM, XGBoost and TabPFN models were trained with "
    "features built from free chlorine, weather in the days before sampling and past laboratory results of the same "
    "supply zone. The models were tested on supply zones not seen during training, and uncertainty was estimated with a "
    "zone-level bootstrap. In this setting the LightGBM model with zone memory reached a ROC-AUC of 0.87 and a PR-AUC of "
    "0.60. The non-compliance rate is 6.4% for routine monitoring samples and 43.2% for investigation samples taken "
    "after a suspected problem. Further analyses showed that most of the overall performance comes from investigation "
    "samples, and that on routine samples no model was significantly better than a chlorine-only rule. Zone history "
    "features identify the sample type with a ROC-AUC of 0.99, and in 2024, when the sampling policy changed, the "
    "performance of the learned models fell below chance. The models therefore learn the sampling policy in addition to "
    "water quality risk. The probabilities of the tree models were corrected with Platt and isotonic calibration, and "
    "the results were turned into a browser-based risk monitoring and decision support application."
)
KEYWORDS = "Coliform; Drinking Water Quality; Machine Learning; Sampling Bias; Calibration."

ETIK = ("Bu bitirme projesinin bize ait, özgün bir çalışma olduğunu; çalışmamızın hazırlık, veri toplama, analiz ve "
        "bilgilerin sunumu olmak üzere tüm aşamalarında bilimsel etik, ilke ve kurallara uygun davrandığımızı; bu çalışma "
        "kapsamında elde edilen tüm veri ve bilgiler için kaynak gösterdiğimizi ve bu kaynaklara kaynakçada yer verdiğimizi; "
        "bu çalışmanın İzmir Bakırçay Üniversitesi tarafından kullanılan ………………. bilimsel intihal tespit programıyla "
        "tarandığını ve hiçbir şekilde “intihal içermediğini” beyan ederiz. Herhangi bir zamanda, çalışmamızla ilgili "
        "yaptığımız bu beyana aykırı bir durumun saptanması durumunda, ortaya çıkacak tüm ahlaki ve hukuki sonuçları kabul "
        "ettiğimizi bildiririz.")

ONAY = ("İzmir Bakırçay Üniversitesi Mühendislik ve Mimarlık Fakültesi Bilgisayar Mühendisliği bölümünde öğrenim görmekte "
        f"olan Afra ORDULU ve Nilüfer ÖDEN’in “{TITLE_TC}” başlıklı bitirme projesi .../.../20.. tarihinde danışmanı ve "
        "jüriler tarafından değerlendirilerek “İzmir Bakırçay Üniversitesi Ön Lisans ve Lisans Eğitim-Öğretim ve Sınav "
        "Yönetmeliği”nin ilgili maddeleri uyarınca, Lisans Bitirme Projesi olarak kabul edilmiştir.")


# ============================================================ yardımcılar
def ptext(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def innermost(p):
    return not any(x is not p for x in p.iter(q("p")))


def set_text(p, text, bold=None, size=None):
    """Paragrafın metin koşularını tek metinle değiştirir (ilk koşunun biçimi korunur). \n -> satır sonu, \t -> sekme."""
    runs = [r for r in p if r.tag == q("r") and r.find(q("t")) is not None]
    if not runs:
        runs = [r for r in p if r.tag == q("r")]
    rpr = None
    if runs and runs[0].find(q("rPr")) is not None:
        rpr = copy.deepcopy(runs[0].find(q("rPr")))
    for ch in list(p):
        if ch.tag in (q("r"), q("proofErr"), q("hyperlink"), q("bookmarkStart"), q("bookmarkEnd")):
            if ch.tag == q("r") and ch.find(".//" + q("drawing")) is not None:
                continue
            p.remove(ch)
    r = etree.SubElement(p, q("r"))
    if rpr is not None:
        r.append(rpr)
        if bold is False:
            for b in rpr.findall(q("b")) + rpr.findall(q("bCs")):
                rpr.remove(b)
    first = True
    for line in text.split("\n"):
        if not first:
            etree.SubElement(r, q("br"))
        first = False
        parts = line.split("\t")
        for k, part in enumerate(parts):
            if k:
                etree.SubElement(r, q("tab"))
            if part:
                t = etree.SubElement(r, q("t"))
                t.text = part
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


def frag(xml):
    root = etree.fromstring(f"<w:body {NSDECL}>{xml}</w:body>")
    return list(root)


def run(text, b=False, i=False, sz=None, sup=False):
    rp = ""
    if b:
        rp += "<w:b/><w:bCs/>"
    if i:
        rp += "<w:i/><w:iCs/>"
    if sz:
        rp += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if sup:
        rp += '<w:vertAlign w:val="superscript"/>'
    text = text.replace(" — ", ", ")
    rp = f"<w:rPr>{rp}</w:rPr>" if rp else ""
    return f'<w:r>{rp}<w:t xml:space="preserve">{escape(text, quote=False)}</w:t></w:r>'


BODY_PPR = ('<w:pPr><w:pStyle w:val="GvdeMetni"/><w:spacing w:line="360" w:lineRule="auto"/>'
            '<w:ind w:left="1701" w:right="1417" w:firstLine="567"/><w:jc w:val="both"/></w:pPr>')


def P(text):
    return f"<w:p>{BODY_PPR}{run(text)}</w:p>"


def H(level, text):
    if level == 1:
        ppr = ('<w:pPr><w:pStyle w:val="Balk1"/><w:keepNext/><w:pageBreakBefore/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="11"/></w:numPr>'
               '<w:tabs><w:tab w:val="left" w:pos="2268"/></w:tabs><w:spacing w:before="480" w:after="360"/>'
               '<w:ind w:left="1701" w:right="1418" w:firstLine="0"/><w:jc w:val="left"/></w:pPr>')
    elif level == 2:
        ppr = ('<w:pPr><w:pStyle w:val="Balk1"/><w:keepNext/><w:numPr><w:ilvl w:val="1"/><w:numId w:val="11"/></w:numPr>'
               '<w:tabs><w:tab w:val="left" w:pos="2268"/></w:tabs><w:spacing w:before="480" w:after="360"/>'
               '<w:ind w:left="1701" w:right="1418" w:firstLine="0"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>')
    else:
        ppr = ('<w:pPr><w:pStyle w:val="Balk1"/><w:keepNext/><w:numPr><w:ilvl w:val="2"/><w:numId w:val="11"/></w:numPr>'
               '<w:tabs><w:tab w:val="left" w:pos="2835"/></w:tabs><w:spacing w:before="480" w:after="360"/>'
               '<w:ind w:left="2835" w:right="1417" w:hanging="1134"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>')
    return f"<w:p>{ppr}{run(text)}</w:p>"


def bullets(items):
    out = ""
    for it in items:
        out += ('<w:p><w:pPr><w:pStyle w:val="GvdeMetni"/><w:spacing w:line="360" w:lineRule="auto"/>'
                '<w:tabs><w:tab w:val="left" w:pos="2268"/></w:tabs>'
                '<w:ind w:left="2268" w:right="1417" w:hanging="283"/><w:jc w:val="both"/></w:pPr>'
                f'<w:r><w:t xml:space="preserve">•</w:t></w:r><w:r><w:tab/></w:r>{run(it)}</w:p>')
    return out


def note(text, left=1701, right=1417):
    return (f'<w:p><w:pPr><w:spacing w:before="60" w:after="120"/><w:ind w:left="{left}" w:right="{right}"/><w:jc w:val="both"/></w:pPr>'
            f"{run(text, i=True, sz=20)}</w:p>")


def empty(left=1701):
    return f'<w:p><w:pPr><w:spacing w:after="0"/><w:ind w:left="{left}"/></w:pPr></w:p>'


def table(b, width, ind, left=1701, right=1417):
    tw = sum(b["w"])
    widths = [int(x / tw * width) for x in b["w"]]
    widths[-1] += width - sum(widths)
    cap = (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="240"/>'
           f'<w:ind w:left="{left + 0}" w:right="{right}" w:hanging="0"/><w:jc w:val="both"/></w:pPr>'
           f'{run("Tablo " + b["num"] + ". ", b=True, sz=24)}{run(b["cap"], sz=24)}</w:p>')
    bd = '<w:top w:val="single" w:sz="4" w:color="000000"/><w:left w:val="single" w:sz="4" w:color="000000"/><w:bottom w:val="single" w:sz="4" w:color="000000"/><w:right w:val="single" w:sz="4" w:color="000000"/><w:insideH w:val="single" w:sz="4" w:color="000000"/><w:insideV w:val="single" w:sz="4" w:color="000000"/>'
    grid = "".join(f'<w:gridCol w:w="{x}"/>' for x in widths)
    xml = (f'<w:tbl><w:tblPr><w:tblW w:w="{width}" w:type="dxa"/><w:tblInd w:w="{ind}" w:type="dxa"/>'
           f'<w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:top w:w="28" w:type="dxa"/><w:left w:w="57" w:type="dxa"/><w:bottom w:w="28" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar>'
           f'<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>')

    def tr(cells, head):
        s = '<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if head else '') + '</w:trPr>'
        for c, wdt in zip(cells, widths):
            shade = '<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>' if head else ''
            s += (f'<w:tc><w:tcPr><w:tcW w:w="{wdt}" w:type="dxa"/>{shade}<w:vAlign w:val="center"/></w:tcPr>'
                  f'<w:p><w:pPr><w:pStyle w:val="TableParagraph"/>{'<w:keepNext/>' if head else ''}<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="0" w:right="0" w:firstLine="0"/></w:pPr>'
                  f'{run(str(c), b=head, sz=20)}</w:p></w:tc>')
        return s + "</w:tr>"

    xml += tr(b["head"], True)
    for rr in b["rows"]:
        xml += tr(rr, False)
    xml += "</w:tbl>"
    tail = note(b["note"], left, right) if b.get("note") else ""
    return cap + xml + tail + empty(left)


class Media:
    def __init__(self, workdir):
        self.dir = workdir
        self.rels = []
        self.n = 0

    def add(self, path):
        self.n += 1
        name = f"t4a_{self.n:02d}.png"
        shutil.copy(path, os.path.join(self.dir, "word", "media", name))
        rid = f"rIdT4A{self.n}"
        self.rels.append((rid, "media/" + name))
        return rid


def figure(b, media, left=1701, right=1417):
    rid = media.add(b["path"])
    im = Image.open(b["path"])
    cx = int(b["w"] / 2.54 * 914400)
    cy = int(cx * im.height / im.width)
    max_cy = int(20 / 2.54 * 914400)
    if cy > max_cy:
        cx, cy = int(cx * max_cy / cy), max_cy
    did = 7000 + media.n
    pic = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:docPr id="{did}" name="Şekil {b["num"]}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
           f'<pic:nvPicPr><pic:cNvPr id="{did}" name="sekil{media.n}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
           '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    p1 = (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="240"/><w:ind w:left="{left}" w:right="{right}" w:firstLine="0"/>'
          f'<w:jc w:val="center"/></w:pPr>{pic}</w:p>')
    p2 = (f'<w:p><w:pPr><w:spacing w:before="0" w:after="240"/><w:ind w:left="{left}" w:right="{right}" w:firstLine="0"/>'
          f'<w:jc w:val="center"/></w:pPr>{run("Şekil " + b["num"] + ". ", b=True)}{run(b["cap"])}</w:p>')
    return p1 + p2


def equation(b):
    return ('<w:p><w:pPr><w:spacing w:before="120" w:after="120" w:line="360" w:lineRule="auto"/>'
            '<w:tabs><w:tab w:val="center" w:pos="5750"/><w:tab w:val="right" w:pos="9800"/></w:tabs>'
            '<w:ind w:left="1701" w:right="1417" w:firstLine="0"/></w:pPr>'
            f'<w:r><w:tab/></w:r><m:oMath>{b["omml"]}</m:oMath><w:r><w:tab/></w:r>{run("(" + b["num"] + ")", b=True)}</w:p>')


# ============================================================ belge
def build(pages=None):
    pages = pages or {}
    work = tempfile.mkdtemp()
    with zipfile.ZipFile(TEMPLATE) as z:
        z.extractall(work)
    tree = etree.parse(os.path.join(work, "word/document.xml"))
    root = tree.getroot()
    body = root.find(q("body"))
    allp = [p for p in root.iter(q("p"))]
    inner = [p for p in allp if innermost(p)]

    def find_all(text, exact=True):
        out = []
        for p in inner:
            t = ptext(p).strip()
            if (t == text) if exact else (text in t):
                out.append(p)
        return out

    def remove(p):
        p.getparent().remove(p)

    # ---- kapak, iç kapak, başlık sayfaları
    for p in find_all("…………………………… MÜHENDİSLİĞİ BÖLÜMÜ"):
        set_text(p, "BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ")
    for p in find_all("BİTİRME PROJESİ BAŞLIĞI"):
        set_text(p, TITLE)
    for p in find_all("Öğrencinin Adı SOYADI"):
        set_text(p, STUDENTS)
    for p in find_all("Danışman: Unvanı Adı SOYADI"):
        set_text(p, "Danışman: " + ADVISOR)
    for p in find_all("Unvanı, Adı SOYADI"):
        set_text(p, ADVISOR)
    for p in find_all("Ay Yıl"):
        set_text(p, AY_YIL)
    for p in find_all("AY YIL"):
        set_text(p, AY_YIL.upper())
    # kapak metin kutularını yeni metinlere göre genişlet
    WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
    for anc in root.iter(f"{{{WP}}}anchor"):
        txt = "".join(x.text or "" for x in anc.iter(q("t")))
        ext = anc.find(f"{{{WP}}}extent")
        posh = anc.find(f"{{{WP}}}positionH")
        off = posh.find(f"{{{WP}}}posOffset") if posh is not None else None
        new_cx = new_cy = None
        if txt.startswith(TITLE[:20]) and len(txt) < 200:
            new_cy = 900000
        elif txt.startswith("Afra ORDULU"):
            new_cx, new_cy = 4400000, 520000
        elif txt.startswith("Danışman: Doç"):
            new_cx = 5200000
        if new_cx is None and new_cy is None:
            continue
        old_cx, old_cy = int(ext.get("cx")), int(ext.get("cy"))
        if new_cx:
            ext.set("cx", str(new_cx))
            if off is not None:
                off.text = str(int(off.text) - (new_cx - old_cx) // 2)
        if new_cy:
            ext.set("cy", str(new_cy))
        for x in anc.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}ext"):
            if x.get("cx") == str(old_cx) and x.get("cy") == str(old_cy):
                x.set("cx", str(new_cx or old_cx)); x.set("cy", str(new_cy or old_cy))
    # ---- onay sayfası
    p = find_all("İzmir Bakırçay Üniversitesi Mühendislik ve Mimarlık Fakültesi", exact=False)
    p = [x for x in p if "öğrenim görmekte" in ptext(x)][0]
    set_text(p, ONAY)
    set_text(find_all("(Unvanı, Adı ve SOYADI)")[0], ADVISOR)
    for p in find_all("* Bu belgenin", exact=False):
        remove(p)
    # ---- önsöz
    dots = [p for p in inner if re.fullmatch(r"[.\s…]{20,}", ptext(p) or "x") and p.getparent() is not None]
    groups = []  # ardışık nokta satırı grupları
    for p in dots:
        if groups and groups[-1][-1].getnext() is p:
            groups[-1].append(p)
        else:
            groups.append([p])
    big = [g for g in groups if len(g) >= 5]
    assert len(big) == 3, [len(g) for g in groups]

    def fill(group, paras):
        anchor = group[0]
        for k, txt in enumerate(paras):
            np_ = copy.deepcopy(anchor)
            set_text(np_, txt)
            ppr = np_.find(q("pPr"))
            ind = ppr.find(q("ind")) if ppr is not None else None
            if ind is not None:
                ind.set(q("firstLine"), "567")
                for a in (q("hanging"),):
                    if a in ind.attrib:
                        del ind.attrib[a]
            jc = ppr.find(q("jc")) if ppr is not None else None
            if jc is None and ppr is not None:
                jc = etree.SubElement(ppr, q("jc"))
            if jc is not None:
                jc.set(q("val"), "both")
            sp = ppr.find(q("spacing")) if ppr is not None else None
            if sp is None and ppr is not None:
                sp = etree.SubElement(ppr, q("spacing"))
            if sp is not None:
                sp.set(q("line"), "360")
                sp.set(q("lineRule"), "auto")
            anchor.addprevious(np_)
        for x in group:
            remove(x)

    fill(big[0], ONSOZ)
    fill(big[1], [OZET])
    fill(big[2], [ABSTRACT])
    for t in ["(Önsöz sayfasında", "(Özet 100", "Özet metninin altına", "(Abstract sayfasında", "Abstract metninin altına",
              "(“Etik İlke", "Bölüm tarafından kullanılan söz konusu", "(İçindekiler sayfasında", "(Bitirme proje raporu metnindeki",
              "Dizinde tablolar ve şekiller", "(Bitirme projesi raporunda kullanılan"]:
        for p in find_all(t, exact=False):
            if ptext(p).strip().startswith(t):
                remove(p)
    p = find_all("Ay Yıl, İZMİR", exact=False)[0]
    set_text(p, f"{AY_YIL}, İZMİR\t\t\t\tAfra ORDULU, Nilüfer ÖDEN")
    # özet/abstract başlık satırları
    for p in find_all(".............................. Mühendisliği Bölümü"):
        set_text(p, "Bilgisayar Mühendisliği Bölümü")
    for p in find_all("İzmir Bakırçay Üniversitesi, Mühendislik ve Mimarlık Fakültesi, Ay Yıl"):
        set_text(p, f"İzmir Bakırçay Üniversitesi, Mühendislik ve Mimarlık Fakültesi, {AY_YIL}")
    for p in find_all("Danışman: Unvanı Adı ve SOYADI"):
        set_text(p, "Danışman: " + ADVISOR)
    for p in find_all("FINAL PROJECT TITLE"):
        set_text(p, TITLE_EN)
    for p in find_all("Student’s Name and SURNAME"):
        set_text(p, "Afra ORDULU (230601049)\nNilüfer ÖDEN (230601051)")
    for p in find_all("Department of ..................................... Engineering"):
        set_text(p, "Department of Computer Engineering")
    for p in find_all("İzmir Bakırçay University, Faculty of Engineering and Architecture, Month Year"):
        set_text(p, "İzmir Bakırçay University, Faculty of Engineering and Architecture, December 2026")
    for p in find_all("Advisor: Academic title Name and SURNAME"):
        set_text(p, "Advisor: Assoc. Prof. Dr. Muhammet Emin ŞAHİN")
    p = find_all("Anahtar Sözcükler:", exact=False)[0]
    for ch in [c for c in p if c.tag in (q("r"), q("proofErr"))]:
        p.remove(ch)
    for x in frag(run("Anahtar Sözcükler: ", b=True) + run(ANAHTAR)):
        p.append(x)
    p = find_all("Key Words:", exact=False)[0]
    for ch in [c for c in p if c.tag in (q("r"), q("proofErr"))]:
        p.remove(ch)
    for x in frag(run("Key Words: ", b=True) + run(KEYWORDS)):
        p.append(x)
    # ---- etik beyan
    p = find_all("Bu bitirme projesinin bana ait", exact=False)[0]
    set_text(p, ETIK)
    sig = find_all("…………………………..", exact=False)
    sig = [x for x in sig if ptext(x).strip() == "………………………….."][0]
    imza = [x for x in find_all("(İmza)", exact=False)][0]
    ad = find_all("(Öğrencinin Adı ve SOYADI)")[0]
    for x, txt in ((sig, "…………………………..\t\t………………………….."), (imza, "(İmza)\t\t\t(İmza)"),
                   (ad, "Afra ORDULU\t\t\tNilüfer ÖDEN")):
        set_text(x, txt)
        ppr = x.find(q("pPr"))
        for jc in ppr.findall(q("jc")):
            ppr.remove(jc)
        ind = ppr.find(q("ind"))
        ind.set(q("left"), "3600")
        etree.SubElement(ppr, q("jc")).set(q("val"), "left")
        tabs = ppr.find(q("tabs"))
        if tabs is not None:
            ppr.remove(tabs)

    # ---- içindekiler
    toc_front = {t: find_all(t, exact=False) for t in ["ÖNSÖZ", "ÖZET", "ABSTRACT", "ETİK İLKE VE KURALLARA UYGUNLUK BEYANNAMESİ",
                                                       "İÇİNDEKİLER", "TABLOLAR DİZİNİ", "ŞEKİLLER DİZİNİ", "SİMGELER VE KISALTMALAR DİZİNİ"]}
    t1 = [p for p in inner if (p.find(q("pPr")) is not None and p.find(q("pPr")).find(q("pStyle")) is not None
                               and p.find(q("pPr")).find(q("pStyle")).get(q("val")) in ("T1", "T2", "T3"))]
    front_entries = t1[:8]
    numbered_tpl = {1: t1[8], 2: t1[10], 3: [x for x in t1 if x.find(".//" + q("ilvl")) is not None
                                             and x.find(".//" + q("ilvl")).get(q("val")) == "2"][0]}
    plain_tpl = [x for x in t1 if re.fullmatch(r"KAYNAKÇA\s*\d*", ptext(x).strip())][0]
    for e in front_entries:
        name = re.sub(r"[ivx\d]+$", "", ptext(e).strip()).strip()
        set_text(e, f"{name}\t{pages.get('front:' + name, 'x')}")
    anchor = t1[8]
    new = []
    for b in C["blocks"]:
        if b["t"] in ("h1", "h2", "h3"):
            lvl = int(b["t"][1])
            e = copy.deepcopy(numbered_tpl[lvl])
            set_text(e, f"{b['x']}\t{pages.get('h:' + b['x'], '0')}")
            new.append(e)
    for name in ("KAYNAKÇA", "EKLER"):
        e = copy.deepcopy(plain_tpl)
        set_text(e, f"{name}\t{pages.get('h:' + name, '0')}")
        new.append(e)
    for e in new:
        anchor.addprevious(e)
    for e in t1[8:]:
        remove(e)

    # ---- tablolar ve şekiller dizini
    def dizin(start_text, kind, items):
        hdr = [p for p in inner if ptext(p).strip().startswith("Sayfa") and p.getparent() is not None]
        tpl = None
        for p in inner:
            if p.getparent() is None:
                continue
            t = ptext(p)
            if t.strip().startswith(kind + " 2.") and p.find(q("pPr")) is not None and p.find(q("pPr")).find(q("tabs")) is not None:
                if tpl is None:
                    tpl = p
        olds = [p for p in inner if p.getparent() is not None and re.match(kind + r" 2\.\d", ptext(p).strip())
                and p.find(q("pPr")) is not None and p.find(q("pPr")).find(q("tabs")) is not None]
        for it in items:
            e = copy.deepcopy(tpl)
            for ch in [c for c in e if c.tag in (q("r"), q("proofErr"))]:
                e.remove(ch)
            for x in frag(run(f"{kind} {it['num']}. ", b=True) + run(it["cap"]) + f"<w:r><w:tab/></w:r>" +
                          run(str(pages.get(kind + ':' + it['num'], '0')))):
                e.append(x)
            olds[0].addprevious(e)
        for p in olds:
            remove(p)

    tabs_ = [b for b in C["blocks"] if b["t"] == "table"] + C["ek"] + [C["ek2"]]
    figs_ = [b for b in C["blocks"] if b["t"] == "fig"]
    # "Sayfa ... Tablo 2.1" birleşik satırı: yalnızca "Sayfa" bırak
    for p in inner:
        if p.getparent() is not None and ptext(p).strip().startswith("Sayfa") and "Tablo 2.1" in ptext(p):
            set_text(p, "Sayfa")
            e = copy.deepcopy(p)
            ppr = p.find(q("pPr"))
            ind = ppr.find(q("ind"))
            # şablondaki dizin satırının biçimi
            tpl = [x for x in inner if ptext(x).strip().startswith("Tablo 2.2.") and x.getparent() is not None][0]
            for it in tabs_[:1]:
                pass
    dizin("TABLOLAR DİZİNİ", "Tablo", tabs_)
    dizin("ŞEKİLLER DİZİNİ", "Şekil", figs_)

    # ---- simgeler ve kısaltmalar
    sim = [p for p in inner if p.getparent() is not None and re.match(r"^(Tg|ASTM|APA|MKS|SEM|YÖK)", ptext(p).strip())]
    for ab, desc in C["abbr"]:
        e = copy.deepcopy(sim[1])
        for ch in [c for c in e if c.tag in (q("r"), q("proofErr"))]:
            e.remove(ch)
        ppr = e.find(q("pPr"))
        tabs = ppr.find(q("tabs"))
        if tabs is not None:
            ppr.remove(tabs)
        tb = etree.SubElement(ppr, q("tabs"))
        etree.SubElement(tb, q("tab")).attrib.update({q("val"): "left", q("pos"): "3119"})
        ind = ppr.find(q("ind"))
        ind.set(q("left"), "3119")
        ind.set(q("hanging"), "1418")
        for x in frag(run(ab) + "<w:r><w:tab/></w:r>" + run(": " + desc)):
            e.append(x)
        sim[0].addprevious(e)
    for p in sim:
        remove(p)

    # ---- gövde: GİRİŞ ... (KAYNAKÇA öncesi bölüm sonu)
    kids = list(body)

    def is_heading(el, text):
        return el.tag == q("p") and ptext(el).strip() == text and el.find(".//" + q("pStyle")) is not None \
            and el.find(".//" + q("pStyle")).get(q("val")) == "Balk1"

    i0 = [k for k, el in enumerate(kids) if is_heading(el, "GİRİŞ")][0]
    ik = [k for k, el in enumerate(kids) if is_heading(el, "KAYNAKÇA")][0]
    sect = kids[ik - 1]
    assert sect.find(".//" + q("sectPr")) is not None
    for el in kids[i0:ik - 1]:
        body.remove(el)
    media = Media(work)
    xml = ""
    BW, BIND = 11930 - 312 - 397 - 1701 - 1417, 1701
    for b in C["blocks"]:
        t = b["t"]
        if t in ("h1", "h2", "h3"):
            xml += H(int(t[1]), b["x"])
        elif t == "p":
            xml += P(b["x"])
        elif t == "bullets":
            xml += bullets(b["x"])
        elif t == "note":
            xml += note(b["x"])
        elif t == "table":
            xml += table(b, BW, BIND)
        elif t == "fig":
            xml += figure(b, media)
        elif t == "eq":
            xml += equation(b)
    for el in frag(xml):
        sect.addprevious(el)
    # bölüm sonu paragrafındaki metni temizle
    for r_ in sect.findall(q("r")):
        sect.remove(r_)

    # ---- kaynakça
    kids = list(body)
    ik = [k for k, el in enumerate(kids) if is_heading(el, "KAYNAKÇA")][0]
    ie = [k for k, el in enumerate(kids) if is_heading(el, "EKLER")][0]
    ref_tpl = None
    for el in kids[ik + 1:ie]:
        if el.tag == q("p") and ptext(el).strip().startswith("Abdekhodaie"):
            ref_tpl = el
    keep_sect = [el for el in kids[ik + 1:ie] if el.find(".//" + q("sectPr")) is not None]
    for el in kids[ik + 1:ie]:
        if el not in keep_sect:
            body.remove(el)
    before = keep_sect[0] if keep_sect else kids[ie]
    for rtext in C["refs"]:
        e = copy.deepcopy(ref_tpl)
        for ch in [c for c in e if c.tag in (q("r"), q("proofErr"))]:
            e.remove(ch)
        for x in frag(run(rtext, sz=24)):
            e.append(x)
        ppr = e.find(q("pPr"))
        sp = ppr.find(q("spacing"))
        sp.set(q("after"), "120")
        before.addprevious(e)

    # ---- ekler
    kids = list(body)
    ie = [k for k, el in enumerate(kids) if is_heading(el, "EKLER")][0]
    ppr_e = kids[ie].find(q("pPr"))
    if ppr_e.find(q("pageBreakBefore")) is None:
        etree.SubElement(ppr_e, q("pageBreakBefore"))
    rest = kids[ie + 1:]
    tail_sect = [el for el in rest if el.find(".//" + q("sectPr")) is not None or el.tag == q("sectPr")]
    for el in rest:
        if el not in tail_sect:
            body.remove(el)
    EW = 11930 - 1985 - 1418
    exml = ""
    exml += (f'<w:p><w:pPr><w:spacing w:before="240" w:after="120"/></w:pPr>{run("EK-1 : Tam sonuç tabloları")}</w:p>'
             f'<w:p><w:pPr><w:spacing w:before="0" w:after="120"/></w:pPr>{run("EK-2 : Proje dosyaları ve yeniden üretim")}</w:p>')
    exml += (f'<w:p><w:pPr><w:pageBreakBefore/><w:keepNext/><w:spacing w:before="360" w:after="120"/></w:pPr>{run("EK-1", b=True)}</w:p>'
             f'{note("Tablolarda tüm veriyle eğitilen modellerin tüm test numunelerindeki sonuçları verilmiştir. Rutin ve soruşturma alt kümeleri, numune türüne göre eğitim, olay gruplaması ve kalibre modeller dahil tüm kombinasyonlar proje deposundaki Tech4Aqua_Tam_Sonuc_Tablolari.xlsx dosyasındadır.", 0, 0)}')
    for b in C["ek"]:
        exml += table(b, EW, 0, left=0, right=0)
    exml += f'<w:p><w:pPr><w:pageBreakBefore/><w:spacing w:before="360" w:after="120"/></w:pPr>{run("EK-2", b=True)}</w:p>'
    exml += note("Proje kodu GitHub üzerinde AfraORDULU/tech4aqua deposunda bulunmaktadır. Ham veri Mendeley Data paketinden indirilip data/raw/01_Data klasörüne konulduktan sonra deneyler sırasıyla python -m src.build_dataset, python -m experiments.f_son_asama, python -m experiments.f_ozet ve python -m experiments.f_sekiller komutlarıyla yeniden üretilebilir. Web uygulaması web klasöründe npm install ve npm run dev komutlarıyla çalıştırılır.", 0, 0)
    exml += table(C["ek2"], EW, 0, left=0, right=0)
    first_tail = tail_sect[0] if tail_sect else None
    for el in frag(exml):
        if first_tail is not None:
            first_tail.addprevious(el)
        else:
            body.append(el)

    order = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr", "suppressLineNumbers",
             "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
             "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
             "suppressOverlap", "jc", "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle",
             "rPr", "sectPr", "pPrChange"]
    rank = {q(n): k for k, n in enumerate(order)}
    for ppr in root.iter(q("pPr")):
        kids_ = list(ppr)
        kids_.sort(key=lambda e: rank.get(e.tag, 99))
        for e in kids_:
            ppr.append(e)
    tree.write(os.path.join(work, "word/document.xml"), xml_declaration=True, encoding="UTF-8", standalone=True)
    # ilişkiler
    rp = os.path.join(work, "word/_rels/document.xml.rels")
    rels = open(rp, encoding="utf8").read()
    add = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{t}"/>'
                  for rid, t in media.rels)
    rels = rels.replace("</Relationships>", add + "</Relationships>")
    open(rp, "w", encoding="utf8").write(rels)
    ct = os.path.join(work, "[Content_Types].xml")
    c = open(ct, encoding="utf8").read()
    if 'Extension="png"' not in c:
        c = c.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    open(ct, "w", encoding="utf8").write(c)
    # core.xml yazar
    cp = os.path.join(work, "docProps/core.xml")
    if os.path.exists(cp):
        s = open(cp, encoding="utf8").read()
        s = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>Afra Ordulu, Nilüfer Öden</dc:creator>", s)
        s = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy>Afra Ordulu</cp:lastModifiedBy>", s)
        s = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{escape(TITLE_TC)}</dc:title>", s)
        open(cp, "w", encoding="utf8").write(s)
    if os.path.exists(OUTDOCX):
        os.remove(OUTDOCX)
    with zipfile.ZipFile(OUTDOCX, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(work):
            for f in files:
                full = os.path.join(base, f)
                z.write(full, os.path.relpath(full, work))
    shutil.rmtree(work)


def page_map():
    """PDF'e çevirip her başlığın, tablonun ve şeklin sayfa etiketini bulur."""
    tmp = tempfile.mkdtemp()
    shutil.copy(OUTDOCX, tmp + "/r.docx")
    subprocess.run([sys.executable, SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", tmp, tmp + "/r.docx"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", tmp + "/r.pdf"], capture_output=True, text=True).stdout).group(1))
    pages = []
    for k in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-layout", "-f", str(k), "-l", str(k), tmp + "/r.pdf", "-"], capture_output=True, text=True).stdout
        lines = [l for l in t.splitlines() if l.strip()]
        label = lines[-1].strip() if lines and re.fullmatch(r"[ivxlc]+|\d+", lines[-1].strip()) else ""
        pages.append((label, lines))
    out = {}
    front = ["ÖNSÖZ", "ÖZET", "ABSTRACT", "ETİK İLKE VE KURALLARA UYGUNLUK BEYANNAMESİ", "İÇİNDEKİLER", "TABLOLAR DİZİNİ",
             "ŞEKİLLER DİZİNİ", "SİMGELER VE KISALTMALAR DİZİNİ"]
    for name in front:
        for label, lines in pages:
            if any(l.strip() == name for l in lines[:8]):
                out["front:" + name] = label
                break
    start = next(k for k, (label, lines) in enumerate(pages) if label == "1")
    k = start
    heads = [b["x"] for b in C["blocks"] if b["t"] in ("h1", "h2", "h3")] + ["KAYNAKÇA", "EKLER"]
    for h in heads:
        pat = re.compile(r"^\s*(\d+(\.\d+)*\.)?\s*" + re.escape(h) + r"\s*$")
        for j in range(k, len(pages)):
            if any(pat.match(l) for l in pages[j][1]):
                out["h:" + h] = pages[j][0]
                k = j
                break
    for kind, items in (("Tablo", [b for b in C["blocks"] if b["t"] == "table"] + C["ek"] + [C["ek2"]]),
                        ("Şekil", [b for b in C["blocks"] if b["t"] == "fig"])):
        k = start
        for it in items:
            pat = re.compile(r"^\s*" + kind + r"\s+" + re.escape(it["num"]) + r"\.")
            for j in range(k, len(pages)):
                if any(pat.match(l) for l in pages[j][1]):
                    out[f"{kind}:{it['num']}"] = pages[j][0]
                    k = j
                    break
    shutil.copy(tmp + "/r.pdf", OUTDOCX.replace(".docx", ".pdf"))
    shutil.rmtree(tmp)
    return out, n


if __name__ == "__main__":
    pages = {}
    for it in range(3):
        build(pages)
        new, n = page_map()
        missing = [k for k in ["h:" + b["x"] for b in C["blocks"] if b["t"] in ("h1", "h2", "h3")] if k not in new]
        print(f"geçiş {it + 1}: {n} sayfa, {len(new)} konum bulundu, eksik: {missing[:5]}")
        if new == pages:
            break
        pages = new
    build(pages)
    page_map()
    print("yazıldı", OUTDOCX)
