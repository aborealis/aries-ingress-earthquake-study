# Deduplication by Location and Year

Several events that occurred in the same year $Y$ in the same location $L$ constitute a group of events. According to the protocol, our task is to leave only one event in the given $(L,Y)$.

## 1. Best Event of Each Group (Function `keep_best_event_of_each_group`)

Recall that section 2.1.4 of the protocol introduces the location $L$ — a square cell of 2°×2° in latitude and longitude. Several mainshocks in one cell during one astronomical year give almost the same ingress chart, so they belong to one example. For reproducibility, one event is deterministically left in the cell and year: the one with the largest magnitude; if the magnitudes are equal, the first one chronologically; if the magnitude and time coincide, the record with the smallest `event_id`. The remaining event is called the mainshock in the cell, and the rest are removed as duplicates. The same rule is applied to a group of duplicate records in section 2.1.2.

The function `keep_best_event_of_each_group` determines one event that meets these criteria in each group.

It takes two arguments: the events table and a list of columns, `group_columns`.

1. In the events table, one row is one event, and one column is one property of the event. In addition to the six columns of the `Events` table (`event_id`, `time`, `latitude`, `longitude`, `depth_km`, `magnitude`), it has columns by which events are divided into groups.
2. `group_columns` is the list of the names of the columns by which events are divided into groups.

The function is also used in another task of the protocol. According to the same rule in section 2.1.2, it selects the remaining record in a group of duplicates: the `drop_duplicates` filter of the `filtering/` folder calls it from there and passes one column, `group`.

The columns for dividing events into groups have different compositions depending on who calls this function. This is why the names of these columns are passed as a separate parameter.

* If the function is used to leave one event in an astronomical year (as part of `keep_one_event_per_cell_year`, described below), then these three columns are added to the events table: `cell_latitude` and `cell_longitude` (the coordinates of the centre of the cell $L$) and `astronomical_year` (the year $Y$); then the `group_columns` parameter contains these three names.
* If the function is used when filtering duplicates (as part of `drop_duplicates` from the `filtering/` folder), then one column is added to the events table: `group` — the number of the group of duplicate records to which the record belongs; then the `group_columns` parameter contains one name, `group`.

The function sorts the table by the group columns, and within a group — by magnitude (in descending order), time, and `event_id` (in ascending order), and takes the first row of each group. Therefore, the rows of the returned table are in the order of the groups, and not by time.

## 2. One Event per Cell and Year (Function `keep_one_event_per_cell_year`)

The function `keep_one_event_per_cell_year` is responsible for leaving one event in each cell and astronomical year. It takes a table where each event already has an astronomical year and the coordinates of its cell (type `EventsWithYearAndCell`), and returns a table of the same type with one row per cell and year.

Three additional columns, `cell_latitude`, `cell_longitude`, and `astronomical_year`, are added to the events table beforehand by the general functions `add_cell_centers` and `add_astronomical_year` of the folder `helpers/`. Therefore, the function passes the `EventsWithYearAndCell` table and the names of the three added columns to the function `keep_best_event_of_each_group` that it calls (item 1).

In the experiment, the function is applied to the mainshocks of the block after declustering. On version 13.0 of the ISC-GEM catalogue:

| Block | Number of mainshocks before deduplication | Remaining after deduplication | Removed | Share removed |
|---|---:|---:|---:|---:|
| Training block 1960–2006 | 12,697 | 9,509 | 3,188 | 25.1% |
| Validation block 2007–2012 | 1,579 | 1,171 | 408 | 25.8% |
| Full training block 1960–2012 | 14,262 | 10,670 | 3,592 | 25.2% |
| Test block 2014–2021 | 2,085 | 1,598 | 487 | 23.4% |

The number that remains is the number of cells with an astronomical year in which there was at least one mainshock. The module `declustering.py`, run as a script, prints these numbers together with the numbers of the declustering (readme of the folder `catalog_data/declustering/`).
