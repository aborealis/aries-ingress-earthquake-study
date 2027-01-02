# Raw Data

The `catalog_loader.py` module reads the ISC-GEM catalogue file and keeps only the columns that the experiment uses.

## 1. Reading the Catalogue (Function `load_iscgem`)

Section 2.1.1 of the protocol specifies the data source: the ISC-GEM global earthquake catalogue, version 13.0 (2026), in which the magnitudes of events are converted to a single scale, $M_w$. The period starts in 1960: from this year, the catalogue is considered sufficiently complete for the magnitude threshold of the study.

The task is to read the catalogue file into an events table, which the other stages will use. The `load_iscgem` function handles the reading. It takes the path to the catalogue file and returns an `Events` table: one row is one catalogue record, and the rows are in the order of the file.

The file is structured as follows. It starts with comment lines containing information from the International Seismological Centre; each line begins with the `#` character. The file does not have a separate line with column names: the names are in the last comment line, separated by commas. The values in the rows are also separated by commas.

From the 31 columns in the file, the function takes six and gives them new names:

| File column | Table column | What it stores |
|---|---|---|
| `eventid` | `event_id` | record number in the catalogue |
| `date` | `time` | the time of the event in universal time |
| `lat` | `latitude` | latitude of the epicentre in degrees |
| `lon` | `longitude` | longitude of the epicentre in degrees |
| `depth` | `depth_km` | depth of the epicentre in kilometres |
| `mw` | `magnitude` | moment magnitude $M_w$ |

The columns are found by name, so their order in the file does not matter. The event time is converted to the time format of the `pandas` library, and the record number is converted to an integer. The other columns are not read.

In version 13.0 of the catalogue file: 126 comment lines, 76,944 records, 31 columns. The records cover the period from 4 April 1904 to 31 December 2022. The function does not select events by year: the year blocks are selected later, when the data are divided into blocks (section 2.2.2 of the protocol).
