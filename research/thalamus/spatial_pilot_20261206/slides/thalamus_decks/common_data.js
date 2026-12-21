// Derived views of deck_data.json shared by the three decks.
const { D } = require("./lib");

const SHORT = {
  anterior_thalamic_nucleus_excitatory_neuron: "ATN excitatory",
  anterodorsal_thalamic_nucleus_excitatory_neuron: "AD excitatory",
  anteroventral_thalamic_nucleus_excitatory_neuron: "AV excitatory",
  anteromedial_thalamic_nucleus_excitatory_neuron: "AM excitatory",
  trn_gabaergic_neuron: "TRN GABAergic",
  trn_spp1_core_neuron: "TRN Spp1 core",
  trn_ecel1_shell_neuron: "TRN Ecel1 shell",
  dlgn_relay_neuron: "dLGN relay",
  dlgn_core_relay_neuron: "dLGN core relay",
  dlgn_shell_relay_neuron: "dLGN shell relay",
  dlgn_gabaergic_interneuron: "dLGN interneuron",
  lgv_igl_gabaergic_neuron: "LGv/IGL GABAergic",
  thalamic_glutamatergic_projection_neuron: "Thalamocortical relay (all)",
};
const ORDER = ["ATN", "TRN", "dLGN", "LGv/IGL", "PVT", "PO", "Other"];
const REL = { close: "close match", broad: "atlas type broader", narrow: "atlas type narrower", uncertain: "not yet scored", exact: "exact" };

// AT-best cluster for a node from pilot step 5.
function atBest(id) {
  const rows = D.step5.filter((r) => r.node === id && r.target.includes("_CLUS_"));
  rows.sort((a, b) => parseFloat(b.f1) - parseFloat(a.f1));
  return rows[0];
}

// The edge shown for a node: the best scored one, or (for unscored nodes) the edge to step 5's AT-best cluster.
function mainEdge(r) {
  if (!r.best.length) return null;
  if (r.best[0].conf) return { ...r.best[0], scored: true };
  const ab = atBest(r.id);
  const e = ab && r.best.find((b) => b.target === ab.target);
  return e ? { ...e, scored: false, at_f1: Math.round(parseFloat(ab.f1) * 100) / 100 } : { ...r.best[0], scored: false };
}

const mapped = ORDER.flatMap((g) => D.groups[g].filter((r) => r.best.length).map((r) => ({ group: g, ...r, main: mainEdge(r) })));

function status(r) {
  if (r.best.length) {
    const c = mainEdge(r).conf;
    return c === "MODERATE" ? "moderate" : c === "LOW" ? "low" : "unscored";
  }
  return r.lit_parent.length ? "parent" : "unmapped";
}

module.exports = { SHORT, ORDER, REL, atBest, mainEdge, mapped, status };
