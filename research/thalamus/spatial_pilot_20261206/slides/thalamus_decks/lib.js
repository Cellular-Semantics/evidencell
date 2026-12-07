// Shared theme, layouts and helpers for the thalamus decks.
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const { applyTheme } = require("/Users/do12/.claude/skills/synced/fa0629fa-ddca-403f-8e46-0ef6afa8e118_e9a0416e-746c-450b-bd8e-b75dee467c16/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Thalamic mappings",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "12263A", lt1: "FFFFFF", dk2: "3D4F61", lt2: "F2F4F6",
    accent1: "E4572E", accent2: "1B998B", accent3: "B07A1E", accent4: "8A96A3",
    accent5: "12263A", accent6: "C9D1D9", hlink: "1B998B", folHlink: "3D4F61",
  },
};
const HEX = THEME.colors;
const FOOT = "evidencell KB, thalamus graphs at df594a38 (before spatial-pilot step 3 edges) · WMB taxonomy CCN20230722";
const D = JSON.parse(fs.readFileSync(__dirname + "/deck_data.json", "utf8"));

function newDeck(title) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = title;
  const C = pres.SchemeColor;
  pres.defineSlideMaster({
    title: "Content",
    background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.7, fontSize: 30, bold: true, color: C.text1, fontFace: THEME.headFontFace, align: "left", valign: "top", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 0.6, y: 1.08, w: 12.1, h: 0.45, fontSize: 16, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "" } },
      { text: { text: FOOT, options: { x: 0.6, y: 7.05, w: 11.0, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
    ],
    slideNumber: { x: 12.3, y: 7.05, w: 0.4, h: 0.3, fontSize: 10, color: C.accent4 },
  });
  pres.defineSlideMaster({
    title: "Cover",
    background: { color: HEX.dk1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.6, w: 11.7, h: 1.6, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace, align: "left", valign: "bottom", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 0.8, y: 3.35, w: 11.7, h: 0.9, fontSize: 18, color: C.accent6, align: "left", valign: "top", margin: 0 }, text: "" } },
      { text: { text: FOOT, options: { x: 0.8, y: 7.0, w: 11.5, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
    ],
  });
  return { pres, C };
}

function stat(pres, s, C, x, y, w, n, label, col, dark) {
  s.addText([
    { text: String(n), options: { fontSize: 36, bold: true, color: col, fontFace: THEME.headFontFace, breakLine: true } },
    { text: label, options: { fontSize: 14, color: dark ? C.accent6 : C.text2 } },
  ], { x, y, w, h: 1.3, valign: "top", margin: 0, isTextBox: true, objectName: `stat ${label}` });
}

function card(pres, s, C, x, y, w, h, head, body, col, name, fs = 13) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `${name} card` });
  const runs = [{ text: head, options: { bold: true, fontSize: fs + 2, color: col, breakLine: true } }];
  (Array.isArray(body) ? body : [body]).forEach((b, i, a) => runs.push({ text: b, options: { fontSize: fs, color: C.text2, breakLine: i < a.length - 1 } }));
  s.addText(runs, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: h - 0.24, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, objectName: `${name} text` });
}

function bullets(s, C, items, opts) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, fontSize: opts.fontSize || 15, color: C.text2 } })),
    { valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true, ...opts });
}

function table(s, C, header, rows, opts) {
  const hdr = header.map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, fontSize: opts.fontSize || 12 } }));
  const body = rows.map((r, i) => r.map((c) => {
    const cell = typeof c === "object" && c !== null && "text" in c ? c : { text: String(c ?? "—") };
    cell.options = { color: C.text2, fill: { color: i % 2 ? "FFFFFF" : HEX.lt2 }, fontSize: opts.fontSize || 12, ...(cell.options || {}) };
    return cell;
  }));
  s.addTable([hdr, ...body], { border: { type: "none" }, valign: "middle", margin: [2, 5, 2, 5], fontFace: THEME.bodyFontFace, ...opts });
}

const quote = (s, C, text, cite, opts) => s.addText([
  { text: `“${text}”`, options: { italic: true, fontSize: 14, color: C.text1, breakLine: true } },
  { text: cite, options: { fontSize: 12, color: C.accent4 } },
], { valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, ...opts });

async function save(pres, name) {
  await pres.writeFile({ fileName: name });
  await applyTheme(name, THEME);
  console.log("written", name);
}

const short = (label) => (label || "").split(" ").slice(0, 2).join(" ");
const node = (id) => Object.values(D.groups).flat().find((r) => r.id === id);
const confCol = (C, c) => ({ MODERATE: C.accent2, LOW: C.accent3, null: C.accent4, undefined: C.accent4 }[c] || C.accent4);

module.exports = { THEME, HEX, D, FOOT, newDeck, stat, card, bullets, table, quote, save, short, node, confCol };
