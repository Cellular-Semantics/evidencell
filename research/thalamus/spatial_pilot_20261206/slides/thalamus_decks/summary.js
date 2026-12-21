const { HEX, D, newDeck, stat, card, bullets, table, save } = require("./lib");
const { SHORT, ORDER, REL, mapped, status } = require("./common_data");

const { pres, C } = newDeck("Thalamus mappings: summary");
const all = ORDER.flatMap((g) => D.groups[g]);
const n = D.counts;

// 1. Cover with headline numbers
pres.addSection({ title: "Summary" });
let s = pres.addSlide({ masterName: "Cover", sectionTitle: "Summary" });
s.addText("Thalamic cell types mapped to the Whole Mouse Brain taxonomy", { placeholder: "title" });
s.addText(`${n.nodes} classical types in the evidencell KB, by region: ATN, TRN, dLGN, LGv/IGL, PVT, PO and other thalamus`, { placeholder: "sub" });
stat(pres, s, C, 0.8, 4.6, 2.7, n.nodes, "classical thalamic types", C.background1, true);
stat(pres, s, C, 3.7, 4.6, 2.7, n.mapped_atlas, `with atlas edges (${n.mapped_moderate} at moderate confidence)`, C.accent2, true);
stat(pres, s, C, 6.6, 4.6, 2.7, n.lit_only, "linked only to a broader classical type", C.accent6, true);
stat(pres, s, C, 9.5, 4.6, 2.9, n.unmapped, `not mapped yet (${n.with_at} types have AT source data)`, C.accent1, true);
s.addNotes(`Counts from the KB snapshot at df594a38, before the spatial-pilot step 3 edges. ${n.edges} edges in all; by confidence: ${JSON.stringify(n.edges_by_conf)} (None = emitted but not yet scored).`);

// 2. Coverage by region (stacked bar)
pres.addSection({ title: "Coverage" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Coverage" });
s.addText("Mappings cluster in TRN, dLGN and ATN; PVT and PO have none", { placeholder: "title" });
s.addText("Classical types per region, by mapping status of their best atlas edge", { placeholder: "sub" });
const cats = [["Moderate confidence", "moderate"], ["Low confidence", "low"], ["Candidates, not yet scored", "unscored"],
  ["Linked to a broader classical type only", "parent"], ["Not mapped", "unmapped"]];
s.addChart(pres.charts.BAR, cats.map(([name, k]) => ({ name, labels: ORDER, values: ORDER.map((g) => D.groups[g].filter((r) => status(r) === k).length) })), {
  x: 0.6, y: 1.65, w: 8.2, h: 5.2, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45, catAxisOrientation: "maxMin",
  chartColors: [HEX.accent2, HEX.accent3, HEX.accent4, HEX.accent6, HEX.accent1],
  catAxisLabelFontSize: 14, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontSize: 12, valAxisLabelColor: HEX.accent4, valAxisLabelFontFace: "+mn-lt", valAxisMajorUnit: 2,
  valGridLine: { color: "E3E7EB", size: 0.75 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: HEX.dk2, legendFontFace: "+mn-lt", objectName: "coverage by region",
});
card(pres, s, C, 9.2, 1.7, 3.55, 1.55, "Unscored candidates", "AD, AV and AM have atlas edges from discovery but no confidence yet.", C.text1, "unscored");
card(pres, s, C, 9.2, 3.4, 3.55, 1.6, "Declared AT, no edges", "7 PVT types, vLGN GABAergic and IGL GABAergic have annotation-transfer sources but no atlas edges.", C.accent1, "declared");
card(pres, s, C, 9.2, 5.15, 3.55, 1.7, "Hard to map", "Projection- or function-defined types (PO, dLGN X/Y/W, LGv/IGL projection classes) have few or no markers and no AT sources.", C.accent4, "hard");
s.addNotes("Status is that of the node's best atlas edge. Candidates not yet scored: Stage B emitted edges, gen-report not yet run. Linked only to a broader classical type: the IGL subtypes, which have edges to their classical parent nodes.");

// 3. Mapped types
pres.addSection({ title: "Mapped types" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Mapped types" });
s.addText(`${n.mapped_atlas} classical types and their best atlas match`, { placeholder: "title" });
s.addText("Relationship: how the atlas type relates to the classical type. AT F1: annotation transfer at that atlas type", { placeholder: "sub" });
table(s, C, ["Region", "Classical type", "Best atlas match", "Relationship", "Confidence", "AT F1"],
  mapped.map((r) => [r.group, SHORT[r.id] || r.name, r.main.label, REL[r.main.rel] || r.main.rel,
    { text: r.main.conf || "not scored", options: { bold: true, color: r.main.conf === "MODERATE" ? C.accent2 : r.main.conf === "LOW" ? C.accent3 : C.accent4 } },
    r.main.at_f1 == null ? "—" : Number(r.main.at_f1).toFixed(2)]),
  { x: 0.6, y: 1.65, w: 12.1, colW: [1.1, 2.7, 3.4, 2.1, 1.5, 1.3], rowH: 0.36, fontSize: 13, objectName: "mapped table" });
s.addNotes("For AD, AV and AM, whose edges are not yet scored, the row shows the edge to the cluster that annotation transfer ranks first (spatial pilot step 5).");

// 4. Evidence matrix
pres.addSection({ title: "Evidence" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Evidence" });
s.addText("Which evidence supports each mapping", { placeholder: "title" });
s.addText("Markers consistent with atlas expression · location within 100 µm of the region · AT · spatial-pilot gate", { placeholder: "sub" });
const f2 = (v) => (v == null ? "" : Number(v).toFixed(2));
const mark = (t, col) => ({ text: t, options: { bold: true, color: col, align: "center" } });
const locCell = (m) => m.loc === "CONSISTENT" ? mark(`✓ ${f2(m.rf100)}`, C.accent2) : m.loc === "APPROXIMATE" ? mark(`~ ${f2(m.rf100)}`, C.accent3) : m.loc ? mark(`✗ ${f2(m.rf100)}`, C.accent1) : mark("—", C.accent4);
const mkCell = (m) => {
  if (m.markers === "none") return mark("none", C.accent4);
  const [a, b] = m.markers.split("/").map(Number);
  return mark(m.markers, a === b ? C.accent2 : a > 0 ? C.accent3 : C.accent1);
};
const ntCell = (m) => m.nt === "CONSISTENT" ? mark("✓", C.accent2) : m.nt === "DISCORDANT" ? mark("✗", C.accent1) : mark("—", C.accent4);
const atCell = (m) => m.at_f1 == null ? mark("—", C.accent4) : mark(f2(m.at_f1), m.at_f1 >= 0.75 ? C.accent2 : m.at_f1 >= 0.5 ? C.accent3 : C.accent1);
const gateCell = (m) => !m.gate ? mark("—", C.accent4) : mark(m.gate, m.gate === "pass" ? C.accent2 : m.gate === "pending" ? C.accent3 : C.accent1);
table(s, C, ["Classical type", "Atlas match", "Markers", "NT", "Location", "AT F1", "Pilot gate"],
  mapped.map((r) => [SHORT[r.id] || r.name, r.main.label, mkCell(r.main), ntCell(r.main), locCell(r.main), atCell(r.main), gateCell(r.main)]),
  { x: 0.6, y: 1.65, w: 12.1, colW: [2.7, 3.5, 1.15, 0.8, 1.45, 1.1, 1.4], rowH: 0.36, fontSize: 13, objectName: "evidence matrix" });
s.addNotes("Markers x/y = consistent / compared (positive and negative markers). NT — = not assessed (the atlas side has no NT assertion at that level). Location: alignment with the value of region_fraction_100um. AT F1 ≥ 0.75 teal, ≥ 0.5 ochre, below orange. Pilot gate (spatial pilot step 1) applies only to cluster-level matches inside a single nucleus; — = not a cluster or not in the pilot.");

// 5. Gaps, conflicts, next
pres.addSection({ title: "Open issues" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Open issues" });
s.addText("Where the atlas and the literature disagree", { placeholder: "title" });
s.addText("Open cases for review, and what the spatial pilot adds next", { placeholder: "sub" });
card(pres, s, C, 0.6, 1.75, 5.9, 2.75, "Atlas lumps or splits differently", [
  "dLGN interneuron → 0872, a supertype mainly in superior colliculus (region fraction 0.13).",
  "TRN Ecel1 shell: 15 of 16 RT clusters are Ecel1-high; no single shell cluster.",
  "dLGN core and shell relay both land on one cluster, 2650.",
  "AV is split across two clusters, 2615 and 2616.",
], C.accent1, "lumps", 15);
card(pres, s, C, 6.85, 1.75, 5.9, 2.75, "Unresolved evidence", [
  "AM has no markers; three AM clusters pass the location gate.",
  "PVT2 annotation transfer lands on 2639, a CM-IAD cluster outside PVT.",
  "dLGN relay 2650 has AT F1 1.00 but misses the location gate (purity 0.736 vs 0.75).",
], C.accent3, "unresolved", 15);
card(pres, s, C, 0.6, 4.7, 12.15, 2.1, "Next: spatial pilot step 3 (in progress)", [
  "Location-proposed edges for nucleus-defined types (ATN, TRN, PVT), scored with the existing markers; tagged so they can be kept, harvested or dropped.",
  "PVT gets its first edges: AT and anterior–posterior position agree on 2621 (posterior) and 2624 / 2626 (anterior).",
  "Later: revisit AT source annotations and research markers for AV, AM and PVT.",
], C.accent2, "next", 15);
s.addNotes("All cases are taken from the KB edges and the spatial pilot findings (research/thalamus/spatial_pilot_20261206/FINDINGS.md). Step 3 edges are not in this snapshot.");

save(pres, "thalamus_mappings_summary.pptx");
