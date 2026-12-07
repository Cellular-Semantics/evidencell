const pptxgen = require("pptxgenjs");
const fs = require("fs");
const { applyTheme } = require("/Users/do12/.claude/skills/synced/fa0629fa-ddca-403f-8e46-0ef6afa8e118_e9a0416e-746c-450b-bd8e-b75dee467c16/pptx/scripts/apply_theme.js");

const CASES = JSON.parse(fs.readFileSync("cases.json", "utf8"));
const Q = JSON.parse(fs.readFileSync("quant.json", "utf8"));
const THEME = {
  name: "Registration shift",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "12263A", lt1: "FFFFFF", dk2: "3D4F61", lt2: "F2F4F6",
    accent1: "E4572E", accent2: "1B998B", accent3: "B07A1E", accent4: "8A96A3",
    accent5: "12263A", accent6: "C9D1D9", hlink: "1B998B", folHlink: "3D4F61",
  },
};
const HEX = THEME.colors;
const OUT = process.argv[2] || "registration_shift_thalamus.pptx";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Registration shift: thalamic discrete domains";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Content",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.7, fontSize: 28, bold: true, color: C.text1, fontFace: THEME.headFontFace, align: "left", valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.6, y: 1.08, w: 12.1, h: 0.45, fontSize: 16, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: "WMB taxonomy (CCN20230722) · Yao 2023 MERFISH and Zhuang ABCA-1 · cell-positions 0.4.0 · thalamus-colocation report 5 (atlas-skills f63be55)", options: { x: 0.6, y: 7.05, w: 11.0, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.4, h: 0.3, fontSize: 10, color: C.accent4 },
});

const swatch = (s, x, y, col, label, kind, w = 2.6) => {
  if (kind === "fill") s.addShape(pres.shapes.RECTANGLE, { x, y: y + 0.04, w: 0.3, h: 0.2, fill: { color: "DCE6F0" }, line: { color: "5E6B78", width: 1 } });
  else if (kind === "thick") s.addShape(pres.shapes.LINE, { x, y: y + 0.14, w: 0.3, h: 0, line: { color: col, width: 3.5 } });
  else if (kind === "arrow") s.addShape(pres.shapes.LINE, { x, y: y + 0.14, w: 0.3, h: 0, line: { color: col, width: 3, endArrowType: "triangle" } });
  else s.addShape(pres.shapes.LINE, { x, y: y + 0.14, w: 0.3, h: 0, line: { color: col, width: 2 } });
  s.addText(label, { x: x + 0.38, y, w, h: 0.28, fontSize: 12, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
};

function caseSlide(cs, title, sub, notes) {
  const s = pres.addSlide({ masterName: "Content", sectionTitle: "Cases" });
  s.addText(title, { placeholder: "title" });
  s.addText(sub, { placeholder: "sub" });
  const ds = cs.dataset.startsWith("yao") ? "Yao 2023" : "Zhuang ABCA-1";
  const secno = Number(cs.section.split(".").pop());
  // Panel headings over the two halves of the image.
  s.addText("As registered", { x: 0.6, y: 1.62, w: 3.9, h: 0.32, fontSize: 15, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addText(`After one common shift of ${cs.common_shift_um} µm`, { x: 4.6, y: 1.62, w: 3.9, h: 0.32, fontSize: 15, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addImage({ path: `case_${CASES.indexOf(cs) + 1}.png`, x: 0.5, y: 1.98, w: 8.0, h: 8.0 * 5.6 / 11.0, objectName: "case maps",
    altText: `${ds} section ${secno}, ${cs.side === "L" ? "left" : "right"} side. Registered CCF nuclei shaded and labelled; each shifted discrete domain outlined, as registered (left) and moved by the group's common shift (right).` });
  swatch(s, 0.6, 6.17, null, "CCF nucleus as registered (fixed)", "fill", 2.9);
  swatch(s, 3.95, 6.17, HEX.accent2, "domain fits after the common shift", "line", 2.6);
  swatch(s, 3.95, 6.5, HEX.accent1, "domain does not", "line", 2.6);
  swatch(s, 0.6, 6.5, HEX.accent4, `thick: ${cs.members[0].label.split(" ")[0]}, the domain tested`, "thick", 2.9);
  s.addText(`${ds}, section ${secno}, ${cs.side === "L" ? "left" : "right"}`, { x: 6.85, y: 6.17, w: 1.75, h: 0.6, fontSize: 11, color: C.accent4, margin: 0, isTextBox: true, align: "right" });

  // Right column: shift key, then purity per domain.
  s.addImage({ path: `key_${CASES.indexOf(cs) + 1}.png`, x: 8.7, y: 1.55, w: 2.45, h: 2.45, objectName: "shift key",
    altText: "Each domain's own best move drawn from one origin, with the common shift in dark blue; circles at 100 and 250 µm." });
  s.addText([
    { text: "Moves from one origin", options: { bold: true, color: C.text1, fontSize: 13, breakLine: true } },
    { text: "Thin: each domain's own best move. Dark: the common shift. Rings 100 and 250 µm. Dorsal up.", options: { color: C.text2, fontSize: 11.5 } },
  ], { x: 11.2, y: 1.7, w: 1.65, h: 2.2, valign: "top", margin: 0, isTextBox: true, objectName: "key caption" });

  const M = cs.members;
  const labs = M.map((m) => `${m.label}${m.passes ? "  ✓" : "  ✗"}`);
  s.addChart(pres.charts.BAR, [
    { name: "as registered", labels: labs, values: M.map((m) => m.purity_registered) },
    { name: "common shift", labels: labs, values: M.map((m) => m.purity_common) },
    { name: "own best move", labels: labs, values: M.map((m) => m.purity_own) },
  ], {
    x: 8.7, y: 4.0, w: 4.15, h: 2.95, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 45,
    chartColors: [HEX.accent6, HEX.dk1, HEX.accent2],
    catAxisOrientation: "maxMin", catAxisLabelFontSize: 10, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25, valAxisLabelFormatCode: "0%",
    valAxisLabelFontSize: 9, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "t", legendFontSize: 10, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
    showTitle: true, title: "Purity: domain cells in its own nucleus", titleFontSize: 11, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
    objectName: "purity per domain",
  });
  s.addNotes(notes);
  return s;
}

pres.addSection({ title: "Cases" });
const [c1, c2] = CASES;
caseSlide(c1,
  "One shift moves the whole neighbourhood into its nuclei",
  "AV 2616 and every nearby domain that misses its nucleus need about the same move: a local registration error",
  `Zhuang ABCA-1, section 70, left side. Left panel: discrete domains (outlines) over the CCF nuclei as registered (shaded, labelled). Right panel: the same domains moved by one common shift of ${c1.common_shift_um} µm; the CCF stays put. The shift key shows each domain's own best move from a common origin: they bunch together around the common shift. Bars: purity (share of the domain's cells registered to its own nucleus) as registered, after the common shift, and after the domain's own best move. The common shift recovers at least half of each domain's own gain (✓) for all five, so the test calls this registration. Yao has 2616 aligned without any shift, which is the two-brain confirmation.`);
caseSlide(c2,
  "Neighbours that need different moves: not registration",
  "AM 2675 needs 190 µm dorsally; the best shift for its neighbourhood fixes only the RT domains",
  `Yao 2023, section 43, right side. 2675's own best move is 190 µm dorsal (into AM). Its shifted neighbours want moves in different directions (shift key: arrows scatter), and the best single shift for the group, ${c2.common_shift_um} µm, fixes the RT domains but none of the others, and does nothing for 2675 (purity 0.44 before and after). Verdict offset_unresolved: the type may extend beyond the CCF nucleus, the CCF boundary may be off, or the registration error may be non-rigid here. Its domain sits across AM, VM and PR as registered. Zhuang ABCA-1 has 2675 aligned, so the two-brain reference calls this case registration: this is one of the 8 misses on the next slide.`);

// ---------- Slide 3: does the neighbour test separate the two? ----------
pres.addSection({ title: "Success and failure" });
let s = pres.addSlide({ masterName: "Content", sectionTitle: "Success and failure" });
const cf = (a, b) => Q.confusion[`${a}|${b}`] || 0;
const rc = cf("registration", "registration_corrected"), pc = cf("persistent", "registration_corrected");
const ru = cf("registration", "offset_unresolved"), pu = cf("persistent", "offset_unresolved");
s.addText(`A second brain confirms ${rc} of ${rc + pc} "registration" calls`, { placeholder: "title" });
s.addText("Where Yao and Zhuang ABCA-1 share a cluster: registration differs between brains, biology and the atlas do not", { placeholder: "sub" });
s.addChart(pres.charts.BAR, [
  { name: "registration (aligned in the other brain)", labels: Q.bins, values: Q.hist.registration },
  { name: "persistent (same offset in both brains)", labels: Q.bins, values: Q.hist.persistent },
], {
  x: 0.6, y: 1.75, w: 6.3, h: 4.6, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
  chartColors: [HEX.accent2, HEX.accent4],
  catAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  catAxisTitle: "Section tests in which the neighbours share the shift", showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisTitleColor: HEX.dk2,
  valAxisTitle: "cases", showValAxisTitle: true, valAxisTitleFontSize: 12, valAxisTitleColor: HEX.dk2,
  valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt", valAxisMajorUnit: 2,
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelColor: HEX.dk1,
  showLegend: true, legendPos: "t", legendFontSize: 12, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
  objectName: "neighbour agreement by reference",
});
s.addText("Half or more → called registration", { x: 3.85, y: 6.42, w: 3.0, h: 0.3, fontSize: 11, color: C.accent2, bold: true, margin: 0, align: "center", isTextBox: true });
s.addText("Under half → unresolved", { x: 0.9, y: 6.42, w: 2.9, h: 0.3, fontSize: 11, color: C.accent4, bold: true, margin: 0, align: "center", isTextBox: true });

// Call table: one-brain call (rows) x two-brain reference (columns).
const hd = (t) => ({ text: t, options: { bold: true, color: HEX.dk1, fontSize: 13, fill: { color: "F2F4F6" }, align: "center", valign: "middle" } });
const cell = (n, good) => ({ text: String(n), options: { fontSize: 26, bold: true, color: good ? HEX.accent2 : HEX.accent1, align: "center", valign: "middle", fontFace: THEME.headFontFace } });
const lab = (t) => ({ text: t, options: { fontSize: 13, bold: true, color: HEX.dk2, valign: "middle" } });
s.addText("One-brain call against the two-brain reference", { x: 7.4, y: 1.75, w: 5.4, h: 0.3, fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
s.addTable([
  [{ text: "", options: {} }, hd("registration"), hd("persistent")],
  [lab("registration_corrected"), cell(rc, true), cell(pc, false)],
  [lab("offset_unresolved"), cell(ru, false), cell(pu, true)],
], { x: 7.4, y: 2.15, w: 5.4, colW: [2.4, 1.5, 1.5], rowH: [0.42, 0.72, 0.72], border: { type: "solid", pt: 0.75, color: "D5DBE1" }, fontFace: "Calibri", objectName: "call table" });
const stat = (x, y, big, head, body, col, name) => s.addText([
  { text: big, options: { fontSize: 30, bold: true, color: col, fontFace: THEME.headFontFace, breakLine: true } },
  { text: head, options: { fontSize: 13, bold: true, color: C.text1, breakLine: true } },
  { text: body, options: { fontSize: 11.5, color: C.text2 } },
], { x, y, w: 2.6, h: 1.75, valign: "top", margin: 0, isTextBox: true, objectName: name });
stat(7.4, 4.35, `${Math.round(100 * rc / (rc + pc))}%`, "registration calls right", `${rc} of ${rc + pc}. A shared shift is usable from one brain.`, C.accent2, "precision");
stat(10.2, 4.35, `${Math.round(100 * pu / (ru + pu))}%`, "unresolved calls persistent", `${pu} of ${ru + pu}: a coin toss. One brain cannot show a real offset.`, C.accent1, "unresolved");
s.addText(`Registration cases found: ${rc} of ${rc + ru} (an earlier test, each domain's own shift applied to its neighbours, found 4).`, { x: 7.4, y: 6.2, w: 5.4, h: 0.55, fontSize: 11.5, color: C.text2, margin: 0, isTextBox: true });
s.addNotes(`Reference: ${Q.n_pairs} type pairs where both datasets have the same cluster with the same main structure. "Registration" = aligned in one brain, shifted in the other (registration differs between brains). "Persistent" = shifted in both with directions agreeing (cosine ≥ 0.5), or across the boundary in both (4 across-boundary and 1 unverified not shown in the table). Bars show, for each shifted case, the share of its section-side tests in which one common shift recovered at least half of its own and most neighbours' purity gain. Registration cases lean to the right, persistent ones to the left, but they overlap; the threshold at half gives the table. Caveats: small numbers (33 shifted cases); the persistent reference is itself a proxy — a CCF boundary error or a shared registration bias would also persist, and would pass the neighbour test (2598 MH is called registration in both brains though its offset persists, likely such a case).`);

// ---------- Slide 4: fit alone does not discriminate ----------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Success and failure" });
s.addText("A better fit after a shift is not evidence of registration error", { placeholder: "title" });
s.addText("Purity before and after each domain's own best move, for the two-brain cases: real offsets gain as much as registration errors", { placeholder: "sub" });
const SL = Q.slope;
const ser = SL.map((r) => ({ name: `${r.label} (${r.dataset.startsWith("yao") ? "Yao" : "ABCA-1"})`, labels: ["as registered", "after own best move"], values: [r.p0, r.p1] }));
s.addChart(pres.charts.LINE, ser, {
  x: 0.6, y: 1.7, w: 7.4, h: 5.2,
  chartColors: SL.map((r) => (r.ref === "registration" ? HEX.accent2 : HEX.accent4)),
  lineSize: 1.5, lineDataSymbol: "circle", lineDataSymbolSize: 6,
  catAxisLabelFontSize: 13, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  valAxisMinVal: 0.2, valAxisMaxVal: 1, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0%",
  valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt",
  valAxisTitle: "purity", showValAxisTitle: true, valAxisTitleFontSize: 12, valAxisTitleColor: HEX.dk2,
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: false, objectName: "purity slopes",
});
const P = Q.purity;
const pct = (x) => `${Math.round(100 * x)}%`;
const blk = (y, col, head, p, body, name) => s.addText([
  { text: head, options: { fontSize: 15, bold: true, color: col, breakLine: true } },
  { text: `${pct(p.before)} → ${pct(p.after)}`, options: { fontSize: 30, bold: true, color: col, fontFace: THEME.headFontFace, breakLine: true } },
  { text: body, options: { fontSize: 12, color: C.text2 } },
], { x: 8.5, y, w: 4.3, h: 1.6, valign: "top", margin: 0, isTextBox: true, objectName: name });
blk(1.8, C.accent2, `Registration (n = ${P.registration.n})`, P.registration, "median purity; aligned in the other brain", "reg block");
blk(3.55, C.accent4, `Persistent (n = ${P.persistent.n})`, P.persistent, "median purity; the same offset in both brains", "pers block");
s.addText("Within 250 µm almost any domain can be slid into some patch of its nucleus. What separates registration is that the neighbours move with it (previous slide), not the size of the gain.", { x: 8.5, y: 5.35, w: 4.3, h: 1.4, fontSize: 13, color: C.text1, italic: true, margin: 0, isTextBox: true, objectName: "takeaway" });
s.addNotes("Each line is one shifted case from the two-brain reference (teal: registration; grey: persistent). Purity is pooled over the type's sections. The persistent cases improve at least as much, so a purity threshold after shifting cannot by itself be read as a registration correction; this is why report 5 tests whether nearby domains share the move.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
