# General Tools

The `helpers/` folder contains what is needed for several stages of the experiment: the path to the catalogue file, blocks of years, astronomical years of events, and cells of the geographical grid.

## 1. Catalogue and Blocks of Years (Module `experiment.py`)

Section 2.2.2 of the protocol divides the data by the year of the event into blocks. For the final training, the training and validation blocks are combined into the full training block.

| Block | Years |
|---|---|
| Training block | 1960–2006 |
| Validation block | 2007–2012 |
| Full training block | 1960–2012 |
| Test block | 2014–2021 |

The 2013 temporal gap is not included in any block.

The module has two constants. `CATALOG` is the path to the catalogue file `data/raw/isc-gem-cat.csv`. `BLOCKS` holds the four blocks of years of the table, each with its English name: `training block`, `validation block`, `full training block`, `test block`.

## 2. Astronomical Year of the Event (Functions `add_astronomical_year` and `spring_ingress`)

Section 2.1.1 of the protocol counts the astronomical year $Y$ from the moment of the Sun's ingress into Aries of year $Y$ to the moment of the ingress of year $Y+1$. An event belongs to the year whose ingress directly preceded it: a shock on 20 January 2019 belongs to the astronomical year 2018.

The task is to find the astronomical year for each event in the catalogue. This is done by the `add_astronomical_year` function. It takes the `Events` table and returns the same table with a new column `astronomical_year` — the astronomical year of each event (type `EventsWithYear`).

The function finds the moments of ingress for all years: from the first calendar year of events to the last, and one year further. Each event is assigned the year of the last ingress that is not later than the event. An event that occurred at the moment of the ingress belongs to the new year.

The moment of ingress is found by the `spring_ingress` function. It takes the year and returns the moment when the Sun enters 0° Aries, in universal time without a time zone.

*How the function finds the moment.* The longitude of the Sun is counted from 0° Aries: before the ingress, it is negative, and after, it is positive. It is computed by the ephemeris library Swiss Ephemeris. The function divides the interval from 1 to 31 March in half. If the longitude is still negative in the middle of the interval, the ingress is in the second half, and the middle becomes the beginning of the interval; otherwise, it is the end. The division is repeated until the interval is less than one second (`INGRESS_ACCURACY_DAYS`). From 30 days to one second — 22 divisions: there remains an interval of 0.62 seconds, and the function returns its middle.

The moments of ingress that the function gives (with an accuracy of one second):

| Year | Moment of ingress in universal time |
|---|---|
| 2009 | 20 March, 11:43:38 |
| 2011 | 20 March, 23:20:44 |
| 2019 | 20 March, 21:58:26 |
| 2021 | 20 March, 09:37:28 |
| 2022 | 20 March, 15:33:25 |

## 3. Grid Cell (Function `add_cell_centers`)

Section 2.1.4 of the protocol introduces the location $L$ — a square cell of 2°×2° of the latitude–longitude grid. The grid starts at the point (0°, 0°), and a cell is named by the coordinates of its centre.

The task is to find the cell in which each event occurred. This is handled by the `add_cell_centers` function. It takes the `Events` table as input and returns the same table with two new columns: `cell_latitude` and `cell_longitude` — the latitude and longitude of the cell centre (type `EventsWithCell`).

For each coordinate $x$ — latitude or longitude — the cell number $k$ is equal to the quotient $x/2^\circ$ rounded down (the cell size `CELL_SIZE_DEGREES`); the coordinate of the centre is $2^\circ k+1^\circ$:

$$
k=\left\lfloor\frac{x}{2^\circ}\right\rfloor,\qquad x_{c}=2^\circ\,k+1^\circ.
$$

The centres have odd coordinates: (1, 1), (1, −1), (3, 1), and so on. A point on the common border of two cells belongs to the cell for which this border is the lower one.

## 4. Table and List Names (Module `type_annotations.py`)

The `type_annotations.py` module gives names to what the code passes from function to function. It does not create new types: for Python, a table of events is a table from the `pandas` library, and the lists of the pairing are ordinary lists. The names are in the function argument descriptions so that it is immediately clear what the function receives and what it returns.

| Name | What it stores |
|---|---|
| `Events` | catalogue records: `event_id`, `time`, `latitude`, `longitude`, `depth_km`, `magnitude` |
| `EventsWithYear` | `Events` and also `astronomical_year` — the astronomical year of the event (section 2.1.1) |
| `EventsWithCell` | `Events` and also `cell_latitude`, `cell_longitude` — the centre of the cell in which the event occurred (section 2.1.4) |
| `EventsWithYearAndCell` | `Events` with three added columns: `astronomical_year`, `cell_latitude`, `cell_longitude` |
| `RemovedCounts` | for each fixed filter, by its name, the number of records it removed |

The remaining names in the module relate to the selection of quiet years (section 2.2 of the protocol); the code for this selection has not yet been written in the stage folders.
