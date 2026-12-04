# Marker assay upgrade, run 1 (thalamus), 2026-12-04

Part of #338 / #340. Upgrades `NOT_STATED` marker sources on 8 nodes:
TRN, TRN Spp1 core, IGL (3), dLGN interneuron, the thalamic glutamatergic
umbrella, LD. 27 NOT_STATED sources on main at start (`targets.json`).

- `yield.tsv`: one row per NOT_STATED source (shared #338/#340 format).
  Shared request costs are charged to the first row of a group; rows whose
  marker gained the same new source share its `new_ref`.
- `scripts/`: reusable scripts for the `marker-assay-upgrade` skill; see
  `scripts/README.md`.
- `genes.yaml`: gene → alias table used by the reagent regexes.
- `raw/asta/`: every Asta response + `calls.jsonl` (15 calls).
- `raw/epmc/`: Europe PMC search JSON, full-text XML, parsed paragraphs,
  `requests.jsonl` (47 logged requests + 1 manual title search).

## Outcome

6 new assay-stated sources were added (5 new quotes plus 2 reused verified
quotes). 18 of 27 NOT_STATED sources now sit on a marker with a new
assay-stated source; 3 were skipped because the primary they cite is
already on the marker with an assay; 6 stay NOT_STATED with nothing new.

| Marker / node | New source | marker_type | Quote |
|---|---|---|---|
| Pvalb / trn_gabaergic | Wang et al. 2024 (PMID:38701789), STAR Methods | TRANSGENE_REPORTER | 269504403_259f232e (new) |
| Sst / trn_gabaergic | Martinez-Garcia 2020 (PMID:32699410) ISH | TRANSCRIPT | 216071449_724446e0 (reused) |
| Sst / trn_gabaergic | Martinez-Garcia 2020, SOM-Cre × tdT | TRANSGENE_REPORTER | 216071449_017f7a8a (reused) |
| Sst / trn_gabaergic | Li et al. 2020 (PMID:32699411), Smart-seq2 | TRANSCRIPT | 220696191_9424f461 (new) |
| Npy / igl_gabaergic, igl_npy (×2 fields) | Sanetra et al. 2024 (PMID:39055917), anti-NPY | PROTEIN | 270730971_86c29024 (new) |
| Penk / igl_gabaergic, igl_enk (×2 fields) | Chrobok et al. 2021 (PMID:34758124), RNAscope | TRANSCRIPT | 234348311_4366375a (new) |
| Calb1 / thalamic_glutamatergic_projection | Bakken et al. 2021 (PMID:34473054), scRNA-seq + RNA ISH | TRANSCRIPT | 237389962_7bdf55e3 (new) |
| Slc17a6 / laterodorsal | same preprint, abstract (VGluT2 immunofluorescence) | PROTEIN | 291827425_237fe8f0 (new) |

No existing source's `marker_type` was changed: none of their own quotes
states an assay.

## Kept NOT_STATED, with access state (targets for a PDF / supplement pass)

- TRN Pvalb ← PMID:24929424 → De Biasi 1994 (J Comp Neurol): no OA, not in Asta.
- TRN Gad1 ← Flores 2026 review: no citation for GAD67. The marker already has TRANSCRIPT (PMID:9053794).
- TRN Gabra4, Gabrd (negatives) ← Lee & Maguire 2014 → Cope 2005 (no OA) → Wisden 1992 (ISH; Asta OCR
  garbles δ/α; PDF 403) / Pirker 2000 / Jia 2005 (nothing returned). **Wisden 1992 states δ mRNA absent
  from the reticular nucleus; it needs a clean PDF read.**
- dLGN interneuron Grm5 ← PMID:17192427: pharmacology only; correct as NOT_STATED.
- Umbrella Pvalb ← PMID:37824646 (cites Jones, primate IHC): not reached; marker already has TRANSCRIPT.

## Skipped: the cited primary is already on the marker

- TRN Pvalb ← Flores 2026 → Klimczak 2024 (PROTEIN source already present; antibodies in Table S1).
- TRN Spp1 core ← Flores 2026 → Li 2020 (RNA-FISH source already present).
- dLGN interneuron Grm5 ← PMID:23392677 → Godwin 1996 (PROTEIN source already present).
