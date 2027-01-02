# aries-ingress-earthquake-study

Companion code of the study on the connection between the Aries solar ingress chart and earthquakes.

Work in the pipenv environment of the project:

```bash
pipenv sync --dev
pipenv run python -m planning.estimate_test_sample_size   # or, as the editor does:
pipenv run python planning/estimate_test_sample_size.py
```

## What the code does now

`estimate_test_sample_size` cleans the ISC-GEM catalogue with the fixed steps of the study and counts what the test block (the astronomical years 2014–2021) holds: 2,778 events, 775 cells and 1,666 cell-years. The count of cell-years is an upper estimate of the number of pairs in the test block: declustering and the search for a quiet year can only remove candidates. The search for a quiet year is not written yet.

Three scripts estimate what the pairing of the protocol (article 2.2) holds. In each of them an event gets a quiet year of the same block, within three years of its own and without a shock within 200 km of its cell.

`estimate_pairs_after_pairing` composes the pairs by the rule of chains of article 2.2.7 and repeats it 100 times in every block. Before declustering about 1,000 of the 1,666 candidates of the test block stay in a pair.

`uneven_use_of_years` shows why the pairs are composed by chains: when every event takes a quiet year at random, one event at a time, the years are used unevenly (article 2.2.5). `false_alarms` estimates how often the permutation test gives a false alarm in that case (article 2.2.5) and when the pairs are composed by chains; in the second table it also gives the AUC
from which the test rejects (article 4.1.1).

`auc_spread` prints the spread that the AUC measured on the test block is expected to have: its standard error for about 1,000 pairs and for the upper bound of 1,666, the chance ceiling, and the share of the experiments in which the measured AUC exceeds the threshold 0.55 for a true AUC (article 5.2.1). The table and the figures of that section are built from its output. This script needs no catalogue file.

All three are provisional: they are made before declustering, so every event that passed the filters is taken as closing a year, and the estimates are to be made again on the main shocks.

`declustering` (the module `catalog_data/declustering/declustering.py`, run as a script) separates the aftershocks from the main shocks by the method of Zaliapin and Ben-Zion (article 2.1.3). The parameters of the method are estimated on a training block and applied to the block that follows it. On the catalogue of the study the declustering removes 4,712 of the 17,409 events of the training block 1960–2006 (b = 1.0888, threshold −5.833 in log10 of the proximity) and 693 of the 2,778 events of the test block; with one event per cell and year, the test block then holds 1,598 cell-years against 1,666 before the declustering. The run takes about a minute.

The catalogue file is stored in `data/raw/` (see `data/README.md`). To reproduce them, run

```bash
pipenv run pytest
pipenv run python catalog_data/declustering/declustering.py
pipenv run python planning/estimate_test_sample_size.py
pipenv run python planning/estimate_pairs_after_pairing.py
pipenv run python planning/uneven_use_of_years.py
pipenv run python planning/false_alarms.py
pipenv run python planning/auc_spread.py
```

## Layout

The repository is arranged by the stages of the experiment. A stage is a folder with its code and, in `readme.md` and `readme-ru.md`, with the explanation of its functions and formulas.

| Directory | Content |
|---|---|
| `helpers/` | What several stages share: the catalog file and the blocks of years (`experiment.py`), the astronomical years, the cells of the 2°×2° grid, and the names of what the code passes from function to function (`type_annotations.py`: the event tables `Events`, `EventsWithYear`, `EventsWithCell`, `EventsWithYearAndCell`, and the lists of the pairing) |
| `catalog_data/` | Preparation of the catalog data (article 2.1): `raw_data/` reads the catalog file; `filtering/` holds the fixed filters; `declustering/` separates the aftershocks from the main shocks and, when it is run as a script, counts what each block holds (`declustering.py`); `deduplication/` keeps one event of each cell and year; `helpers/` holds the distance between two points |
| `feature_data/`, `model_training/`, `model_testing/`, `statistical_processing/` | The stages that follow in the plan of the experiment (article 1.5); their code is not written yet |
| `planning/` | Calculations made before the experiment: `estimate_test_sample_size.py` estimates the size of the test block; `estimate_pairs_after_pairing.py`, `uneven_use_of_years.py` and `false_alarms.py` estimate what the pairing of article 2.2 holds; `auc_spread.py` prints the spread of the AUC expected on the test block (article 5.2.1) |
| `tests/` | Tests of the packages |
| `data/` | The catalog file in `raw/`, stored in git under its licence (see `data/README.md`) |
| `protocol/` | The experimental protocol: LaTeX sources, figures, the built PDF and its Russian translation as a PDF |

## The protocol

`protocol/protocol.pdf` is the protocol of the experiment, version 0.5 (registered before the code of the checks of Sections 4.2 and 4.3 is written). Its sources are beside it: `protocol.tex` is the main file, `preamble.tex` the settings, `titlepage.tex` the title page, `body.tex` the text, `references.bib` the bibliography, and `figures/` holds every picture as an SVG source and as the PDF that the text includes. The title page names the commit of the sources the PDF was built from; `stamp.tex` holds it. 

`protocol/protocol-ru.pdf` is the same protocol in Russian. Only the PDF is stored: its LaTeX is generated from the Russian Markdown and is not kept here.

Each release is archived on Zenodo with a DOI. Version `v0.1` is
[10.5281/zenodo.25586078](https://doi.org/10.5281/zenodo.25586078), `v0.2` is
[10.5281/zenodo.25612790](https://doi.org/10.5281/zenodo.25612790), `v0.3` is
[10.5281/zenodo.25637892](https://doi.org/10.5281/zenodo.25637892), `v0.4` is
[10.5281/zenodo.25698362](https://doi.org/10.5281/zenodo.25698362) and `v0.5` is
[10.5281/zenodo.25702418](https://doi.org/10.5281/zenodo.25702418); the DOI of the latest version is
[10.5281/zenodo.25586077](https://doi.org/10.5281/zenodo.25586077).

Version 0.5 is also registered on OSF as a preregistration:
[10.17605/OSF.IO/HYNTV](https://doi.org/10.17605/OSF.IO/HYNTV).
