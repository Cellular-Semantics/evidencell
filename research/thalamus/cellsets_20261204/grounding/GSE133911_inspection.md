# GSE133911 inspection (Phillips et al. 2019, PMID:31527803)

Inspected 2026-12-04. Local copy: `inputs/datasets/GSE133911_phillips2019_nuclei/` (git-excluded).

## Headline: this is NOT a single-nucleus dataset

"nuclei" in `GSE133911_thal_nuclei_*` means **anatomical thalamic nuclei**. Each of the
120 columns/rows is a **pooled bulk RNA-seq sample** of manually sorted, retrogradely
labelled neurons (14–200 cells per sample, `n_cells`) microdissected from one thalamic
nucleus. There are no per-cell or per-nucleus profiles and no cluster labels.
Per-sample, the identity is defined by observation: dissected nucleus + retrograde
injection site (+ reporter). Library chemistry is NuGEN Ovation RNA-seq v2 (full-length,
read counts, no UMIs), in contrast to GSE133912 (plate-based single cells with UMIs).

Consequence for AT: MapMyCells per-cell mapping does not apply directly (each profile
is a pooled average of tens of cells; read counts, not UMIs). Usable as a pseudo-bulk
reference per nucleus (e.g. correlation to atlas cluster means), not as a cell-level
query set.

## Files

| file | bytes | sha256 |
|---|---|---|
| GSE133911_thal_nuclei_counts.csv.gz | 3,957,773 | 860ca3a200ced2002250958cc1a08a6dc516428f716cb58b8d6ab309a4dda0f9 |
| GSE133911_thal_nuclei_metadata.csv.gz | 5,305 | 3d8936c34a5f3beeb8153904566be5c384025ebe1d8ae2c254a13bad3049fd03 |
| GSE133911_series_matrix.txt.gz | 6,646 | 1960801c8864ad3fb7232bdbf66c891b2d9144434d8093fac4ede6f51cbb000b |
| GSE133911_family.soft.gz | 8,115 | 0c59ee4cfb1342fb2db8f76c66e1b85ef4a08d9cba8174c4693985abfd8a560f |

Source: `https://ftp.ncbi.nlm.nih.gov/geo/series/GSE133nnn/GSE133911/{suppl,matrix,soft}/`.
The series lists exactly two supplementary files (counts + metadata); per-sample
supplementary files are `NONE`. Raw reads: SRA SRP213359 (not downloaded).
(The FTP `suppl/` directory listing was not returned by the HTML index, but both files
named in `!Series_supplementary_file` downloaded with HTTP 200 and pass `gunzip -t`.)

## Format facts

- **Orientation: samples × genes** (rows = samples, columns = genes) — same orientation as
  GSE133912 counts (cells × genes).
- **Two header rows**: row 1 = versioned Ensembl gene IDs (`ENSMUSG00000051951.5`, all
  16,538 versioned, GENCODE M13), row 2 = `gene_symbol` row (MGI symbols). First column
  = sample id. GSE133912 instead has a single header row of symbols only.
- Values are quoted, space-padded strings (`"  6352"`); parse with strip → numeric.
- **120 samples × 16,538 genes**; 0 NaN.
- **Value type: integer raw read counts** (featureCounts unique exon-mapping reads per
  gene). All integer, min 0, max 855,362. Per-sample totals 8.2 M – 26.4 M
  (median 15.6 M). Not normalised. Not UMI.
- Gene filtering already applied upstream (GEO: "Filtering (only genes with TPM>5 in at
  least 3 samples)") — the gene set is not the full transcriptome.
- Gene IDs: Ensembl unique (0 duplicates). Symbols: 5 duplicated symbols (10 columns):
  Gm4430, Gm2464, A230057D06Rik, **Dlg2** (ENSMUSG00000052572.16 and
  ENSMUSG00000108872.1), Gm36638. Use Ensembl IDs (strip version) as the key.
- Genome mm10; STAR 2.5.3a; cutadapt 1.16 (GEO data_processing).

## Sample IDs: metadata vs matrix

Metadata index (120) == matrix sample ids (120): **exact match, same order**, no
duplicates, none missing on either side. Sample id pattern
`{region}_{reporter}.{target}_{n}` (e.g. `PVT_AAV.st_1`, `MD_DiI.orb_1`); the prefix
equals `region` for all 120. GEO `thalamic_area` characteristic equals `region` for all
120 (joined by sample title), and GEO `injection_site` / `axon_labeling` agree with the
metadata columns (GEO spells `St` as `Striatum`).

## Metadata columns

17 columns (+ index). Full value counts for columns with < 50 distinct values.

| column | dtype | distinct | NA | values (count) |
|---|---|---|---|---|
| region | str | 22 | 0 | LP 9, VA 8, RE 8, AV 8, CM 7, PO 7, VL 6, VM 6, VPMpc 6, MD 6, AM 5, LD 5, LGd 5, IMD 4, PCN 4, CL 4, PF 4, SPA 4, AD 4, VB 4, PVT 3, IAD 3 |
| genotype | str | 2 | 0 | wildtype 119, 33.7-Gad2 1 (VA_DiI.m1_6) |
| reportrer (sic) | str | 3 | 0 | DiI 92, rAAV2retro-GFP 19, rAAV2retro-tdTom 9 |
| injection_site | str | 9 | 0 | St 30, M1_Ctx 20, Cg_Ctx 16, Rs_Ctx 16, V1_Ctx 14, Barrel_Ctx 11, Insula_Ctx 6, lc_Orb_Ctx 6, RS-Ctx 1 |
| axon_labeling | str | 2 | 86 | NA 86, virus_SNr_DCN 20, CTB_eyes 14 |
| animal_id | str | 87 | 0 | 87 strings for 120 samples; 13 are comma-joined pairs (pooled samples) |
| age | str | 59 | 3 | days; pooled samples carry comma-joined pairs ("90,95") |
| sex | str | 5 | 0 | M 61, F 46, M,M 11, F,F 1, F,M 1 |
| n_cells | str | 81 | 0 | cells sorted into the sample; 14–200; pooled samples comma-joined ("26,25") |
| is_pooled | int | 2 | 0 | 0 107, 1 13 |
| hrs_to_freezer | str | 58 | 3 | ~3–5.6 h; pooled samples comma-joined; one pooled value "NA,4.5" |
| batch_ovation_date | int | 14 | 0 | 20150602 16, 20150806 14, 20160217 13, 20150421 12, 20160204 12, 20160318 12, 20160405 12, 20150917 8, 20150901 4, 20150714 4, 20160111 4, 20160419 4, 20160314 4, 20151001 1 |
| lib_conc_nM | float | 107 | 0 | 2.6–10.45 nM |
| reads_total | int | 120 | 0 | 21.3 M – 53.7 M |
| reads_after_trimming | int | 120 | 0 | |
| reads_uniquely_mapped | int | 120 | 0 | 18.8 M – 46.8 M |
| mapping_rate | float | 120 | 0 | 0.78–0.90 |

**Region column**: `region` (= GEO `thalamic_area`), 22 nuclei.
**Cluster column**: none (bulk samples; no clustering).
**Batch column**: `batch_ovation_date` (cDNA amplification date).

## Cross-tabs

### region × injection_site (design: one target per region, fully nested)

| region | injection_site | reporter(s) | axon_labeling |
|---|---|---|---|
| AD | Rs_Ctx 4 | DiI | – |
| AM | Cg_Ctx 5 | DiI 4, AAV-tdTom 1 | – |
| AV | Rs_Ctx 7, RS-Ctx 1 | DiI | – |
| CL | St 4 | AAV-GFP | – |
| CM | St 7 | DiI 3, AAV-tdTom 4 | – |
| IAD | Cg_Ctx 3 | DiI | – |
| IMD | St 4 | AAV-GFP | – |
| LD | Rs_Ctx 5 | DiI | – |
| LGd | V1_Ctx 5 | DiI | CTB_eyes |
| LP | V1_Ctx 9 | DiI | CTB_eyes |
| MD | lc_Orb_Ctx 6 | DiI | – |
| PCN | St 4 | AAV-tdTom | – |
| PF | St 4 | AAV-GFP | – |
| PO | Barrel_Ctx 7 | DiI | – |
| PVT | St 3 | AAV-GFP | – |
| RE | Cg_Ctx 8 | DiI | – |
| SPA | St 4 | AAV-GFP | – |
| VA | M1_Ctx 8 | DiI | virus_SNr_DCN |
| VB | Barrel_Ctx 4 | DiI | – |
| VL | M1_Ctx 6 | DiI | virus_SNr_DCN |
| VM | M1_Ctx 6 | DiI | virus_SNr_DCN |
| VPMpc | Insula_Ctx 6 | DiI | – |

### region × batch_ovation_date

| region | batches (n samples) |
|---|---|
| AD | 20160204 (4) |
| AM | 20150917 (4), 20151001 (1) |
| AV | 20160204 (5), 20160405 (3) |
| CL | 20150602 (4) |
| CM | 20150602 (4), 20150806 (3) |
| IAD | 20160204 (3) |
| IMD | 20150421 (4) |
| LD | 20160217 (3), 20160405 (2) |
| LGd | 20160318 (5) |
| LP | 20160318 (7), 20160419 (2) |
| MD | 20160217 (6) |
| PCN | 20150602 (4) |
| PF | 20150602 (4) |
| PO | 20160314 (4), 20160405 (3) |
| PVT | 20150421 (3) |
| RE | 20150917 (4), 20160111 (4) |
| SPA | 20150714 (4) |
| VA | 20150421 (3), 20150806 (3), 20150901 (2) |
| VB | 20160405 (4) |
| VL | 20150421 (2), 20150806 (4) |
| VM | 20150806 (4), 20150901 (2) |
| VPMpc | 20160217 (4), 20160419 (2) |

Batch composition: 20150421 PVT/IMD/VA/VL; 20150602 CL/CM/PCN/PF; 20150714 SPA only;
20150806 CM/VA/VL/VM; 20150901 VA/VM; 20150917 AM/RE; 20151001 AM (1); 20160111 RE;
20160204 AD/AV/IAD; 20160217 LD/MD/VPMpc; 20160314 PO; 20160318 LGd/LP; 20160405
AV/LD/PO/VB; 20160419 LP/VPMpc.

### region × sex

AD M4; AM F5; AV M7 + M,M1; CL F4; CM F2 M5; IAD F1 M2; IMD F4; LD M4 + M,M1;
LGd M1 + M,M4; LP M9; MD M5 + M,M1; PCN F2 M2; PF F4; PO M6 + M,M1; PVT F3; RE F5 M3;
SPA F4; VA F7 M1; VB M1 + M,M3; VL F1 F,F1 F,M1 M3; VM F3 M3; VPMpc F1 M5.

### region × is_pooled (pooled = two animals combined)

AV 1, LD 1, LGd 4 (of 5), MD 1, PO 1, VB 3 (of 4), VL 2; all others 0.

## Confounds and oddities

- **Region is confounded with batch.** 11 of 22 regions (AD, CL, IAD, IMD, LGd, MD,
  PCN, PF, PVT, SPA, VB) come from a single amplification batch; SPA and PO/RE share
  batches with no other region in some dates. Region is also fully nested within
  injection site / reporter / axon-labeling (by design), and largely within sex
  (AM, CL, IMD, PF, PVT, SPA all-female; AD, LP, LGd, LD, MD, AV, PO, VB all-male).
  Region differences cannot be separated from batch/labelling/sex in this design.
- **Same animal in several samples/regions** (non-independent): e.g. ANM288726 → PVT,
  IMD, CL; ANM275797/800/801/803 → paired PCN+CM; ANM157061 etc. → paired AM+RE;
  ANM336177 appears in two different pooled samples (PO_DiI.s1_4, VB_DiI.s1_3);
  ANM286889 in VA_DiI.m1_2 and pooled VL_DiI.m1_2.
- **Pooled samples** (13): `animal_id`, `age`, `sex`, `n_cells`, `hrs_to_freezer` are
  comma-joined strings, so these columns are `str` not numeric.
- **NA**: `age` NA for VM_DiI.m1_1, SPA_AAV.st_2, AD_DiI.rs_4; `hrs_to_freezer` NA for
  VA_DiI.m1_2, VM_DiI.m1_6, MD_DiI.orb_4 and partially ("NA,4.5") for VL_DiI.m1_2;
  `axon_labeling` NA for 86 (not applicable — no anterograde labelling).
- **Spelling inconsistencies**: `injection_site` has `RS-Ctx` (1, AV_DiI.rs_4) vs
  `Rs_Ctx` (16) — same target; `Barrel_Ctx ` has a **trailing space** in all 11
  rows; column name `reportrer` (typo). GEO characteristic key is `striatumics:
  injection_site: …` (malformed key, value carries "injection_site:").
- **One transgenic sample**: VA_DiI.m1_6 genotype `33.7-Gad2` (all others wildtype).
- **Old animals**: AV_DiI.rs_6–8, LD_DiI.rs_4–5, VPMpc_DiI.ins_1–2 are ~441–447 days;
  the rest ~55–182 days.
- No cells without labels: every sample has a region.
- Duplicate gene symbols (5, incl. Dlg2) — key on Ensembl ID.

## Comparison with GSE133912 (single-cell sister series)

| | GSE133911 | GSE133912 |
|---|---|---|
| unit | pooled sorted neurons per nucleus (bulk) | single cells |
| orientation | samples × genes | cells × genes |
| gene header | Ensembl (versioned) row + `gene_symbol` row | symbols only |
| values | integer read counts (featureCounts), space-padded strings | integer UMI counts |
| metadata labels | `region`, `injection_site`, `reportrer`, `axon_labeling` | `Projection`, `cluster`, `joint_cluster`, `is_ODC` |
| batch | `batch_ovation_date` | `date_sort`, `date_cDNA`, `date_lib`, `plate` |

## How samples were obtained — GEO text (verbatim, from GEO, not the paper)

`!Series_summary` (GEO):
> We profiled the transcriptome of 22 thalamic nuclei. Nuclei were retrogradely labeled
> from their forebrain target areas, microdissected and fluorescent cells pooled.
> Anterograde tracing was used when identification of nuclear boundaries was ambiguous.
> We found that thalamic nuclei share a common axis of variance closely linked to the
> mediolateral spatial axis of thalamus. This axis was enriched in functionally relevant
> genes such as neurotransmitter receptors and ion channels, and was closely linked to
> functional and morphological properties of the neurons.

`!Series_overall_design` (GEO):
> Transcriptome profiling of 22 thalamic nuclei, defined via projection labeling

`!Sample_source_name_ch1` (GEO, all 120): "thalamic projection neurons"

`!Sample_extract_protocol_ch1` (GEO, identical for all 120):
> Retrogradely labelled cells were collected as previously described (Hempel et al., Nat
> Protoc 2007; (Hempel et al., Nat Protoc 2007, PMID 18007629; Sugino et al., eLife 2019,
> PMID 30977723). Coronal slices (200-300 μm) were cut and incubated for 1 hour with
> pronases and neural activity blockers in artificial cerebrospinal fluid (ACSF).
> Thalamic areas were then microdissected and the tissue dissociated. Fluorescent neurons
> were manually sorted, washed, aspirated into a small volume and lysed with 47 μL XB
> lysis buffer (PicoPure, Thermo Fisher), incubated for 5 min at 42ºC and stored at -80ºC.

> Upon thawing, total RNA was extracted using the PicoPure kit (KIT0204, Thermo Fisher)
> and External RNA Controls Consortium (ERCC) spike-ins added at 1: 10^5 dilution. cDNA
> was synthesized and amplified using the Ovation RNA-seq v2 kit (NuGEN), yielding 4-8 µg
> of cDNA, and sheared using a Covaris E220 sonicator. Libraries were generated using the
> Ovation rapid DR multiplexing kit (NuGEN), quantified by qPCR using Kapa Library
> Quantification for Illumina (KK4854, Kapa Biosystems), and sequenced on a HiSeq 2500
> flow cell (Illumina).

`!Sample_characteristics_ch1` (GEO) keys describing how each sample was defined:
`thalamic_area: {PVT|IMD|…}` (dissected nucleus), `striatumics: injection_site:
{Striatum|M1_Ctx|Rs_Ctx|RS-Ctx|Cg_Ctx|V1_Ctx|Barrel_Ctx|lc_Orb_Ctx|Insula_Ctx}`
(retrograde tracer injection site), and on 34 samples `axon_labeling:
{virus_SNr_DCN|CTB_eyes}` (anterograde labelling used to delimit nuclear boundaries).

`!Sample_data_processing` (GEO): "Truseq adapter trimming (cutadapt version 1.16, with
options --trim-n -n 3 -m 40)"; "Alignment to mouse genome (STAR, version 2.5.3a, using
ENCODE options for long RNAseq, see manual 3.2.2)"; "Counting unique exon-mapping reads
per gene (featurecounts, version 1.52, using gencode M13 annotation)"; "Filtering (only
genes with TPM>5 in at least 3 samples)"; "Genome_build: mm10";
"Supplementary_files_format_and_content: read counts per gene".

Inspection scripts (not committed) were run from the session scratchpad with
`uv run python -I`.
