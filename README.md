# aries-ingress-earthquake-study

Companion code of the study on the connection between the Aries solar ingress chart and earthquakes.

Work in the pipenv environment of the project:

```bash
pipenv sync --dev
pipenv run python -m planning.estimate_test_sample_size   # or, as the editor does:
pipenv run python planning/estimate_test_sample_size.py
```

## What the code does now

`estimate_test_sample_size` cleans the ISC-GEM catalogue with the fixed
steps of the study and counts what the test block (the astronomical years
2014–2021) holds: 2,778 events, 775 cells and 1,666 cell-years. The count of
cell-years is an upper estimate of the number of pairs in the test block:
declustering and the search for a quiet year are not written yet.

To reproduce it, put the catalogue file into `data/` (see `data/README.md`) and run

```bash
pipenv run pytest
pipenv run python planning/estimate_test_sample_size.py
```

## Layout

| Directory | Content |
|---|---|
| `catalog/` | Cleaning of the ISC-GEM catalog: reading the file, fixed filters, cells of the 2°×2° grid, astronomical years, one event per cell and year |
| `planning/` | Calculations made before the experiment; `estimate_test_sample_size.py` estimates the size of the test block |
| `tests/` | Tests of the packages |
| `data/` | The catalog file, downloaded by hand (not stored in git) |
| `protocol/` | The experimental protocol: LaTeX sources, figures and the built PDF |

## The protocol

`protocol/protocol.pdf` is the protocol of the experiment, draft 0.2 (not
registered yet). Its sources are beside it: `protocol.tex` is the main file,
`preamble.tex` the settings, `titlepage.tex` the title page, `body.tex` the
text, `references.bib` the bibliography, and `figures/` holds every picture as
an SVG source and as the PDF that the text includes. The title page names the
commit of the sources the PDF was built from; `stamp.tex` holds it.

Each release is archived on Zenodo with a DOI. Version `v0.1` is
[10.5281/zenodo.25586078](https://doi.org/10.5281/zenodo.25586078); the DOI
of the latest version is
[10.5281/zenodo.25586077](https://doi.org/10.5281/zenodo.25586077).
