const fs = require("fs");
const { THEME, HEX, D, newDeck, card, quote, save } = require("./lib");
const { atBest, mapped } = require("./common_data");

const { pres, C } = newDeck("Thalamus mapping examples");
const L = JSON.parse(fs.readFileSync(__dirname + "/at_levels.json", "utf8"));
const f2 = (v) => Number(v).toFixed(2);
const chartBase = {
  catAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  legendFontSize: 12, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
};
// Evidence tile: coloured disc with a short tag, then head and body.
const tile = (s, x, y, w, tag, head, body, col, name) => {
  s.addShape(pres.shapes.OVAL, { x, y: y + 0.05, w: 0.5, h: 0.5, fill: { color: col }, line: { color: col }, objectName: `${name} disc` });
  s.addText(tag, { x, y: y + 0.05, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `${name} tag` });
  s.addText([{ text: head, options: { bold: true, fontSize: 15, color: C.text1, breakLine: true } }, { text: body, options: { fontSize: 13, color: C.text2 } }],
    { x: x + 0.7, y, w: w - 0.7, h: 1.05, valign: "top", margin: 0, paraSpaceAfter: 2, isTextBox: true, objectName: `${name} text` });
};

// Legend: a dot or line swatch and a label.
const key = (s, x, y, col, label, kind) => {
  if (kind === "dot") s.addShape(pres.shapes.OVAL, { x, y: y + 0.08, w: 0.14, h: 0.14, fill: { color: col }, line: { color: col } });
  else s.addShape(pres.shapes.LINE, { x, y: y + 0.15, w: 0.3, h: 0, line: { color: col, width: 2, dashType: kind === "dash" ? "dash" : "solid" } });
  s.addText(label, { x: x + 0.36, y, w: 3.2, h: 0.3, fontSize: 12, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
};

// (a) TRN Spp1 core → 1604
pres.addSection({ title: "TRN core" });
let s = pres.addSlide({ masterName: "Content", sectionTitle: "TRN core" });
s.addText("TRN Spp1 core → cluster 1604: three lines of evidence agree", { placeholder: "title" });
s.addText("Whole Mouse Brain taxonomy, thalamic reticular nucleus (RT) clusters", { placeholder: "sub" });
s.addImage({ path: "ex_trn.png", x: 0.6, y: 1.6, w: 5.3, h: 4.8, altText: "One coronal section of the Yao 2023 MERFISH brain through the reticular nucleus: cluster 1604 cells (teal) fill the middle of the RT sheet, the other RT clusters (ochre) its rim and ventral end.", objectName: "TRN section" });
key(s, 0.6, 6.5, HEX.accent2, "1604 (Spp1 core)", "dot");
key(s, 2.55, 6.5, HEX.accent3, "other RT clusters (Ecel1)", "dot");
key(s, 4.9, 6.5, HEX.dk1, "RT as registered", "dash");
const trn = [...D.trn].sort((a, b) => parseFloat(b.Spp1) - parseFloat(a.Spp1));
const lab = trn.map((r) => r.label.split(" ")[0]);
s.addChart(pres.charts.BAR, [
  { name: "1604", labels: lab, values: trn.map((r) => (r.label.startsWith("1604") ? parseFloat(r.Spp1) : 0)) },
  { name: "other RT clusters", labels: lab, values: trn.map((r) => (r.label.startsWith("1604") ? 0 : parseFloat(r.Spp1))) },
], { ...chartBase, x: 6.3, y: 1.55, w: 6.45, h: 1.85, barDir: "col", barGrouping: "stacked", barGapWidthPct: 35,
  chartColors: [HEX.accent2, HEX.accent3], valAxisMaxVal: 8, valAxisMajorUnit: 4, catAxisLabelRotate: 270, catAxisLabelFontSize: 9, valAxisLabelFontSize: 9,
  showLegend: false, showTitle: true, title: "Spp1 in the 16 RT clusters (atlas mean expression)", titleFontSize: 11, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
  objectName: "Spp1 by RT cluster" });
const c1 = D.step1.find((r) => r.node === "trn_spp1_core_neuron" && r.cluster.endsWith("1604"));
const a1 = L.trn_spp1_core_neuron.find((m) => m.level === "CLUSTER");
tile(s, 6.3, 3.6, 6.45, "1", "Expression", "The only Spp1-high RT cluster; the other 15 express Ecel1, the shell marker.", C.accent2, "expr");
tile(s, 6.3, 4.6, 6.45, "2", "Annotation transfer", `Li et al. 2020 Spp1+ cells land on 1604: F1 ${f2(a1.f1)}.`, C.accent2, "at");
tile(s, 6.3, 5.6, 6.45, "3", "Location", "Inside RT in both MERFISH brains, in the middle of the sheet, with the Ecel1 clusters at its rim.", C.accent2, "loc");
s.addNotes("Mapping: TRN Spp1 core neuron → 1604 RT-ZI Gnb3 Gaba_5, close match, moderate confidence (evidencell KB at df594a38). Expression: atlas mean expression (precomputed_stats_ABC_revision_230821.h5). AT: run at_run_20261117_li2020_trn_spp1ecel1_mmc_wmbv1; the query was log2CPM, so F1 is indicative. Location and position: spatial pilot steps 1 and 2 (Yao 2023 and Zhuang ABCA-1 MERFISH). The other 15 RT clusters are all Ecel1-high: the atlas splits the shell across many clusters.");

// (b) PVT: where the paper puts each type, and where its atlas cluster sits
pres.addSection({ title: "PVT" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "PVT" });
s.addText("PVT: each type lands on a cluster where the paper places it", { placeholder: "title" });
s.addText("Gao et al. 2023 PVT types, mapped by annotation transfer, against cluster positions in MERFISH", { placeholder: "sub" });
const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, fontSize: 13 } });
const row = (type, paper, cl, col, where, fill) => [
  { text: type, options: { bold: true, color: C.text1, fill: { color: fill } } },
  { text: paper, options: { color: C.text2, fill: { color: fill } } },
  { text: cl, options: { bold: true, color: col, fill: { color: fill } } },
  { text: where, options: { color: C.text2, fill: { color: fill } } },
];
s.addTable([
  [hdr("Gao type (marker)"), hdr("Where the paper puts it"), hdr("Lands on"), hdr("Where that cluster sits")],
  row("PVT4 (Hcrtr1)", "antero-medial", "2626", C.accent3, "front of PVT", HEX.lt2),
  row("PVT3 (Npffr1)", "antero-lateral", "2624", C.accent3, "front of PVT", "FFFFFF"),
  row("PVT1 (Esr1)", "posterior, dorsal to ventral", "2621", C.accent2, "back of PVT", HEX.lt2),
  row("PVT2 (Col12a1)", "ventral edge of posterior PVT", "2639", C.accent1, "below the back of PVT (a CM–IAD cluster)", "FFFFFF"),
], { x: 0.6, y: 1.65, w: 7.6, colW: [1.75, 2.35, 0.95, 2.55], fontSize: 13, fontFace: THEME.bodyFontFace, rowH: 0.48,
  margin: [3, 6, 3, 6], border: { type: "none" }, valign: "middle", objectName: "PVT types table" });
quote(s, C, "PVT4/Hcrtr1 cells were localized more antero-medially (PVT4AM), whereas PVT3/Npffr1 cells were expressed more antero-laterally (PVT3AL). Also, while PVT1/Esr1 cells were located across the dorso-ventral axis of the pPVT (PVT1P), PVT2/Col12a1 cells were restricted to the ventral portion of the pPVT and seemed to have the strongest expression at the bottom ‘edge’ of the pPVT (PVT2edge).",
  "Gao et al. 2023 (eLife), as quoted in the evidencell KB", { x: 0.6, y: 4.3, w: 7.6, h: 1.75, objectName: "Gao quote" });
s.addText("Medial vs lateral (PVT4 vs PVT3) is not resolved in MERFISH: both clusters sit within about 150 µm of the midline.",
  { x: 0.6, y: 5.95, w: 7.6, h: 0.5, fontSize: 12, color: C.accent4, margin: 0, valign: "top", isTextBox: true, objectName: "ML note" });
s.addImage({ path: "ex_pvt.png", x: 8.55, y: 1.65, w: 4.2, h: 3.0, altText: "Side view of the PVT near the midline from the Yao 2023 sections: 2624/2626 at the front, 2621 further back, 2639 below the back of PVT.", objectName: "PVT side view" });
key(s, 8.55, 4.75, HEX.accent3, "2624, 2626", "dot");
key(s, 10.05, 4.75, HEX.accent2, "2621", "dot");
key(s, 11.3, 4.75, HEX.accent1, "2639", "dot");
s.addText("Side view near the midline, anterior to the left. Each slanted streak is one coronal section of the Yao 2023 brain.",
  { x: 8.55, y: 5.15, w: 4.2, h: 0.8, fontSize: 11, color: C.accent4, margin: 0, valign: "top", isTextBox: true, objectName: "side view caption" });
s.addNotes("Paper positions: Gao et al. 2023 (PMID:36867023), quote_key 251021326_644f9bee (and 251021326_d84aa264 for anterior vs posterior bias). Lands on: the annotation-transfer best cluster for each Gao source label (spatial pilot step 5). Cluster positions: median CCF position of each cluster's registered cells in Yao 2023 and Zhuang ABCA-1 (spatial pilot): 2624/2626 AP about 5.7–5.8 mm, 2621 6.5–6.8 mm, 2639 6.1–6.3 mm and more ventral than 2621 in both brains. 2639 is a CM-IAD-CL-PCN cluster; PVT2edge cells at the bottom edge of posterior PVT may be registered to the nucleus below. Median distance from the midline 120–150 µm for both 2624 and 2626, so the paper's medial vs lateral split is below what this resolves.");

// (c) dLGN interneuron → 0872
pres.addSection({ title: "dLGN interneuron" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "dLGN interneuron" });
s.addText("dLGN interneurons map to a superior colliculus type", { placeholder: "title" });
s.addText("Annotation transfer of Bakken et al. 2021 dLGN GABAergic interneurons (Chrna1–3) to the Whole Mouse Brain taxonomy", { placeholder: "sub" });
const din = mapped.find((r) => r.id === "dlgn_gabaergic_interneuron");
s.addImage({ path: "ex_dlgn.png", x: 0.6, y: 1.9, w: 7.5, h: 3.57, altText: "Two coronal sections of the Yao 2023 brain: supertype 0872 cells (teal) are scattered through the dorsal lateral geniculate (left) and dense in the superficial superior colliculus (right).", objectName: "0872 sections" });
s.addText("dLGN", { x: 0.6, y: 1.6, w: 3.6, h: 0.3, fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
s.addText("Superior colliculus", { x: 4.35, y: 1.6, w: 3.6, h: 0.3, fontSize: 13, bold: true, color: C.accent3, margin: 0, isTextBox: true });
key(s, 0.6, 5.55, HEX.accent2, "supertype 0872 cells", "dot");
quote(s, C, "during early postnatal development Sox14/Otx2-expressing precursor cells migrate from the dorsal midbrain to generate dLGN- INs.",
  "Jager et al. 2016, as quoted in the evidencell dLGN interneuron report", { x: 0.6, y: 5.95, w: 7.5, h: 0.95, objectName: "Jager quote" });
tile(s, 8.4, 1.75, 4.35, "AT", "All cells, one SC supertype", "Annotation transfer puts all Bakken et al. 2021 dLGN interneurons on supertype 0872, not on one cluster.", C.accent2, "at");
tile(s, 8.4, 3.05, 4.35, "M", "Markers fit", "Sox14, Otx2, Gad1 and Grm5 all consistent with 0872.", C.accent2, "mk");
tile(s, 8.4, 4.35, 4.35, "L", "Location does not", "Most 0872 cells are in the superior colliculus; only a minority in or near dLGN.", C.accent1, "loc");
card(pres, s, C, 8.4, 5.55, 4.35, 1.3, "Reading", ["Atlas type broader: dLGN interneurons are the thalamic part of a tectal-derived type."], C.text1, "read", 13);
s.addNotes("Mapping: dLGN local GABAergic interneuron → 0872 SCsg Gabrr2 Gaba_1, atlas type broader (skos:broadMatch), moderate confidence (evidencell KB at df594a38). AT run at_run_20261117_bakken2021_lgn_dlgnin_mmc_wmbv1, metrics by level from the edge's evidence; best cluster 3798 from its own edge. Location = region_fraction_100um. Quote verbatim from reports/thalamus/dlgn_gabaergic_interneuron_summary.md (quote_key 264044014_f908cf73).");

save(pres, "thalamus_example_slides.pptx");
