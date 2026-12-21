const { HEX, D, newDeck, stat, card, bullets, table, quote, save, node } = require("./lib");
const { SHORT, ORDER, REL, mapped, atBest } = require("./common_data");

const { pres, C } = newDeck("Thalamus mappings: detail for discussion");
const f2 = (v) => (v == null || v === "" ? "—" : Number(v).toFixed(2));
const confTxt = (c) => ({ text: c || "not scored", options: { bold: true, color: c === "MODERATE" ? C.accent2 : c === "LOW" ? C.accent3 : C.accent4 } });
const markerList = (b) => b.marker_detail.map(([p, v, a]) => `${p.startsWith("negative") ? "not " : ""}${v.split(";")[0]} (${a.toLowerCase()})`);
const chartBase = {
  catAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 11, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  legendFontSize: 12, legendColor: HEX.dk2, legendFontFace: "+mn-lt",
};
const sec = (t) => pres.addSection({ title: t });
const slide = (t) => pres.addSlide({ masterName: "Content", sectionTitle: t });

// 1. Cover
sec("Introduction");
let s = pres.addSlide({ masterName: "Cover", sectionTitle: "Introduction" });
s.addText("Thalamic cell types and the Whole Mouse Brain taxonomy", { placeholder: "title" });
s.addText("Current mappings, the evidence behind them, and open questions for discussion", { placeholder: "sub" });
stat(pres, s, C, 0.8, 4.6, 2.7, D.counts.nodes, "classical thalamic types", C.background1, true);
stat(pres, s, C, 3.7, 4.6, 2.7, D.counts.mapped_atlas, `mapped to atlas types (${D.counts.mapped_moderate} moderate)`, C.accent2, true);
stat(pres, s, C, 6.6, 4.6, 2.9, D.counts.with_at, "with annotation-transfer source data", C.accent6, true);
stat(pres, s, C, 9.5, 4.6, 2.9, D.counts.unmapped, "not yet mapped", C.accent1, true);
s.addNotes("All numbers come from the evidencell KB at commit df594a38 of the spatial-pilot-thalamus branch, before the spatial-pilot step 3 edges, and from the pilot's outputs in research/thalamus/spatial_pilot_20261206/.");

// 2. How to read
s = slide("Introduction");
s.addText("How to read the mappings", { placeholder: "title" });
s.addText("Each classical type is compared with Whole Mouse Brain (WMB, CCN20230722) atlas types at cluster, supertype, subclass or class level", { placeholder: "sub" });
card(pres, s, C, 0.6, 1.75, 5.9, 2.4, "Relationship", ["Close match: the atlas type and the classical type are the same population.",
  "Atlas type broader: the classical type is part of it. Atlas type narrower: it is part of the classical type."], C.text1, "rel");
card(pres, s, C, 6.85, 1.75, 5.9, 2.4, "Confidence", ["Moderate, low or refuted, from the evidence below. \"Not scored\": candidate edges from discovery, not yet reviewed.",
  "No mapping here is high confidence yet."], C.accent2, "conf");
card(pres, s, C, 0.6, 4.35, 5.9, 2.45, "Evidence lines", ["Markers: literature markers against atlas mean expression. NT: neurotransmitter.",
  "Location: atlas cells (MERFISH) in or within 100 µm of the region. AT: annotation transfer of a published dataset (F1, coverage, purity)."], C.accent3, "ev");
card(pres, s, C, 6.85, 4.35, 5.9, 2.45, "Spatial pilot (new)", ["Location gate: does the cluster form a compact domain inside the nucleus (allowing for registration error)?",
  "Position within the nucleus: depth in the TRN sheet; anterior–posterior position in PVT."], C.accent1, "pilot");

// 3. Overview
sec("Overview");
s = slide("Overview");
s.addText("All current mappings", { placeholder: "title" });
s.addText("Best atlas match per classical type; AD, AV and AM show the cluster annotation transfer ranks first", { placeholder: "sub" });
table(s, C, ["Region", "Classical type", "Best atlas match", "Relationship", "Confidence", "Markers", "AT F1"],
  mapped.map((r) => [r.group, SHORT[r.id], r.main.label, REL[r.main.rel], confTxt(r.main.conf), r.main.markers, f2(r.main.at_f1)]),
  { x: 0.6, y: 1.65, w: 12.1, colW: [1.0, 2.5, 3.3, 2.0, 1.4, 0.95, 0.95], rowH: 0.36, fontSize: 13, objectName: "overview table" });

// 4. ATN
sec("Anterior nuclei");
s = slide("Anterior nuclei");
s.addText("Anterior nuclei: AT and location agree; not yet scored", { placeholder: "title" });
s.addText("Annotation transfer of the Kapustina 2024 AD, AV and AM nuclei to WMB clusters (F1)", { placeholder: "sub" });
const atnClusters = ["2613", "2614", "2615", "2616", "2668", "2674", "2675", "2676"];
const atnNodes = [["AD", "anterodorsal_thalamic_nucleus_excitatory_neuron"], ["AV", "anteroventral_thalamic_nucleus_excitatory_neuron"], ["AM", "anteromedial_thalamic_nucleus_excitatory_neuron"]];
s.addChart(pres.charts.BAR, atnNodes.map(([nm, id]) => ({
  name: `${nm} source`, labels: atnClusters,
  values: atnClusters.map((c) => { const r = D.step5.find((x) => x.node === id && x.label && x.label.startsWith(c + " ")); return r ? Number(parseFloat(r.f1).toFixed(2)) : 0; }),
})), { ...chartBase, x: 0.6, y: 1.65, w: 7.2, h: 5.2, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
  chartColors: [HEX.dk1, HEX.accent2, HEX.accent3], valAxisMaxVal: 1, valAxisMajorUnit: 0.25, showLegend: true, legendPos: "t",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: HEX.dk2, dataLabelFormatCode: "0.00;;;", objectName: "ATN AT chart" });
card(pres, s, C, 8.15, 1.7, 4.6, 1.75, "AD → 2614", ["F1 0.97; Htr2a 3.38 and C1ql2 9.09, both consistent. The clearest anterior mapping."], C.text1, "ad");
card(pres, s, C, 8.15, 3.6, 4.6, 1.5, "AV → 2615 and 2616", ["F1 0.66 and 0.62; both pass the location gate. The AV node has no markers."], C.accent2, "av");
card(pres, s, C, 8.15, 5.25, 4.6, 1.6, "AM → 2676 (2674)", ["F1 0.56 and 0.44; 2674, 2675, 2676 all pass the location gate. No markers."], C.accent3, "am");
s.addNotes("F1 values from spatial pilot step 5 (at_metrics.at_hits_for_node on each node's declared AT source). Location gate from step 1. Marker values from the AD → 2614 edge's property comparisons. The general ATN node maps to 0642 AV Col27a1 Glut_1 (atlas type narrower, LOW, AT F1 0.68).");

// 5. TRN mappings
sec("TRN");
s = slide("TRN");
s.addText("TRN: three classical types, three levels of the atlas", { placeholder: "title" });
s.addText("Best match per type, with the markers compared against atlas expression", { placeholder: "sub" });
const trnIds = ["trn_gabaergic_neuron", "trn_spp1_core_neuron", "trn_ecel1_shell_neuron"];
table(s, C, ["Classical type", "Best atlas match", "Relationship", "Confidence", "AT F1 / cov / pur", "Markers (atlas mean expression)"],
  trnIds.map((id) => { const b = mapped.find((r) => r.id === id).main; return [SHORT[id], b.label, REL[b.rel], confTxt(b.conf), `${f2(b.at_f1)} / ${f2(b.at_cov)} / ${f2(b.at_pur)}`, markerList(b).join("; ")]; }),
  { x: 0.6, y: 1.65, w: 12.1, colW: [1.7, 2.2, 1.6, 1.2, 1.6, 3.8], fontSize: 12, objectName: "TRN table" });
quote(s, C, "Neurons in the extremes of this transcriptomic gradient express mutually exclusive markers, exhibit core or shell-like anatomical structure and have distinct electrophysiological properties.",
  "Li et al. 2020 (PMID:32699411), as quoted in the TRN Spp1 core report", { x: 0.6, y: 3.75, w: 12.1, h: 1.1, objectName: "Li quote" });
const g1 = D.step1.filter((r) => r.node === "trn_gabaergic_neuron");
card(pres, s, C, 0.6, 5.0, 12.15, 1.85, "Spatial pilot", [`Location gate: ${g1.filter((r) => r.gate === "pass").length} of ${g1.length} RT clusters pass, including 1604.`,
  "Expression and position within RT (next slide) single out 1604 as the core."], C.accent2, "trn pilot", 14);
s.addNotes("Marker values and alignments from each edge's property comparisons; 'not X' = classical negative marker. Quote copied verbatim from reports/thalamus/trn_spp1_core_neuron_summary.md (quote_key 220696191_0d9ab57d).");

// 6. TRN position
s = slide("TRN");
s.addText("One Spp1 cluster, fifteen Ecel1 clusters", { placeholder: "title" });
s.addText("RT clusters: depth in the TRN sheet, 0 at the rim, 1 in the middle (MERFISH, two brains)", { placeholder: "sub" });
const trn = [...D.trn].sort((a, b) => parseFloat(b.yao202_depth) - parseFloat(a.yao202_depth));
const tl = trn.map((r) => `${r.label.split(" ")[0]} ${parseFloat(r.Spp1) > 2 ? "Spp1" : "Ecel1"}`);
s.addChart(pres.charts.BAR, [
  { name: "Yao 2023", labels: tl, values: trn.map((r) => parseFloat(r.yao202_depth)) },
  { name: "Zhuang ABCA-1", labels: tl, values: trn.map((r) => parseFloat(r.zhuang_depth)) },
], { ...chartBase, x: 0.6, y: 1.65, w: 7.4, h: 5.25, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 40, catAxisOrientation: "maxMin",
  chartColors: [HEX.dk1, HEX.accent6], valAxisMaxVal: 0.7, valAxisMinVal: 0, valAxisMajorUnit: 0.1, catAxisLabelFontSize: 11,
  showLegend: true, legendPos: "t", objectName: "TRN depth chart" });
const sp = D.trn.find((r) => r.label.startsWith("1604"));
card(pres, s, C, 8.35, 1.7, 4.4, 1.7, "1604 is the Spp1 core", [`Spp1 ${sp.Spp1}, Ecel1 ${sp.Ecel1}; mid-sheet (${sp.yao202_depth} / ${sp.zhuang_depth}); AT F1 0.86.`], C.accent2, "core");
card(pres, s, C, 8.35, 3.55, 4.4, 1.6, "The shell is split", ["All 15 other RT clusters are Ecel1-high (4.2–7.2), with depths from 0.22 to 0.58."], C.accent1, "shell");
card(pres, s, C, 8.35, 5.3, 4.4, 1.55, "Question", ["Is the shell one type, or a gradient the atlas cuts into many clusters?"], C.text1, "q");
s.addNotes("Spatial pilot step 2: RT outlined from the RT clusters' own cells in each section (no CCF registration); depth normalised by local half-thickness. Spp1 / Ecel1 = atlas mean expression (TaxonomyDB.expression, precomputed_stats_ABC_revision_230821.h5). The RT sheet is about 250 µm thick and the smoothing is 50 µm, so depth separates the groups only modestly.");

// 7. dLGN relay
sec("dLGN");
s = slide("dLGN");
s.addText("dLGN relay neurons: one atlas cluster, 2650, for core and shell", { placeholder: "title" });
s.addText("Bakken et al. 2021 LGd, LGd core and LGd shell labels transferred to WMB", { placeholder: "sub" });
const lg = ["dlgn_relay_neuron", "dlgn_core_relay_neuron", "dlgn_shell_relay_neuron"];
table(s, C, ["Classical type", "Best atlas match", "Relationship", "Confidence", "AT F1 / cov / pur", "Markers"],
  lg.map((id) => { const b = mapped.find((r) => r.id === id).main; return [SHORT[id], b.label, REL[b.rel], confTxt(b.conf), `${f2(b.at_f1)} / ${f2(b.at_cov)} / ${f2(b.at_pur)}`, markerList(b).join("; ")]; }),
  { x: 0.6, y: 1.65, w: 12.1, colW: [1.7, 2.3, 1.7, 1.2, 1.6, 3.6], fontSize: 12, objectName: "dLGN table" });
card(pres, s, C, 0.6, 3.45, 5.9, 3.35, "What the data say", ["All three labels land on 2650 with full coverage; purity falls from 1.00 (LGd) to 0.66 (core) and 0.34 (shell).",
  "Spatial pilot: 2650 is LGd's only discrete cluster; purity 0.736 just misses the 0.75 gate."], C.accent2, "dlgn data", 15);
card(pres, s, C, 6.85, 3.45, 5.9, 3.35, "Questions", ["Is core vs shell expected to show at the transcriptomic level, or within one cluster?",
  "Are dLGN X / Y / W and binocular types (unmapped, no markers) separable in any dataset?"], C.text1, "dlgn q", 15);

// 8. dLGN interneuron
s = slide("dLGN");
s.addText("dLGN interneurons map to a superior colliculus supertype", { placeholder: "title" });
s.addText("dLGN interneuron → 0872 SCsg Gabrr2 Gaba_1 (atlas type broader, moderate)", { placeholder: "sub" });
const din = mapped.find((r) => r.id === "dlgn_gabaergic_interneuron");
table(s, C, ["Atlas type", "Relationship", "Confidence", "AT F1 / cov / pur", "Atlas cells in or near dLGN"],
  din.best.slice(0, 3).map((b) => [b.label, REL[b.rel], confTxt(b.conf), `${f2(b.at_f1)} / ${f2(b.at_cov)} / ${f2(b.at_pur)}`, f2(b.rf100)]),
  { x: 0.6, y: 1.65, w: 7.4, colW: [2.4, 1.6, 1.2, 1.3, 0.9], fontSize: 12, objectName: "dLGN IN table" });
card(pres, s, C, 8.35, 1.65, 4.4, 2.3, "Markers on 0872", markerList(din.main).slice(0, 4).map((t) => t.replace(" (consistent)", "")), C.accent2, "din markers");
quote(s, C, "during early postnatal development Sox14/Otx2-expressing precursor cells migrate from the dorsal midbrain to generate dLGN- INs.",
  "Jager et al. 2016, as quoted in the dLGN interneuron report", { x: 0.6, y: 3.95, w: 7.4, h: 1.0, objectName: "Jager quote" });
card(pres, s, C, 0.6, 5.1, 12.15, 1.75, "Questions", ["Do the Chrna1, Chrna2 and Chrna3 interneuron subtypes correspond to distinct child clusters of 0872, or share them?",
  "Which 0872 child clusters are LGd-resident, and does the dLGN interneuron correspond to that subset only?"], C.text1, "din q");
s.addNotes("Atlas cells in or near dLGN = region_fraction_100um from each edge's location comparison. Quote verbatim from reports/thalamus/dlgn_gabaergic_interneuron_summary.md (quote_key 264044014_f908cf73). Questions are open questions 1 and 3 of that report.");

// 9. LGv / IGL
sec("LGv / IGL");
s = slide("LGv / IGL");
s.addText("LGv / IGL: mapped at subclass level only", { placeholder: "title" });
s.addText("LGv/IGL GABAergic → 203 LGv-SPFp-SPFm Nkx2-2 Tcf7l2 Gaba (close match, moderate, AT F1 0.70)", { placeholder: "sub" });
const lgvAll = D.groups["LGv/IGL"];
const nm = (t) => t.replace(/ neuron$/, "");
table(s, C, ["Classical type", "Markers", "AT sources", "Current mapping"],
  lgvAll.map((r) => [nm(r.name), r.markers.join(", ") || "—", r.at_sources.join(", ") || "—",
    r.best.length ? `${r.best[0].label} (${REL[r.best[0].rel]})` : r.lit_parent.length ? `→ ${r.lit_parent.map((p) => p[0]).join(", ")} (classical parent)` : "not mapped"]),
  { x: 0.6, y: 1.6, w: 12.1, colW: [5.3, 1.6, 2.1, 3.1], rowH: 0.36, fontSize: 12, objectName: "LGv table" });
s.addNotes("vLGN GABAergic and IGL GABAergic declare Bakken 2021 source labels but have no atlas edges; GABA4 is declared by both. Projection-defined classes have no markers. Questions for discussion: do vLGN external and internal layers differ transcriptomically? Is IGL separable from LGv in the atlas?");

// 10. PVT position
sec("PVT");
s = slide("PVT");
s.addText("PVT: annotation transfer and position agree front to back", { placeholder: "title" });
s.addText("PVT clusters by median CCF anterior–posterior position (µm, larger = more posterior), with the label AT puts on them", { placeholder: "sub" });
const tag = {};
["apvt_glutamatergic_neuron", "ppvt_glutamatergic_neuron", "pvt1_gao2023_neuron", "pvt2_gao2023_neuron", "pvt3_gao2023_neuron", "pvt4_gao2023_neuron"].forEach((id) => {
  const b = atBest(id); if (!b) return; const k = b.label.split(" ")[0];
  tag[k] = [...(tag[k] || []), b.source_label.replace("-biased (PVT3+PVT4)", "").replace("-biased (PVT1+PVT2)", "")];
});
const pv = [...D.pvt].filter((r) => r.yao202_ap_um).sort((a, b) => parseFloat(a.yao202_ap_um) - parseFloat(b.yao202_ap_um));
const pl = pv.map((r) => { const k = r.label.split(" ")[0]; return tag[k] ? `${k} ← ${tag[k].join(", ")}` : k; });
s.addChart(pres.charts.BAR, [
  { name: "Yao 2023", labels: pl, values: pv.map((r) => parseFloat(r.yao202_ap_um)) },
  { name: "Zhuang ABCA-1", labels: pl, values: pv.map((r) => (r.zhuang_ap_um ? parseFloat(r.zhuang_ap_um) : 0)) },
], { ...chartBase, x: 0.6, y: 1.65, w: 8.0, h: 5.25, barDir: "bar", barGrouping: "clustered", barGapWidthPct: 40, catAxisOrientation: "maxMin",
  chartColors: [HEX.dk1, HEX.accent6], valAxisMinVal: 5500, valAxisMaxVal: 7500, valAxisMajorUnit: 500, catAxisLabelFontSize: 11,
  showLegend: true, legendPos: "t", objectName: "PVT AP chart" });
card(pres, s, C, 8.95, 1.7, 3.8, 2.3, "Anterior", ["aPVT, PVT3 → 2624 and PVT4 → 2626 (about 5.8 mm in both brains)."], C.accent3, "ant");
card(pres, s, C, 8.95, 4.15, 3.8, 2.7, "Posterior", ["pPVT, PVT1 → 2621 (6.5–6.8 mm). PVT2 → 2639, a CM-IAD cluster (6.1–6.3 mm), outside PVT."], C.accent2, "post");
s.addNotes("AP from spatial pilot step 2 (median CCF AP of each cluster's registered cells); bars are omitted where a brain has fewer than 20 cells of the cluster. Arrows: the source label whose AT-best cluster this is (step 5). No PVT type has KB edges yet.");

// 11. PVT AT table
s = slide("PVT");
s.addText("PVT types have AT data but no mappings yet", { placeholder: "title" });
s.addText("Gao et al. 2023 PVT labels: the cluster annotation transfer ranks first, and its location gate", { placeholder: "sub" });
const pvIds = ["pvt_glutamatergic_neuron", "apvt_glutamatergic_neuron", "ppvt_glutamatergic_neuron", "pvt1_gao2023_neuron", "pvt2_gao2023_neuron", "pvt3_gao2023_neuron", "pvt4_gao2023_neuron"];
table(s, C, ["Classical type", "AT source", "AT-best cluster", "F1", "Coverage", "Purity", "Location gate"],
  pvIds.map((id) => { const b = atBest(id); return [node(id).name, b.source_label, b.label, f2(b.f1), f2(b.coverage), f2(b.purity), b.location_gate]; }),
  { x: 0.6, y: 1.65, w: 12.1, colW: [3.0, 2.1, 2.9, 0.8, 1.1, 0.9, 1.3], rowH: 0.4, fontSize: 12, objectName: "PVT AT table" });
card(pres, s, C, 0.6, 5.2, 12.15, 1.6, "Questions", ["The KB places PVT2 at the ventral edge of the posterior PVT: is a CM-IAD-labelled atlas cluster plausible for it?",
  "Gao et al. describe PVT1–5 on gradients: should they map to clusters, or to positions along one PVT population?"], C.text1, "pvt q");
s.addNotes("Location gate (step 1) = pass / pending / fail for the AT-best cluster against PVT; 'not a candidate' = its main structure is not PVT. PVT2 position from the KB node description; the gradient statement is from the PVT2 node notes (Gao et al. 2023, quote 251021326_072fd9a0).");

// 12. Other + unmapped
sec("Gaps");
s = slide("Gaps");
s.addText("Broad thalamocortical mapping, and the types still unmapped", { placeholder: "title" });
const tc = mapped.find((r) => r.id === "thalamic_glutamatergic_projection_neuron").main;
s.addText(`Thalamocortical relay (all) → ${tc.label}: close match, moderate, AT F1 ${f2(tc.at_f1)}, markers ${tc.markers} consistent`, { placeholder: "sub" });
const um = ORDER.map((g) => [g, D.groups[g].filter((r) => !r.best.length && !r.lit_parent.length)]).filter(([, rs]) => rs.length);
table(s, C, ["Region", "Not yet mapped", "Why"],
  um.map(([g, rs]) => [g, rs.map((r) => r.name).join("; "),
    g === "PVT" ? "AT sources declared; no mapping run yet" : g === "dLGN" ? "functional types: no markers, no AT" : g === "PO" ? "projection-defined: few markers, no AT" : g === "LGv/IGL" ? "projection-defined or layer types; few markers" : "few markers, no AT"]),
  { x: 0.6, y: 1.65, w: 12.1, colW: [1.0, 8.6, 2.5], fontSize: 12, objectName: "unmapped table" });
s.addNotes("Unmapped = no edge to an atlas type and no edge to a broader classical type.");

// 13. Questions
sec("Discussion");
s = slide("Discussion");
s.addText("Questions for discussion", { placeholder: "title" });
s.addText("Where expert knowledge would change a mapping", { placeholder: "sub" });
bullets(s, C, [
  "AV: is it one population split by the atlas into 2615 and 2616, or two types?",
  "AM: which markers distinguish AM neurons? The node has none; three clusters fit by location.",
  "TRN shell: one type, or a gradient spread across 15 Ecel1 clusters?",
  "dLGN: is core vs shell transcriptomic? Both land on 2650.",
  "dLGN interneurons: do the Chrna1/2/3 subtypes map to distinct 0872 child clusters, and which are LGd-resident?",
  "PVT2: is the CM-IAD cluster 2639 plausible for the ventral-edge posterior PVT2?",
  "PVT1–5: clusters, or positions along gradients?",
], { x: 0.6, y: 1.75, w: 12.1, h: 5.1, fontSize: 18 });

// 14. Sources
s = slide("Discussion");
s.addText("Sources and methods", { placeholder: "title" });
s.addText("Everything on these slides comes from the evidencell KB and the spatial pilot outputs", { placeholder: "sub" });
bullets(s, C, [
  "KB: kb/graphs/thalamus at commit df594a38 (branch spatial-pilot-thalamus), before the spatial-pilot step 3 edges; reports in reports/thalamus.",
  "Atlas: WMB taxonomy CCN20230722; expression from precomputed_stats_ABC_revision_230821.h5.",
  "Annotation transfer: MapMyCells runs per published dataset (Kapustina 2024, Li 2020, Bakken 2021, Gao 2023, Phillips 2019).",
  "Spatial pilot (research/thalamus/spatial_pilot_20261206): step 1 location gate (atlas-skills report 5, Yao 2023 and Zhuang ABCA-1 MERFISH); step 2 position within nucleus; step 5 AT against location.",
  "Marker values: mean expression in the atlas type; alignment as computed by Stage B.",
], { x: 0.6, y: 1.75, w: 12.1, h: 5.1, fontSize: 15 });

save(pres, "thalamus_mappings_detailed.pptx");
