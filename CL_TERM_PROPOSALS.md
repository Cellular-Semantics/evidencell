# Proposed Cell Ontology term additions from the evidencell KB

*Compiled 2026-09-11. Survey basis: all classical (literature-defined) nodes in `kb/graphs/**`
on `main` at 4fb15ab, cross-checked against the cached OAK `cl.db` / `uberon.db`.*

---

## Scope and method

The KB holds **413 `CellTypeNode` entries**, of which **68 are classical** — i.e. `definition_basis` in
`CLASSICAL_MULTIMODAL` (35), `CLASSICAL_NEUROCHEMICAL` (20), `CLASSICAL_MORPHOLOGICAL` (5),
`CLASSICAL_ANATOMICAL` (2), `PRIOR_TRANSCRIPTOMIC` (6). The remaining 345 are atlas transcriptomic
stubs and are not candidates for CL contribution.

Each classical node was scored on the criteria for a defensible CL term: a **defining molecular
description** (positive and negative markers with provenance) *plus* at least one further property class
— structure, function, projection or connectivity — with **patch-seq-backed nodes prioritised**. Every
candidate was then checked against CL to confirm the gap is real rather than an unrecorded mapping.

Selection criteria applied, in order:

1. `cl_mapping.mapping_type` is not `EXACT` (an EXACT mapping means CL already covers the node).
2. No `proposed_cl_term` with status `ACCEPTED` or `SUBMITTED` already on the node.
3. A genuine CL gap, verified by OAK lookup rather than inferred from the node's own notes.
4. Sufficient sourced evidence to write a differentia.

---

## Already handled — excluded from candidates

| Status | Node | CL term / issue |
|---|---|---|
| ACCEPTED | `classical_gpi_shell` | CL:4310096 |
| ACCEPTED | `classical_candelabrum` | CL:4042030 |
| ACCEPTED | `classical_lugaro` | CL:0011006 |
| SUBMITTED | `pv_basket_cell_hippocampus` | parent CL:0000118 |
| SUBMITTED | `ca1_pc_hippocampus` | parent CL:1001571 |
| SUBMITTED | `ca2_pc_hippocampus` | [CL#3651](https://github.com/obophenotype/cell-ontology/issues/3651) |
| SUBMITTED | `ca3_pc_hippocampus` | [CL#3653](https://github.com/obophenotype/cell-ontology/issues/3653) |
| SUBMITTED | `hilar_mossy_cell_hippocampus` | parent CL:4023062 |
| **SUBMITTED (this session)** | **`trilaminar_cell_hippocampus`** | **[CL#3744](https://github.com/obophenotype/cell-ontology/issues/3744)** |
| DRAFT, unposted | `classical_globular`, `classical_gpi_shell_mmus`, `dg_immature_granule_neuron` | — |
| EXACT, no NTR needed | `axo_axonic_cell_hippocampus` (CL:4023036 — already carries "axo-axonic cell" as a BROAD synonym), `neurogliaform_cell_hippocampus` (CL:0000693), the DG neurogenesis series, cerebellar basket/stellate | — |

---

## Summary of proposals

| Priority | Node | CL gap | Patch-seq | Status |
|---|---|---|---|---|
| **Filed** | `trilaminar_cell_hippocampus` | no term | no | **[CL#3744](https://github.com/obophenotype/cell-ontology/issues/3744)** |
| **T1** | `olm_cell_ca1` | no term (nearest CL:4023017) | no (scRNA-seq of identified cells) | Added |
| **T1** | `bistratified_cell_hippocampus` | BROAD mapping is on the wrong basis | **yes** (Que 2021) | Added |
| **T1** | `ivy_cell_hippocampus` | no term | no | needs a boundary decision |
| **T2** | `cck_basket_cell_hippocampus` | BROAD CL:0000118; better parent exists | yes (marker evidence) | viable |
| **T2** | `ms_dbb_glutamatergic_neuron` | no term | no | **draft below — recommended next** |
| **T2** | `avpv_kiss1_neuron` | BROAD CL:4023123 | patch-clamp | draft below |
| **T2** | `bnst_crf_neuron` | BROAD CL:4072021 | patch-clamp | draft below |
| Hold | `ca1_radiatum_giant_cell` | no term | patch-clamp | **no molecular markers at all** |
| Hold | `oriens_oriens`, `vip_basket`, `r_lm`, `p_lm`, `lth`, 4× `*_subfamily_chamberland` | various | — | single study, ≤1 marker, no ephys |
| Hold | `hpc_cajal_retzius_cell` | BROAD CL:0000695 | patch-clamp | node captures only the glutamatergic subpopulation; 3 axonal subtypes need splitting first |

---

## Tier 1

### 1. `olm_cell_ca1` — O-LM cell

The richest node in the KB, and `cl_mapping` is `null`. OAK confirms CL has no OLM term and nothing
under `oriens` / `lacunosum`; nearest superclass is **CL:4023017 `sst GABAergic interneuron`**.

**Proposed label** `oriens-lacunosum moleculare cell`
**Parent** CL:4023017 `sst GABAergic interneuron`

> **Definition (draft).** A sst GABAergic interneuron with soma and horizontally oriented dendrites in
> stratum oriens of hippocampal CA1, whose axon ascends perpendicularly through stratum radiatum to form
> a dense varicose terminal arbor in stratum lacunosum-moleculare, where it innervates the distal
> apical dendrites of pyramidal cells. It expresses somatostatin, Chrna2, reelin and mGluR1/Grm1, and
> lacks parvalbumin, calbindin, calretinin, nNOS and VIP. Firing is regular-to-fast with marked spike
> accommodation and a prominent hyperpolarisation-induced sag reflecting Ih; spiking phase-locks to
> theta and shows HCN-dependent theta resonance.

**Axioms** (UBERON/GO/PR all verified in local OAK DBs)
```
has soma location               some UBERON:0014552 'CA1 stratum oriens'
sends synaptic output to region some UBERON:0014557 'CA1 stratum lacunosum moleculare'
capable of                      some GO:0061534 'GABA secretion, neurotransmission'
expresses                       some PR:000015665 'somatostatin'
expresses                       some [CHRNA2 — PRO ID needed]
```

**Evidence strength.** 23 distinct references. Markers carry per-cell detection rates from re-analysed
scRNA-seq of anatomically identified OLM cells (GSE124847): Grm1 in 96% of cells, Sst 100%, Npy 80%,
Pnoc 59%. Soma and axon-target locations are separately encoded with `SOMA` / `AXON_TARGET`
compartments. Connectivity quantified (~8,400 synaptic inputs; targets pyramidal distal dendrites while
avoiding fast-spiking interneurons via the Ndnf∷Nkx2-1 intersection). An annotation-transfer run exists.

**Caveats for the NTR.** Documented heterogeneity — a PV+ gamma-coupled subset, three Chrna2+
subclusters, and Npy present in mouse but absent in rat. Most morphology is rat; marker/transgenic data
mouse. Note also that trilaminar cells are proposed to inhibit OLM cells during ripples, and that the
absence of an Ih sag distinguishes trilaminar from OLM — see CL#3744.

### 2. `bistratified_cell_hippocampus` — the patch-seq candidate

The only strong candidate with **direct patch-seq backing**: Que et al. 2021 (PMID:33398060,
GEO:GSE142546) recorded 88 morphologically identified CA1 PV-interneurons, and the bistratified cells
transfer preferentially to `CS20230722_CLUS_0737`, splitting cleanly from basket cells in the same cohort.

**This is also a mapping correction.** The current BROAD parent **CL:0004247 `bistratified cell`** is
defined as *"a neuron that stratifies **dendrites** at two and only two locations"* — retina-derived,
parent `central nervous system neuron`, with a `bistratified dendrite cell morphology` PATO
characteristic. The hippocampal cell is named for its **axonal** bifurcation into strata oriens and
radiatum. The existing mapping is on the wrong basis and should not be used as the parent.

**Proposed label** `hippocampal bistratified cell`
**Parent** CL:4023017 `sst GABAergic interneuron` (Pvalb+/Sst+/Tac1+; MGE-derived)

> **Definition (draft).** A GABAergic interneuron with soma in the pyramidal layer of hippocampal CA1
> whose axon arborises in two separate layers — strata oriens and radiatum — innervating the basal and
> proximal apical dendritic domains of pyramidal cells while avoiding their somata and axon initial
> segments. It co-expresses parvalbumin, somatostatin and Tac1, and can be targeted by an Sst∷Tac1
> intersectional strategy. It is regular-spiking and provides feedforward inhibition that modulates the
> *gain* of CA1 pyramidal cell output, in contrast to the threshold modulation provided by basket cells.

**Axioms**
```
has soma location               some UBERON:0014548 'pyramidal layer of CA1'
sends synaptic output to region some UBERON:0014552 'CA1 stratum oriens'
sends synaptic output to region some UBERON:0014554 'CA1 stratum radiatum'
capable of                      some GO:0061534 'GABA secretion, neurotransmission'
expresses                       some PR:000013502 'parvalbumin alpha'
expresses                       some PR:000015665 'somatostatin'
```

Both axon targets are already encoded on the node with `AXON_TARGET` compartments, so the
two-layer differentia is axiomatisable rather than prose-only.

### 3. `ivy_cell_hippocampus` — needs a boundary decision first

`cl_mapping` is `null` and OAK confirms CL has no ivy cell term. Nos1/Npy/Lamp5 positive;
Pvalb/Sst/Calb2 negative; late-spiking; dense multi-layer axonal cloud; the most common CA1
interneuron type.

**Blocking question.** PMID:20147544 argues that ivy cells and nNOS+ neurogliaform cells have
*"completely overlapping developmental, electrophysiological, morphological, and neurochemical
properties, suggesting that these cells constitute a single unique interneuron subtype despite
differences in laminar organization."* Since **CL:0000693 `neurogliaform cell`** already exists and the
sibling node `neurogliaform_cell_hippocampus` maps to it EXACT, an ivy cell term must either justify the
split on laminar position alone or be dropped in favour of extending CL:0000693. **That is a curatorial
decision, not a drafting problem** — it should be settled before an NTR is filed. Evidence is also thin
(2 definition references).

---

## Tier 2 — full drafts

Ontology identifiers below were each checked in the cached OAK DBs. Where a PRO identifier could not be
resolved locally it is marked `[PRO ID needed]` rather than guessed — `cl.db` carries only those PR
terms already used in CL, so absence here does not mean absence from PRO.

### 4. `ms_dbb_glutamatergic_neuron` — recommended as the next filing

Cleanest of the four: strong axioms, no blockers, and filing it corrects a known defect in the node.

**Label** `medial septal complex glutamatergic neuron`
**Synonyms** MS-DBB glutamatergic neuron (EXACT); septohippocampal glutamatergic projection neuron
(RELATED); VGluT2+ medial septal neuron (RELATED)
**Parent** CL:0000679 `glutamatergic neuron`

> **Definition.** A glutamatergic neuron with soma in the medial septal complex that projects to the
> hippocampal formation, where it synapses preferentially onto interneurons with somata in stratum
> oriens near the alveus rather than onto principal cells; such cells account for approximately 23% of
> medial septal projections to the hippocampus (Müller & Remy, 2017, PMID:29250747). It expresses
> vesicular glutamate transporters VGLUT1 and VGLUT2 and lacks choline acetyltransferase and GAD1,
> distinguishing it from the cholinergic and GABAergic populations of the same nuclei (PMID:29250747).
> Four firing phenotypes occur, of which cluster-firing at 8–14 Hz with subthreshold membrane
> oscillations is unique to the glutamatergic population; activity rises before locomotion onset
> (Huh & Goutagny, 2010, PMID:21106833).

**Axioms** — all verified
```
has soma location               some UBERON:0007629 'medial septal complex'    [= MBA:904; parts are
                                     UBERON:0001877 medial septal nucleus + UBERON:0001879 nucleus of diagonal band]
sends synaptic output to region some UBERON:0005371 'hippocampus stratum oriens'
expresses                       some PR:000014962 'vesicular glutamate transporter 2'
capable of                      some GO:0061535 'glutamate secretion, neurotransmission'
```

**Why it works.** The node's `AXON_TARGET` compartment maps directly onto RO:0013003, so the projection
property that makes this type distinctive is axiomatisable rather than prose-only.

**Bonus — fixes a KB defect.** The node's soma is currently `UBERON:0002421 hippocampal formation`, with
a `name_in_source` that openly admits *"extrahippocampal soma — UBERON term used as nearest available;
soma is not in hippocampal formation"*. UBERON:0007629 is the correct term and should be patched into the
KB regardless of whether the NTR is filed.

**Note.** `cl_mapping` is `null`, so `just cl-term-request` will warn and leave the parent slot blank.
Add a BROAD `cl_mapping` to CL:0000679 on the node first.

### 5. `avpv_kiss1_neuron`

**Label** `rostral periventricular region of the third ventricle kisspeptin neuron`
**Synonyms** AVPV kisspeptin neuron (EXACT); AVPV/PeN Kiss1 neuron (EXACT); RP3V kisspeptin neuron (EXACT)
**Parent** CL:4023123 `hypothalamus kisspeptin neuron`

> **Definition.** A hypothalamus kisspeptin neuron with soma in the anteroventral periventricular and
> adjacent periventricular nuclei, which together constitute the rostral periventricular region of the
> third ventricle. It co-expresses estrogen receptor alpha (Adachi et al., 2007, PMID:17213691;
> Wartenberg et al., 2021, PMID:34561233) and, in most cells, tyrosine hydroxylase (Stephens et al.,
> 2017, PMID:28660243), and mediates estrogen positive feedback driving the preovulatory
> gonadotropin-releasing hormone and luteinizing hormone surge (PMID:17213691). In mice the population
> is female-biased in cell number, nuclear volume and projection density, a dimorphism established by
> perinatal testosterone exposure (Tsukahara & Morishita, 2020, PMID:32848568). Resting membrane
> potential is bimodal and K-ATP-dependent, yielding irregular-firing and quiescent subsets
> (Frazão et al., 2013, PMID:23407940).

**Axioms**
```
has soma location  some UBERON:8440005 'rostral periventricular region of the third ventricle'
                        [precedent: CL:4023128 uses exactly this]
expresses          some [kisspeptin — PRO ID needed]
expresses          some PR:000007204 'estrogen receptor'    ✓ verified
```

**Neurotransmitter axiom deliberately withheld.** The node's `nt_type` lists GABAergic *and*
dopaminergic with `method: literature inference` — not quote-backed. TH co-expression does not establish
dopamine release, so `capable of GO:0061527` is not asserted. Either obtain quote-backed evidence or ship
without an NT axiom.

**A question for CL editors, not just a new term.** **CL:4023128** is
`rostral periventricular region of the third ventricle KNDy neuron` — but KNDy (NKB + dynorphin
co-expression) is the *arcuate* signature; the RP3V population is Kiss1-only, which is exactly why this
node rejects CL:4023128 as a parent. The proposed term would be a sibling of a term that arguably should
not exist. Raise this in the same issue.

**Unresolved first.** This node overlaps `avpv_th_neuron` in the same graph ("most AVPV/PeN Kiss1 cells
co-express TH"). Decide whether they are one type or two before filing.

**UBERON gap found.** The PeN soma (`MBA:126`, periventricular hypothalamic nucleus **posterior** part)
has no UBERON term — only anterior (UBERON:8440007) and intermediate (UBERON:8440008) parts exist.
Using RP3V sidesteps this, but a UBERON request may be warranted.

### 6. `bnst_crf_neuron`

**Label** `bed nucleus of the stria terminalis corticotropin-releasing neuron`
**Synonyms** dlBNST CRF neuron (EXACT); ovBNST CRF neuron (RELATED)
**Parent** CL:4072021 `corticotropin-releasing neuron`

> **Definition.** A corticotropin-releasing neuron with soma in the anterolateral division of the bed
> nucleus of the stria terminalis, including its oval nucleus, which modulates pain sensitivity through
> local corticotropin-releasing factor release (Ide et al., 2013, PMID:23554470). It does not express
> calbindin, distinguishing it from the calbindin-positive principal nucleus population of the same
> complex (PMID:23554470). In mice the population is female-biased, with larger and more numerous cells
> in females; the difference is absent at postnatal day 5 and emerges by adulthood, and is
> gonadal-hormone dependent — ovariectomy reduces cell number in females while orchiectomy increases it
> in males (Tsukahara & Morishita, 2020, PMID:32848568). Corticotropin-releasing factor raises
> excitability selectively in type II neurons of this nucleus, an effect opposed by neuropeptide Y
> (PMID:23554470).

**Axioms**
```
has soma location  some UBERON:0011173 'anterior division of bed nuclei of stria terminalis'  ✓ [= MBA:359]
                   (or UBERON:0011176 'oval nucleus of stria terminalis' ✓ [= MBA:554] for the
                    ovBNST-restricted reading)
expresses          some [corticoliberin — PRO ID needed]
```

**Weakest of the four, and the reason is structural.** The only positive marker is Crh, which is already
what the parent term asserts — so the differentia is anatomical and dimorphic, not molecular. That is
legitimate for CL as a location-restricted child, but it does not meet the "defining molecular
description" bar. Additionally:

- The Calb1-negative fact **cannot be axiomatised**: calbindin is cytosolic, so
  `lacks_plasma_membrane_part` would be incorrect. Prose only.
- The node has **no `nt_type` at all**, so no neurotransmitter axiom is available.
- The node's three `anatomical_location` entries all point at the same `MBA:351` with three different
  `name_in_source` values (dlBNST, ovBNST, alBNST) — a curation artefact needing resolution into
  distinct terms first, since UBERON *does* have the subdivisions.

### 7. `trilaminar_cell_hippocampus` — FILED as CL#3744

Full drafted request retained at `reports/hippocampus/cl_term_requests/trilaminar_cell_hippocampus_ntr.md`.

**Label** `hippocampal trilaminar cell`
**Parents** CL:1001569 `hippocampal interneuron` + CL:0011005 `GABAergic interneuron`

> **Definition (as filed).** A GABAergic interneuron with soma at the stratum oriens/alveus border of
> hippocampal CA1, whose dendrites remain largely confined to stratum oriens while its local axon
> distributes across strata oriens, pyramidale and radiatum — the arrangement for which the type is
> named — and which additionally projects to the subiculum (Sik et al., 1995, PMID:7472426; Ferraguti et
> al., 2005, PMID:16280590). It expresses a high level of somato-dendritic muscarinic M2 acetylcholine
> receptor and lacks somatostatin, parvalbumin, vasoactive intestinal peptide, neuropeptide Y and
> calbindin (Katona et al., 2020, PMID:32016558). Its presynaptic inputs are unusually densely decorated
> with mGluR8a-containing terminals (PMID:16280590; PMID:32016558). Output synapses are strongly biased
> toward other interneurons, including parvalbumin-expressing cells, while also contacting pyramidal
> cell somata (PMID:32016558). Firing falls during movement and rises in prolonged bursts above 200 Hz
> during slow-wave sleep (PMID:32016558).

This term went from "do not file" to filed in one pass, once an ASTA deep research report
(`inputs/deepsearch/trilaminar_hippocampal_cells.pdf`) supplied the evidence. **The report also
overturned the KB node**, which is the cautionary tale of this survey — see Corrections below.

---

## Corrections found during the survey

These are KB defects, not CL proposals. Each should be fixed independently of any filing.

1. **`trilaminar_cell_hippocampus` lists `Pvalb` as a defining marker. It is wrong.** Parvalbumin appears
   in this literature as a marker of the cell's postsynaptic **targets** ("a strong bias towards
   interneurons as targets, including parvalbumin-expressing cells"), and the associated transcriptomic
   cluster is explicitly *Pvalb-negative* (Sst−/Pvalb−/Chrm2+/Ntng1+). Almost certainly a
   target-read-as-marker extraction error. It must move to `negative_markers`. **This error propagated:
   it caused an incorrect parent-term proposal (CL:4023018 `pvalb GABAergic interneuron`) earlier in this
   survey before the report corrected it.** An unsourced marker field is worse than an absent one.
2. **`trilaminar_cell_hippocampus`'s only reference, `PMID:28646648`, is an orphan** — absent from
   `references.json` and matching none of the 18 corpus IDs linked from the ASTA report. Replace, do not
   augment.
3. **`dg_granule_cell_hippocampus` has `cl_mapping: null`, but CL:2000089 `dentate gyrus granule cell` is
   an EXACT match** (same soma location, UBERON:0005381). Seven markers and good ephys made it score
   highly as a candidate; it needs a mapping added, not a term requested.
4. **`bistratified_cell_hippocampus`'s BROAD mapping to CL:0004247 is on the wrong basis** — that term is
   about dendritic stratification; the hippocampal cell is named for its axon. See Tier 1 §2.
5. **`ms_dbb_glutamatergic_neuron`'s soma term is knowingly wrong** (`UBERON:0002421 hippocampal
   formation` for an extrahippocampal soma). `UBERON:0007629 medial septal complex` is correct.
6. **`pv_basket_cell_hippocampus`'s submitted NTR used CL:0000118 `basket cell` as parent**, but
   **CL:2000088 `Ammon's horn basket cell`** exists and is the better parent. Same applies to any future
   `cck_basket_cell_hippocampus` filing.

---

## Identifier verification status

Verified present in the cached OAK DBs at time of writing:

- **CL** — 0000679, 0000693, 0000695, 0004247, 0011005, 0011006, 0012001, 1001569, 1001571, 2000088,
  2000089, 4023017, 4023018, 4023036, 4023062, 4023064, 4023121, 4023123, 4023128, 4023130, 4042030,
  4042035, 4072021, 4072102, 4310096
- **UBERON** — 0001877, 0001879, 0001880, 0002191, 0002421, 0002690, 0002741, 0005371, 0005381, 0007629,
  0011173, 0011176, 0014548, 0014550, 0014552, 0014554, 0014557, 8440005, 8440007, 8440008
- **GO** — 0061527, 0061534, 0061535, 0061544
- **PR** — 000007204 (estrogen receptor), 000011467 (netrin-G1), 000013502 (parvalbumin alpha),
  000014962 (VGLUT2), 000015665 (somatostatin)

**Not resolvable in local `cl.db`, needing a PRO lookup:** muscarinic acetylcholine receptor M2 (CHRM2),
kisspeptin, tyrosine hydroxylase, corticoliberin (CRH), calbindin, CHRNA2. `cl.db` carries only PR terms
already referenced by CL, so absence is not evidence the term does not exist in PRO.

---

## Recommended order of work

1. **`ms_dbb_glutamatergic_neuron`** — file next. Strong axioms, no blockers, and it corrects a known KB
   defect. Add a BROAD `cl_mapping` to CL:0000679 first.
2. **`olm_cell_ca1`** — richest evidence in the KB; needs only a drafting pass.
3. **`bistratified_cell_hippocampus`** — patch-seq backed; file together with the CL:0004247 mapping
   correction.
4. **`avpv_kiss1_neuron`** — resolve the `avpv_th_neuron` overlap and take a position on CL:4023128 first.
5. **`bnst_crf_neuron`** — file only if a location-restricted child is wanted; weak molecular differentia.
6. **`ivy_cell_hippocampus`** — settle the neurogliaform boundary question before drafting.
7. **`cck_basket_cell_hippocampus`** — decide PV-BC/CCK-BC as sibling children of CL:2000088.

**The general lesson from trilaminar:** a node that scores as "too thin to file" may be one deep-research
report away from filable — and that same report may overturn assertions already on the node. Run the
evidence pass *before* concluding a type is not a CL candidate, and treat unsourced marker fields as
suspect rather than as data.
