// Tech4Aqua son asama teknik raporu: rapor_icerik.json -> Tech4Aqua_Son_Asama_Teknik_Rapor.docx
// Calistirma (proje kokunden): node docs/son_asama/rapor.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  AlignmentType, HeadingLevel, WidthType, ShadingType, BorderStyle, LevelFormat,
  Footer, Header, PageNumber, PageBreak, TableOfContents,
} = require("docx");

const C = JSON.parse(fs.readFileSync(path.join(__dirname, "rapor_icerik.json"), "utf8"));
const OUT = process.argv[2] || path.join(__dirname, "Tech4Aqua_Son_Asama_Teknik_Rapor.docx");
const FONT = "Arial";
const TEXT_W = 9638; // 17 cm, DXA
const BLACK = "000000";

function runs(text, opts = {}) {
  // **kalin** destegi
  const parts = String(text).split(/(\*\*[^*]+\*\*)/);
  return parts.filter(p => p.length).map(p => p.startsWith("**")
    ? new TextRun({ text: p.slice(2, -2), bold: true, font: FONT, ...opts })
    : new TextRun({ text: p, font: FONT, ...opts }));
}

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), data: b };
}

const border = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
const borders = { top: border, bottom: border, left: border, right: border };

function table(bl) {
  const total = bl.w.reduce((a, b) => a + b, 0);
  const widths = bl.w.map(x => Math.floor(x / total * TEXT_W));
  widths[widths.length - 1] += TEXT_W - widths.reduce((a, b) => a + b, 0);
  const size = bl.small ? 15 : 18;
  const mk = (cells, head) => new TableRow({
    tableHeader: head,
    cantSplit: true,
    children: cells.map((c, i) => new TableCell({
      borders,
      width: { size: widths[i], type: WidthType.DXA },
      shading: head ? { fill: "E7E6E6", type: ShadingType.CLEAR, color: "auto" } : undefined,
      margins: { top: 40, bottom: 40, left: 70, right: 70 },
      children: [new Paragraph({
        spacing: { before: 0, after: 0 },
        children: runs(c, { size, bold: head, color: BLACK }),
      })],
    })),
  });
  const out = [];
  out.push(new Paragraph({
    keepNext: true, spacing: { before: 160, after: 60 },
    children: runs(bl.cap, { size: 18, bold: true, color: BLACK }),
  }));
  out.push(new Table({
    width: { size: TEXT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: [mk(bl.head, true), ...bl.rows.map(r => mk(r, false))],
  }));
  if (bl.note) out.push(new Paragraph({ spacing: { before: 40, after: 120 }, children: runs(bl.note, { size: 16, italics: true }) }));
  else out.push(new Paragraph({ spacing: { before: 0, after: 80 }, children: [] }));
  return out;
}

function figure(bl) {
  const s = pngSize(bl.path);
  const wpx = Math.round(bl.w / 2.54 * 96);
  const hpx = Math.round(wpx * s.h / s.w);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 160, after: 40 },
      children: [new ImageRun({ type: "png", data: s.data, transformation: { width: wpx, height: hpx },
        altText: { title: bl.cap, description: bl.cap, name: path.basename(bl.path) } })] }),
    new Paragraph({ spacing: { before: 0, after: 160 }, children: runs(bl.cap, { size: 17, italics: true }) }),
  ];
}

const body = [];
const M = C.meta;
// Kapak
body.push(new Paragraph({ spacing: { before: 2600, after: 240 }, alignment: AlignmentType.LEFT,
  children: runs(M.baslik, { size: 40, bold: true, color: BLACK }) }));
body.push(new Paragraph({ spacing: { after: 600 }, children: runs(M.alt, { size: 26, color: "404040" }) }));
for (const [t, sz, b] of [[M.yazarlar, 24, true], [M.danisman, 22, false], [M.kurum, 20, false], [M.tarih, 20, false]])
  body.push(new Paragraph({ spacing: { after: 120 }, children: runs(t, { size: sz, bold: b }) }));
body.push(new Paragraph({ children: [new PageBreak()] }));
body.push(new Paragraph({ spacing: { after: 120 }, children: runs("İçindekiler", { size: 28, bold: true, color: BLACK }) }));
for (const bl of C.blocks) if (bl.t === "h1" || bl.t === "h2")
  body.push(new Paragraph({ spacing: { after: 40 }, indent: { left: bl.t === "h2" ? 400 : 0 }, children: runs(bl.x, { size: bl.t === "h1" ? 21 : 19, bold: bl.t === "h1" }) }));
body.push(new Paragraph({ children: [new PageBreak()] }));

for (const bl of C.blocks) {
  if (bl.t === "h1") body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(bl.x) }));
  else if (bl.t === "h2") body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(bl.x) }));
  else if (bl.t === "h3") body.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: runs(bl.x) }));
  else if (bl.t === "p") body.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 276 }, children: runs(bl.x, { size: 21 }) }));
  else if (bl.t === "note") body.push(new Paragraph({ spacing: { after: 120 }, children: runs(bl.x, { size: 17, italics: true }) }));
  else if (bl.t === "bullets") for (const it of bl.x) body.push(new Paragraph({ numbering: { reference: "mad", level: 0 }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 276 }, children: runs(it, { size: 21 }) }));
  else if (bl.t === "table") body.push(...table(bl));
  else if (bl.t === "fig") body.push(...figure(bl));
  else if (bl.t === "ref") body.push(new Paragraph({ spacing: { after: 100 }, indent: { left: 400, hanging: 400 }, children: runs(bl.x, { size: 19 }) }));
  else if (bl.t === "pb") body.push(new Paragraph({ children: [new PageBreak()] }));
}

const hd = (size, before, after) => ({ run: { font: FONT, size, bold: true, color: BLACK }, paragraph: { spacing: { before, after }, keepNext: true } });
const doc = new Document({
  creator: "Afra Ordulu", title: M.baslik, description: M.alt,
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, ...hd(30, 360, 160), paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, ...hd(25, 280, 120), paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, ...hd(22, 200, 100), paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [{ reference: "mad", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 500, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } }, titlePage: true },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: runs("Tech4Aqua — Son Aşama Teknik Raporu", { size: 16, color: "7F7F7F" }) })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: "7F7F7F" })] })] }) },
    children: body,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log("yazildi", OUT); });
