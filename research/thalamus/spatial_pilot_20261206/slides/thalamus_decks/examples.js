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

// (0) AD → 2614: mapping a discrete type
pres.addSection({ title: "Discrete domain" });
let s = pres.addSlide({ masterName: "Content", sectionTitle: "Discrete domain" });
s.addText("Anterodorsal → 2614: a discrete domain that fills the nucleus", { placeholder: "title" });
s.addText("Classical type: Anterodorsal thalamic nucleus (AD) excitatory projection neuron → WMB cluster 2614 AD Serpinb7 Glut_1", { placeholder: "sub" });
s.addImage({ path: "ex_ad.png", x: 0.6, y: 1.6, w: 6.4, h: 4.75, altText: "One coronal section of the Yao 2023 MERFISH brain: cluster 2614 cells (dark) form a compact domain (orange outline) that lies within the anterodorsal nucleus as registered (ochre outline).", objectName: "AD section" });
key(s, 0.6, 6.45, HEX.dk1, "2614 cells", "dot");
key(s, 2.3, 6.45, HEX.accent1, "its domain", "line");
key(s, 3.95, 6.45, HEX.accent3, "AD as registered", "line");
tile(s, 7.4, 1.6, 5.35, "D", "Discrete domain", "Found from 2614's own cells in each MERFISH section: it holds 93% of them, and 91% of its cells are registered to AD.", C.accent2, "dom");
tile(s, 7.4, 2.65, 5.35, "NT", "Neurotransmitter", "Glutamatergic in the literature; 2614 is Glut in the atlas, with vGlut1 and vGlut2 high and Gad1/Gad2 at the detection floor.", C.accent2, "nt");
tile(s, 7.4, 3.7, 5.35, "M", "Markers", "Htr2a and C1ql2, the classical AD markers, are differentially expressed in 2614 against AV and the rest of the thalamus, but not against the other AD cluster, 2613.", C.accent2, "mk");
tile(s, 7.4, 4.95, 5.35, "AT", "Annotation transfer", "Kapustina et al. 2024 AD cells land on 2614: F1 0.97.", C.accent2, "at");
card(pres, s, C, 7.4, 5.9, 5.35, 0.95, "Reading", ["Location and markers place it in AD; annotation transfer picks 2614 of the two AD clusters."], C.text1, "read", 13);
s.addNotes("Classical node anterodorsal_thalamic_nucleus_excitatory_neuron (CL mapping BROAD to CL:4023068 thalamic excitatory neuron). NT: glutamatergic (CL:0000679), sources PMID:36476860 (embryonic scRNA-seq lineage; quote 254404676_7a6fba23) and PMID:32132227 (review; quote 212418354_a6d63cfa); edge NT comparison CONSISTENT (atlas Glut). Atlas mean expression on 2614: Slc17a7 9.5, Slc17a6 9.5, Gad1 0.1, Gad2 0.1 (precomputed_stats_ABC_revision_230821.h5). Discrete domain (thalamus-colocation report 4): the cluster's share of all cells, smoothed over 50 µm in each section's own coordinates; the domain is where that share is at least half its typical value. 2614: 93% of cells in the domain; purity 0.91 (cells inside the domain registered to AD). Markers: node anterodorsal_thalamic_nucleus_excitatory_neuron, Htr2a 3.38 and C1ql2 9.09 on 2614 (KB edge property comparisons). DE (CAP on demand, run de_run_20261206_wmb_th_atn_clusters_2613_2614_2615_2616, TH Glut partition): C1ql2 rank 1 by score vs the rest, 2 and 5 vs AV 2616 and 2615; Htr2a rank 7 by logFC vs the rest, 13 and 20 vs AV 2615 and 2616; neither separates 2614 from AD 2613. Annotation transfer is what picks 2614 over 2613. AT: run at_run_20261202_kapustina2024_atn_nuclei_mmc_wmbv1, source AD, F1 0.97, coverage 0.95, purity 1.00 (spatial pilot step 5). The KB edge is not yet scored by gen-report.");

// (a) TRN Spp1 core → 1604
pres.addSection({ title: "TRN core" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "TRN core" });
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

// (b2) PVT: the paper's markers peak on the same clusters
const PM = JSON.parse(fs.readFileSync(__dirname + "/pvt_markers.json", "utf8"));
pres.addSection({ title: "PVT markers" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "PVT markers" });
s.addText("PVT: each type's markers peak on the cluster it maps to", { placeholder: "title" });
s.addText("Mean expression in the atlas of the markers recorded for each Gao et al. 2023 type, on the four clusters", { placeholder: "sub" });
const CLS = ["2626", "2624", "2621", "2639"];
const TYPES = [["pvt4_gao2023_neuron", "PVT4", "2626"], ["pvt3_gao2023_neuron", "PVT3", "2624"], ["pvt1_gao2023_neuron", "PVT1", "2621"], ["pvt2_gao2023_neuron", "PVT2", "2639"]];
const blend = (f) => { const a = [0xff, 0xff, 0xff], b = [0x1b, 0x99, 0x8b]; return a.map((x, i) => Math.round(x + (b[i] - x) * f).toString(16).padStart(2, "0")).join("").toUpperCase(); };
const head = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text1 }, align: "center" } });
const rows = [[head("Type"), head("Marker"), ...CLS.map(head)]];
TYPES.forEach(([id, name, own]) => {
  const v = PM[id].values;
  PM[id].markers.forEach((g, i) => {
    const vals = CLS.map((c) => v["CS20230722_CLUS_" + c][g]);
    const mx = Math.max(...vals);
    rows.push([
      { text: i === 0 ? `${name} → ${own}` : "", options: { bold: true, color: C.text1 } },
      { text: g, options: { italic: true, color: C.text2 } },
      ...vals.map((x, j) => ({ text: x.toFixed(1), options: { align: "center", fill: { color: blend(Math.min(x / mx, 1) * 0.85) },
        color: x / mx > 0.6 ? C.background1 : C.text1, bold: CLS[j] === own } })),
    ]);
  });
});
s.addTable(rows, { x: 0.6, y: 1.65, w: 7.6, colW: [1.7, 1.5, 1.1, 1.1, 1.1, 1.1], fontSize: 13, fontFace: THEME.bodyFontFace,
  rowH: 0.42, margin: [2, 6, 2, 6], border: { type: "solid", pt: 0.5, color: "FFFFFF" }, valign: "middle", objectName: "PVT marker table" });
tile(s, 8.6, 1.75, 4.15, "1", "Front", "Hcrtr1 and Npsr1 (PVT4) peak on 2626; Npffr1 (PVT3) on 2624. Insrr is shared by the two front clusters.", C.accent3, "front");
tile(s, 8.6, 3.2, 4.15, "2", "Back", "Esr1 and Drd2 (PVT1) peak on 2621.", C.accent2, "back");
tile(s, 8.6, 4.4, 4.15, "3", "Ventral edge", "Col12a1, Pde3a and Calb1 (PVT2) peak on 2639: markers and position agree, though the atlas files 2639 under CM–IAD.", C.accent1, "edge");
s.addText("Shading: each row scaled to its highest value. Bold: the cluster that type maps to.", { x: 0.6, y: 6.45, w: 7.6, h: 0.35, fontSize: 11, color: C.accent4, margin: 0, isTextBox: true, objectName: "table note" });
s.addNotes("Expression: TaxonomyDB.expression (precomputed_stats_ABC_revision_230821.h5), mean per cluster, markers pinned by each node's NCBI Gene IDs. Markers are those recorded on the KB nodes (the paper's ISH-validated sets, plus Calb1 for PVT2). Mapping: annotation-transfer best cluster per Gao source label (spatial pilot step 5); PVT1, PVT3 and PVT4 also have Stage B edges on the pilot branch (step 3), with these markers CONSISTENT and marker-based discovery rank 1. PVT2 has no edge yet.");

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
