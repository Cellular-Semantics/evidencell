# AD calretinin subtypes: Stage A discovery test (2026-12-06)

`just find-candidates` (CCN20230722, top 5, ranks 0 and 1) on the two new
subtype nodes, as in the KB (`cr_*`) and on copies with the AD parent's
markers (Htr2a, C1ql2), the ATN grandparent's (Slc17a6, Sox2, Cadm1) and the
parent's nt_type folded in (`folded_cr_*`, `folded_cr_*.yaml`; not KB nodes).
Hypothesis under test: CR+ medial ↔ 2613, CR- lateral ↔ 2614.

| Run | Rank 0, top 5 (score) |
|---|---|
| CR+ as in KB | 2614 (4) = 2613 (4) = 2622 PVT-PT (4), 5238 Astroependymal (3), 2615 AV (3) |
| CR- as in KB | 2614 (2) = 2613 (2), 5238 Astroependymal (1), 2615 AV (1), 2644 CM-IAD (1) |
| CR+ folded | 2614 (10), 2613 (9), 5238 Astroependymal (8), 2645 CM-IAD (7), 5260 Ependymal (6) |
| CR- folded | 2614 (8), 2613 (7), 5238 Astroependymal (6), 2645 CM-IAD (5), 5260 Ependymal (4) |

Rank 1: supertype 0641 (AD) first in every run.

## Findings

1. **Calb2 does not separate 2613 from 2614.** Presence is binary at
   val ≥ 0.1, so 2614's 0.68 and 2613's 4.85 both score +1 (CR+) or -1
   (CR- negative marker). The +2 tier needs the cohort's 95th percentile,
   which only PVT 2622 (9.97) reaches; 2613 sits at the 67th, because the
   AD-region cohort includes high-Calb2 midline/IAD clusters.
2. **Region cannot help.** Both subtypes are located in UBERON AD (MBA has
   no medial/lateral AD), and whole-AD region fraction favours 2614
   (0.96 vs 0.65 strict), so 2614 wins both nodes.
3. **Folding in ancestor markers** separates AD from AV, IAD and PVT more
   cleanly (2613/2614 become a clear top two), but adds a C1ql2 +2 for 2614
   (95th percentile) and so widens 2614's lead on the CR+ node. Equal
   weighting dilutes the subtype's one distinguishing marker.
4. **Non-neuronal clusters survive** (Astroependymal 5238, Ependymal 5260,
   VLMC 1189) even with nt_type glutamatergic folded in; Sox2 and Cadm1
   (grandparent) score them up.
5. As in the KB, the subtypes carry no nt_type and no inherited markers:
   find-candidates reads only the node's own properties.

Net: Stage A ranks 2614 first for both subtypes; it has no way to express
"higher in one sibling than the other". The 2613/2614 call rests on the
Calb2 values (7x apart), position within AD, and the Kapustina AT, none of
which Stage A scoring uses for this pair.
