# Data

The study uses the ISC-GEM Global Instrumental Earthquake Catalogue, version 13.0 (21 October 2026): <http://doi.org/10.31905/D808B825>.

## Licence

The catalogue is distributed under CC BY-SA 3.0 (<https://creativecommons.org/licenses/by-sa/3.0/>). Its file is stored in the repository as it was downloaded, with the notices of the International Seismological Centre at its head. The Centre asks for the citation: International Seismological Centre (2026), ISC-GEM Earthquake Catalogue, <https://doi.org/10.31905/D808B825>.

Every table derived from the catalogue — the events after the filters, the main shocks, the pairs — is distributed under the same licence, CC BY-SA 3.0, as a changed copy of the catalogue. The readme of the stage that makes a table says what was changed.

## Files

The archive of the catalog holds three files. The study reads one of them.

| File | Used for |
|---|---|
| `raw/isc-gem-cat.csv` | The catalog: the only file the study reads. It is stored in git. |
| `isc-gem-suppl.csv` | Events with a poorly known epicentre or magnitude; not used |
| `isc-gem-cat.kmz` | Map of the events for Google Earth; not used |
