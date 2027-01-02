# Data Filtering

The `filters.py` module applies the fixed filters from section 2.1.2 of the protocol to the catalogue. The filters are called fixed because they do not use values estimated from the data: they are the same for any block of years.

Section 2.1.2 includes in the study only events with a magnitude of $M_w\geq5.5$ and removes four categories of records from the catalogue:

1. shocks with epicentres deeper than 300 km — they have a different spatial and tectonic structure;
2. records with incomplete data — without coordinates, exact time, magnitude or depth;
3. duplicates — records that belong to the same earthquake;
4. events with an absolute latitude of 55° or more — at high latitudes, the ingress chart changes within the same location.

The rules are defined in advance and applied equally to the entire catalogue before it is divided into blocks, and the number of removed records is saved in the report.

The task is to process all records in the catalogue through these rules in order and count how many records each one removes. The functions in the module do this: four simple filters, a duplicate search, and a function that applies them in sequence.

## 1. Simple Filters

Each filter receives the events table and returns a table of events that have passed it. The threshold for each is specified by a module constant.

| Function | What it keeps | Constant |
|---|---|---|
| `keep_magnitude_at_least` | events with a magnitude not less than the threshold | `MIN_MAGNITUDE` = 5.5 |
| `keep_depth_at_most` | events with a depth not greater than the threshold; an event with an unknown depth does not pass | `MAX_DEPTH_KM` = 300 |
| `drop_incomplete_records` | events that have time, coordinates and magnitude | — |
| `keep_within_latitude_band` | events with an absolute latitude less than the threshold; a latitude of exactly 55° does not pass | `MAX_ABS_LATITUDE` = 55 |

A record without a depth is already rejected by the depth filter: an unknown depth does not pass the comparison with the threshold. There are no records in the catalogue file with missing time, coordinates, depth or magnitude: events with poorly known epicentres or magnitudes are placed in a separate file, which the experiment does not read (see `data/README.md`). Therefore, the incomplete records filter does not remove any records from the study catalogue.

## 2. Duplicates (Function `drop_duplicates`)

The `drop_duplicates` function searches for duplicates. It receives the events table and returns a table without duplicates. The rows of the returned table are in the order of the groups — from the group with the earliest record to the group with the latest — and not in the original order.

Two records belong to the same earthquake when their epicentres are located within 10 km (`DUPLICATE_MAX_DISTANCE_KM`) of each other, and the times differ by less than a day (`DUPLICATE_MAX_TIME`). Records that are directly or indirectly related through intermediate records form a single group. One record remains from the group: the one with the largest magnitude; if the magnitudes are equal, the earliest one; if the magnitudes and time are equal, the one with the smallest `event_id`.

*How the function finds groups.* Records are sorted by time. For each record, the function scans earlier records and calculates the time difference to each of them; when the difference reaches one day, the scan stops, because earlier records cannot be duplicates. If the distance is less than 10 km, the groups of two records are merged: their common start becomes the earlier of their starts. In the end, the best record remains in each group — it is selected by the `keep_best_event_of_each_group` function of the `catalog_data/deduplication/` module.

*Example.* Three records lie at a longitude of 20.0° at different latitudes with a time difference of no more than one day:

| Record | Time | Latitude, ° | Magnitude |
|---|---|---:|---:|
| 1 | 20 January 2019, 12:00 | 10.00 | 5.5 |
| 2 | 20 January 2019, 13:00 | 10.05 | 5.6 |
| 3 | 20 January 2019, 14:00 | 10.10 | 5.7 |

0.05° of latitude is 5.56 km, and 0.10° is 11.12 km.

| Pair of records | Distance | Time difference | Duplicates |
|---|---:|---:|---|
| 1 and 2 | 5.56 km | 1 hour | yes |
| 2 and 3 | 5.56 km | 1 hour | yes |
| 1 and 3 | 11.12 km | 2 hours | no |

Records 1 and 3 are not duplicates, but each of them is related to record 2, so all three records form one group. In the group, record 3 remains — with the largest magnitude.

In the study catalogue, the filter removes 1,514 records.

## 3. Order of Application (Function `apply_fixed_filters`)

The `apply_fixed_filters` function handles the application of all filters in sequence. It receives a catalogue table and returns two things: a table of events that have passed all filters, and a dictionary `RemovedCounts`: for each filter, under its name, the number of records it removed.

The filters are applied in the order of section 2.1.2 of the protocol: magnitude, depth, incomplete records, duplicates, latitude. Each subsequent filter is applied to what remains after the previous one. In version 13.0 of the ISC-GEM catalogue:

| Filter | Records removed | Remaining |
|---|---:|---:|
| In the catalogue file | — | 76,944 |
| Magnitude less than 5.5 | 39,839 | 37,105 |
| Depth greater than 300 km | 1,600 | 35,505 |
| Incomplete records | 0 | 35,505 |
| Duplicates | 1,514 | 33,991 |
| Latitude of 55° or more | 2,307 | 31,684 |

The names of the filters in the dictionary are in English: `smaller than Mw 5.5`, `deeper than 300 km`, `incomplete records`, `duplicate records`, `at \|latitude\| of 55° and beyond`.

31,684 events pass all filters. They are not selected by year: of them, 22,996 fall in the astronomical years 1960–2021; the other 8,428 occurred before 1960 and 260 after 2021. The years are selected later, when the data are divided into blocks (section 2.2.2 of the protocol).
