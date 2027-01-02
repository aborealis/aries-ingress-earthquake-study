# General Tools for Preparing the Catalogue

The distance between epicentres in kilometres is used in the proximity measure of the Zaliapin–Ben-Zion method (section 2.1.3 of the protocol), in the duplicate rule — closer than 10 km (section 2.1.2), and in the diagnostic counter for the edge effect — a radius of 100 km (section 2.1.3). This distance is calculated by the `distance_km` function in the `distance.py` module.

## Function `distance_km`

This function calculates the distances between the epicentres of two lists of data, that is, between all possible pairs: an epicentre from the first list and an epicentre from the second. It takes four arguments:

* latitudes of the first epicentres as a list. Each number in the list is the latitude of the epicentre of a single earthquake;
* longitudes of the first epicentres as a list;
* and two more lists for the epicentres of the second earthquakes, similarly.

The function outputs a table of distances in kilometres: it has as many rows as there are epicentres in the first two lists, and as many columns as there are epicentres in the second two. If there are $n$ epicentres in the first two lists and $m$ in the second two, the resulting table has $n$ rows and $m$ columns. In each cell, there is the distance between the epicentre with the row number from the first list and the epicentre with the column number from the second. If both lists contain the same $n$ events, the table is square: for 13 events in the example block, it is 13 × 13. If all four arguments are single numbers, the function returns a single number.

To generate all combinations of pairs, the first two lists are passed to the function as columns, and the second two as rows: this is how the `proximity` and `edge_effect_count` functions of the declustering call it. If four lists of the same length are passed, the function computes the distances only for the pairs with the same numbers.

The function itself does not discard the distance from a point to itself: for the pair “an epicentre from the first list and the same epicentre from the second”, it outputs 0 km. The code that calls the function removes the inappropriate pairs.

* The `proximity` function (declustering, item 3) fills the cells with infinity where the event in the column does not occur before the event in the row; this includes the cell of the distance from an event to itself.
* The `edge_effect_count` function (declustering, item 7) passes two lists of events from different blocks to the function — the mainshocks of the first 90 days of the block and the events of the last 90 days of the previous block — so that the same event does not appear in both lists.

The Earth is taken as a sphere with a radius of $R=6371$ km. An epicentre is a point on the surface of the sphere, defined by its latitude and longitude. The distance is equal to the radius multiplied by the central angle between the points:

$$
r = 2R\arcsin\sqrt{h},
$$

And the value $h$ itself — the square of the sine of half the central angle — is calculated from the latitude and longitude of each shock using the haversine formula:

$$
h=\sin^{2}\frac{\varphi_2-\varphi_1}{2}+\cos\varphi_1\cos\varphi_2\sin^{2}\frac{\lambda_2-\lambda_1}{2},
$$

where:

* $\varphi_1$ and $\lambda_1$ are the latitude and longitude of the first epicentre;
* $\varphi_2$ and $\lambda_2$ are the latitude and longitude of the second epicentre.
