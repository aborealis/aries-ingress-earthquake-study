# Preparing the Catalogue

The `catalog_data/` folder is the first stage of the experiment: data cleaning (section 2.1 of the protocol). It transforms the ISC-GEM catalogue file into a table of mainshocks — one per cell of the grid and astronomical year — with which the selection of quiet years and the composing of pairs begins (section 2.2 of the protocol).

The stage proceeds according to the sections of the protocol:

| Step | Folder | What it does | Protocol section |
|---|---|---|---|
| 1 | `raw_data/` | reads the catalogue file and keeps six columns (`load_iscgem`) | 2.1.1 |
| 2 | `filtering/` | applies fixed filters (`apply_fixed_filters`) | 2.1.2 |
| 3 | `declustering/` | divides events into mainshocks and aftershocks (`fit_mixture`, `proximity`, `crossing_between_domes`, `is_main_shock`) | 2.1.3 |
| 4 | `deduplication/` | leaves one mainshock per cell and year (`keep_one_event_per_cell_year`) | 2.1.4 |
| 5 | `pairing/` | selects quiet years and composes pairs — the code is not written yet | 2.2 |

The auxiliary functions of this stage lie in the folder `helpers/`: this is the distance between epicentres. The general tools of all the stages are in the folder `helpers/` at the root of the repository. Each function and its formulas are described in the `readme.md` of its folder.

What remains at the steps of the stage for version 13.0 of the ISC-GEM catalogue:

| Step | Result | Number |
|---|---|---:|
| Initial file | catalogue records | 76,944 |
| Filters | events that passed the filters | 31,684 |
| Year blocks | of them in the astronomical years 1960–2021 | 22,996 |
| Declustering | mainshocks: training block 1960–2006, validation block 2007–2012, test block 2014–2021 | 12,697, 1,579, 2,085 |
| Deduplication | one per cell and year in the same blocks | 9,509, 1,171, 1,598 |
