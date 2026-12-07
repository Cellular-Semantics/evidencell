const pptxgen = require("pptxgenjs");
const fs = require("fs");
const { applyTheme } = require("/Users/do12/.claude/skills/synced/fa0629fa-ddca-403f-8e46-0ef6afa8e118_e9a0416e-746c-450b-bd8e-b75dee467c16/pptx/scripts/apply_theme.js");

const D = JSON.parse(fs.readFileSync("slide_data.json", "utf8"));
const THEME = {
  name: "Thalamic domains",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "12263A", lt1: "FFFFFF", dk2: "3D4F61", lt2: "F2F4F6",
    accent1: "E4572E", accent2: "1B998B", accent3: "B07A1E", accent4: "8A96A3",
    accent5: "12263A", accent6: "C9D1D9", hlink: "1B998B", folHlink: "3D4F61",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Discrete domains and thalamic nuclei";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "Content",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.7, fontSize: 30, bold: true, color: C.text1, fontFace: THEME.headFontFace, align: "left", valign: "top", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.6, y: 1.12, w: 12.1, h: 0.45, fontSize: 16, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "" } },
    { text: { text: "WMB taxonomy (CCN20230722) · Yao 2023 MERFISH, checked on Zhuang ABCA-1 · cell-positions 0.4.0, thalamus-colocation reports 4–5", options: { x: 0.6, y: 7.05, w: 10.5, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.05, w: 0.4, h: 0.3, fontSize: 10, color: C.accent4 },
});

const step = (slide, n, head, body, x, y, w, col) => {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: col }, line: { color: col }, objectName: `step${n} badge` });
  slide.addText(String(n), { x, y, w: 0.42, h: 0.42, fontSize: 15, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `step${n} number` });
  slide.addText([
    { text: head, options: { bold: true, color: C.text1, fontSize: 16, breakLine: true } },
    { text: body, options: { color: C.text2, fontSize: 14 } },
  ], { x: x + 0.6, y: y - 0.04, w: w - 0.6, h: 1.25, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true, objectName: `step${n} text` });
};

const swatch = (slide, x, y, col, label, kind) => {
  if (kind === "dot") slide.addShape(pres.shapes.OVAL, { x, y: y + 0.07, w: 0.14, h: 0.14, fill: { color: col }, line: { color: col } });
  else if (kind === "dash") slide.addShape(pres.shapes.LINE, { x, y: y + 0.14, w: 0.3, h: 0, line: { color: col, width: 2, dashType: "dash" } });
  else slide.addShape(pres.shapes.LINE, { x, y: y + 0.14, w: 0.3, h: 0, line: { color: col, width: 3 } });
  slide.addText(label, { x: x + 0.38, y, w: 2.9, h: 0.28, fontSize: 12, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
};

// ---------- Slide 1: concept ----------
pres.addSection({ title: "Discrete domains" });
let s = pres.addSlide({ masterName: "Content", sectionTitle: "Discrete domains" });
s.addText("Discrete domains: where a type sits, without registration", { placeholder: "title" });
s.addText("Each section's own coordinates first; the CCF atlas only at the comparison step", { placeholder: "sub" });
s.addImage({ path: "concept_2614.png", x: 0.6, y: 1.8, w: 5.95, h: 4.42, altText: "One coronal section: cells of cluster 2614 AD Serpinb7 Glut_1 in dark dots, its domain outlined in orange, the anterodorsal nucleus as registered outlined in ochre around it.", objectName: "concept figure" });
swatch(s, 0.7, 6.3, HEX.dk1, "2614 AD Serpinb7 Glut_1 cells", "dot");
swatch(s, 3.55, 6.3, HEX.accent1, "its domain", "line");
swatch(s, 5.0, 6.3, HEX.accent3, "AD as registered", "line");
step(s, 1, "Share surface", "The type's share of all cells, on a 10 µm grid smoothed over 50 µm, per section, in native coordinates.", 7.1, 1.95, 5.6, C.text1);
step(s, 2, "Domain, and whether it is discrete", "Where the share is at least half its typical value. Discrete: ≥ 60% of the type's cells inside, ≤ 10% of the tissue, ≥ 20× rarer beyond 200 µm.", 7.1, 3.2, 5.6, C.accent1);
step(s, 3, "Compare with the nucleus", "Purity: of the cells inside the domain, the share CCF registration paints as the type's main structure.", 7.1, 4.6, 5.6, C.accent3);
s.addText([
  { text: `${D.concept.purity.toFixed(2)}`, options: { fontSize: 40, bold: true, color: C.accent3, fontFace: THEME.headFontFace, breakLine: true } },
  { text: `purity for 2614 in AD, with ${Math.round(D.concept.frac_in_domain * 100)}% of its cells in the domain`, options: { fontSize: 14, color: C.text2 } },
], { x: 7.7, y: 5.6, w: 5.0, h: 1.1, valign: "middle", margin: 0, isTextBox: true, objectName: "purity callout" });
s.addNotes("Report 4 finds each type's domain in the section's own coordinates, so CCF registration error does not blur its edge. Registration enters only when the domain is compared with the nucleus, through each cell's registered label. 2614 AD Serpinb7 Glut_1 is the clean case: its domain lines up with AD as registered.");

// ---------- Slide 2: shift map ----------
pres.addSection({ title: "Registration shift" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Registration shift" });
s.addText("A shift is registration only if neighbours share it", { placeholder: "title" });
s.addText("Every discrete domain in one section and side. Arrow: the move each domain needs to fit its own nucleus", { placeholder: "sub" });
s.addImage({ path: "shift_map.png", x: 0.9, y: 1.62, w: 11.5, h: 5.18, altText: "Two maps of discrete domains with arrows. Left, Zhuang ABCA-1 section 70: AV 2616 and its neighbours (AV 2615, AM 2674, RT 1593 and 1602) need roughly the same move, close to the common shift. Right, Yao section 43: AM 2675 needs a 190 µm move that its neighbours do not share; their arrows point different ways.", objectName: "shift map" });
const leg = (x, col, label, kind) => swatch(s, x, 6.78, col, label, kind);
leg(0.9, HEX.accent2, "fixed by the group's common shift", "line");
leg(4.15, HEX.accent1, "not fixed by it", "line");
leg(6.15, HEX.dk1, "common shift (focus domain)", "dash");
leg(9.15, HEX.accent6, "aligned domains", "line");
s.addNotes(`Left: Zhuang ABCA-1, section 70, left side. AV 2616 and the nearby domains that also need a move (AV 2615, AM 2674, RT 1593 and 1602) are all fixed by one common shift of about 140 µm: a local registration error. Yao has 2616 aligned as registered. Right: Yao section 43, right side. AM 2675 needs 190 µm dorsally, which its shifted neighbours do not share; their own moves point different ways. Its domain is painted AM, VM and PR, so the shift may be moving it onto the adjacent part of the atlas: verdict offset_unresolved. Against two brains, a "shared shift" call agreed ${D.val.reg_ok} of ${D.val.reg_called} times; a "not shared" call was right only ${D.val.unres_persist} of ${D.val.unres_called}, so one brain can support a correction but cannot show a real offset.`);

// ---------- Slide 3: by nucleus ----------
pres.addSection({ title: "All thalamic domains" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "All thalamic domains" });
s.addText(`${D.totals.aligned} domains fit their nucleus; a shared shift adds ${D.totals.shift}`, { placeholder: "title" });
s.addText(`All ${D.n_all} discrete thalamic clusters in Yao 2023, by the nucleus most of their cells are in. Shown: the ${D.n_nuclei} nuclei with a fitting domain`, { placeholder: "sub" });
const T = D.table;
const series = [
  ["Fits as registered", "aligned"], ["Fits after a shared shift", "shift"],
  ["Off the nucleus, unresolved", "unresolved"], ["Crosses the boundary", "across"],
].map(([name, k]) => ({ name, labels: T.map((r) => r.nucleus), values: T.map((r) => r[k].length) }));
s.addChart(pres.charts.BAR, series, {
  x: 0.6, y: 1.65, w: 8.4, h: 5.25, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 40,
  chartColors: [HEX.dk1, HEX.accent2, HEX.accent4, HEX.accent6],
  catAxisOrientation: "maxMin", catAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt", valAxisMaxVal: 20, valAxisMajorUnit: 5,
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "t", legendFontSize: 12, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
  showValue: false, objectName: "domains by nucleus",
});
const stat = (y, n, head, body, col, name) => {
  s.addText([
    { text: String(n), options: { fontSize: 32, bold: true, color: col, fontFace: THEME.headFontFace, breakLine: true } },
    { text: head, options: { fontSize: 14, bold: true, color: C.text1, breakLine: true } },
    { text: body, options: { fontSize: 12, color: C.text2 } },
  ], { x: 9.4, y, w: 3.35, h: 1.3, valign: "top", margin: 0, isTextBox: true, objectName: name });
};
stat(1.65, D.totals.aligned, "fit as registered", "most of the domain inside its nucleus", C.text1, "aligned stat");
stat(2.97, D.totals.shift, "fit after a shared shift", "nearby domains need the same move: local registration error", C.accent2, "shift stat");
stat(4.29, D.totals.unresolved, "off the nucleus, unresolved", "the move is not shared; one brain cannot tell registration from biology", C.accent4, "unresolved stat");
stat(5.61, D.totals.across, "cross the boundary", "no move within the registration error fits it", C.accent4, "across stat");
const ids = T.map((r) => `${r.nucleus}: fits ${r.aligned.join(" ") || "-"}; after shift ${r.shift.join(" ") || "-"}; unresolved ${r.unresolved.join(" ") || "-"}; across ${r.across.join(" ") || "-"}`).join("\n");
s.addNotes(`Cluster numbers (CS20230722_CLUS_####) by nucleus:\n${ids}\n\nCategories: fits as registered = at least 75% of the domain's registered cells painted with the nucleus. After a shared shift = a move within the registration error fits it and the nearby domains that also need a move share it (or, without such neighbours, the move varies between sections). Unresolved = a move fits it but is not shared, or is the same in every section; a second brain can help, but ABCA-1 lacks most of these clusters. Across = no move up to the registration error (180 µm) fits it.`);

(async () => {
  await pres.writeFile({ fileName: "discrete_domains_thalamus.pptx" });
  await applyTheme("discrete_domains_thalamus.pptx", THEME);
  console.log("written");
})();
