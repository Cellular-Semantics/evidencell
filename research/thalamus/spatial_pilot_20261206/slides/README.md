# Slide sources for the spatial pilot

Build scripts for the slide decks made from the pilot. The `.pptx` files and
rendered images aren't kept here; rebuild them with the steps below. These were
working scripts for one session: they run as they are, but several paths are
hard-coded to that machine (listed at the end).

## `discrete_domains/` → `discrete_domains_thalamus.pptx` (3 slides)

Discrete domains, shift maps, and domains by nucleus. Figures come from atlas-skills
`analyses/thalamus-colocation` (report 5, PR #88). The inputs are `r5_shift.json`
(identical to `../inputs/r5_shift.json`; copy it next to the scripts) and
`slide_data.json`, which was derived from it and from `r5_validate.json` (atlas-skills `f63be55`).

- `figs.py`: concept figure (AD 2614), and the earlier single-domain shift figure.
- `fig_map.py`: the two-panel shift map (Zhuang ABCA-1 section 70 left; Yao section 43 right).
- `same_shift.py`: checks whether 2675's shift helps its neighbours (the check behind slide 2).
- `build.js`: the deck (pptxgenjs).

The Python scripts import `r5_shift` and `r4_discrete` from the atlas-skills analysis
folder (path at the top of each), and need the `cell-positions` 0.4.0 package and
converted data (`uv run --with "cell-positions @ …pkg-cell-positions--v0.4.0…" --with matplotlib`).

## `thalamus_decks/` → three thalamus decks

`thalamus_mappings_summary.pptx`, `thalamus_mappings_detailed.pptx` and
`thalamus_example_slides.pptx`. They reflect the thalamus graphs at commit
`df594a38`, before the step 3 edges.

1. `extract.py` reads the KB graphs and the taxonomy DB into `data.json`. It
   expects a snapshot of the KB under `kb/kb/` and of this pilot folder under
   `kb/research/…`, relative to the working directory.
2. `prep.py` builds `deck_data.json` from `data.json` and the pilot TSVs.
   `at_levels.json` holds AT metrics by level, taken from the edges.
3. `fig_examples.py` makes the section images for the example slides: TRN,
   PVT side view, dLGN/SC. It needs the converted MERFISH data and the CCF term
   tables in the data root.
4. `build.sh deck.js out.pptx` builds one deck, validates it and renders it
   to JPEG. `lib.js` and `common_data.js` are shared by the three decks.

## Machine-specific paths to change

- **pptx skill.** `lib.js` and `discrete_domains/build.js` require `apply_theme.js`
  from the pptx skill directory. `build.sh` passes the skill's `validate.py` path.
- **Node modules.** `build.sh` sets `NODE_PATH` to a `node_modules` folder that
  has `pptxgenjs@3.12.0` (`npm install pptxgenjs@3.12.0`).
- **Renderer.** `build.sh` runs LibreOffice from
  `~/Applications/Libre_Office/LibreOffice.app/Contents/MacOS/soffice`.
- **Data root.** `fig_examples.py` and `fig_map.py` read
  `evidencell_wt/spatial-cell-positions/conf/spatial`.
- **Taxonomy DB.** `extract.py` reads the pilot worktree's
  `kb/taxonomy/CCN20230722/CCN20230722.db`.

## `registration_shift/` → `registration_shift_thalamus.pptx` (4 slides)

Replaces slide 2 of the discrete-domain deck. Two cases drawn before and after one common
shift over the registered CCF nuclei, each with a shift key (every domain's own best move from
one origin) and purity per domain; then the two-brain check of the one-brain verdicts.

- `fig_cases.py`: `case_{1,2}.png` and `key_{1,2}.png`, plus `cases.json`. Reads atlas-skills
  `results/r5_shift.json` and the converted data; run with the atlas-skills cell-positions project
  (`uv run --project …/packages/cell-positions --with matplotlib python fig_cases.py`).
- `quant.py`: `quant.json` from `../inputs/r5_validate.json` and `../inputs/r5_shift.json`.
- `build.js` via `build.sh build.js registration_shift_thalamus.pptx`.
