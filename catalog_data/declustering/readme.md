# Algorithms of the Module `declustering.py`

The module `declustering.py` performs the declustering of data by the Zaliapin–Ben-Zion method (section 2.1.3 of the protocol). It divides the events of each block of data into mainshocks and aftershocks and, run as a script, counts what remains in each block after the declustering and after the deduplication by location and year (section 2.1.4).

Section 2.1.3 briefly describes the method. This document explains the numerical methods in more detail.

Recall that for two shocks, one of which occurred earlier than the other, the proximity measure is defined by section 2.1.3:

$$
\eta=t\,r^{d}\,10^{-bm},
$$

where:

* $t$ is the time between shocks in years: the difference between the instants divided by 365.25 days;
* $r$ is the distance between epicentres in kilometres (item 2);
* $m$ is the magnitude of the earlier shock;
* $d$ is the exponent that describes the spatial distribution of the shocks; it is equal to 1.6;
* $b$ is a parameter that determines how much the magnitude of the preceding event affects the proximity estimate.

## 1. Estimating the Parameter $b$ (Function `b_value`)

The parameter $b$ is included in the proximity measure as a multiplier $10^{-bm}$, where $m$ is the magnitude of the earlier shock. The larger $b$, the closer a large shock is to the events that follow it. This number is not set in advance; it is estimated from the training block.

The `b_value` function estimates this parameter based on the magnitudes of the training block. The function takes the magnitudes of the events from the training block as an array of numbers and returns a single number.

The estimate is based on the Gutenberg–Richter law (section 2.1.3): the number of events with a magnitude of at least a given value decreases as the magnitude grows, in a geometric progression, and $b$ is the exponent of this decrease. For the magnitudes above the threshold $M_c$, the maximum likelihood estimate of the parameter $b$ is:

$$
\hat b=\frac{\log_{10} e}{\langle m\rangle - M_c},
$$

where:

* $\langle m\rangle$ is the mean magnitude of the events in the training block;
* $M_c$ is the lower magnitude threshold of the catalogue, equal to 5.5: this is the same number as `MIN_MAGNITUDE` in the fixed filters in section 2.1.2, and the function takes it from there;
* $\log_{10} e\approx 0.4343$ is a multiplier that converts the natural logarithm to the base-10 logarithm.

To compute the mean of the array, the function uses the standard `mean()` function from the `numpy` library.

## 2. Distance Between Epicentres (Function `distance_km`)

The distance $r$ between the epicentres of two shocks in kilometres enters the proximity measure. The `distance_km` function, which lies in the folder of general functions `catalog_data/helpers/`, computes this distance. More about what this function does is in the `readme.md` of that folder.

## 3. Proximity of an Event to Preceding Events (Function `proximity`)

The `proximity` function calculates the proximity measure:

$$
\eta=t\,r^{d}\,10^{-bm},
$$

It takes as input the events of a block in chronological order and the parameter $b$ (item 1) and outputs one number per event — the smallest proximity measure $\eta$ to one of the preceding shocks; by it one sees whether the event is an aftershock of one of its predecessors.

The smaller $\eta$ is, the more closely related the two events are. Each factor acts in one direction. The more time has passed, the larger $\eta$ becomes, and it is proportional. The farther apart the epicentres are, the larger $\eta$ is: as $r^{1.6}$. The larger the earlier shock, the smaller $\eta$ is: an increase in magnitude by one unit reduces $\eta$ by a factor of $10^{b}$, that is, when $b=0.8686$, by a factor of 7.4, and when $b=1.0888$, by a factor of 12.3.

*What the function calculates.* The events in the block are renumbered in time order: event 1 is the earliest. For an event with number $j$, the function compares it with all events in the block that occurred earlier and takes the smallest proximity measure:
$$
\eta_j=\min_{i<j}\, t_{ji}\, r_{ji}^{d}\, 10^{-b m_i},
$$

where:

* $i$ is the number of the earlier event, from 1 to $j-1$;
* $t_{ji}$ is the time in years between event $j$ and the earlier event $i$;
* $r_{ji}$ is the distance in kilometres between the epicentres of events $j$ and $i$;
* $m_i$ is the magnitude of event $i$;
* the notation $\min_{i<j}$ means the smallest of the values for all events $i$ that occurred before event $j$.

The first event in the block has no predecessors, and its proximity measure is undefined: the function returns a non-numeric value (nan) for it. The magnitude of the event $j$ itself is not included in the calculation. Any event in the block that occurred earlier is considered a predecessor, including one that will later receive the aftershock label: the labels are assigned later, in item 6.

*An example of how the function calculates the proximity measure for event $j$.* It constructs a matrix: rows are later events, columns are earlier events, and each cell holds the proximity measure of the pair $ji$: $\eta_{ji}$. Cells where the event in the column does not occur before the event in the row are filled with infinity. Then, the minimum in the row is the smallest of the proximity measures of event $j$ to its predecessors: $\eta_j$ indicates whether event $j$ is an aftershock of one of the predecessors in the row. In order for the matrix to fit in memory, the rows are taken in small batches of 128 (`ROWS_AT_A_TIME`): at one pass, the function calculates the proximity measure of 128 events to all the previous events of the block. The full matrix of the training block 1960–2006 of the study catalogue is 17,409 × 17,409, about 303 million cells (2.4 GB of RAM), and the submatrix of 128 rows is about 2.2 million cells (18 MB of RAM). In the example block, there are 13 events, and it fits completely into the submatrix. The result does not depend on the number of rows in the submatrix: the minimum of the proximity measure is taken in each row over all columns.

*Example block.* The example block is the training block of the toy catalogue of 17 events; the document shows the calculation on its numbers. All events in the toy catalogue are located on the equator, and the times are given in universal time. The first 13 events belong to the astronomical years 2009 and 2010 and form the example block; events 14–17 belong to the astronomical year 2011 and form the following block. When "event 5" is mentioned below, it refers to the event with number 5 in the table of the toy catalogue.

| No. | Time | Longitude, ° | Magnitude |
|---|---|---:|---:|
| 1 | 1 May 2009, 00:00 | 0.00 | 7.0 |
| 2 | 1 May 2009, 06:00 | 0.10 | 5.5 |
| 3 | 3 May 2009, 00:00 | 0.05 | 5.6 |
| 4 | 1 June 2009, 00:00 | 0.20 | 5.7 |
| 5 | 1 August 2009, 00:00 | 60.00 | 6.5 |
| 6 | 1 August 2009, 12:00 | 60.05 | 5.5 |
| 7 | 1 November 2009, 00:00 | 120.00 | 6.0 |
| 8 | 2 November 2009, 00:00 | 120.10 | 5.5 |
| 9 | 15 January 2010, 00:00 | 150.00 | 6.2 |
| 10 | 20 April 2010, 00:00 | -170.00 | 5.8 |
| 11 | 1 July 2010, 00:00 | -120.00 | 6.9 |
| 12 | 1 July 2010, 06:00 | -119.95 | 5.5 |
| 13 | 10 January 2011, 00:00 | -60.00 | 6.3 |
| 14 | 5 April 2011, 00:00 | -59.90 | 5.6 |
| 15 | 1 June 2011, 00:00 | 30.00 | 6.0 |
| 16 | 1 June 2011, 12:00 | 30.05 | 5.5 |
| 17 | 1 September 2011, 00:00 | 90.00 | 5.9 |

*Example in numbers.* Let us take the first six events from the example block. The table shows the base-10 logarithms of the proximity measure ($\log_{10}\eta$); a dash means that the event in the column does not occur earlier than the event in the row:

| Later / Earlier | $i=1$ | $i=2$ | $i=3$ | $i=4$ | $i=5$ |
|---|---:|---:|---:|---:|---:|
| $j=2$ | $-7.571$ | — | — | — | — |
| $j=3$ | $-7.150$ | $-5.905$ | — | — | — |
| $j=4$ | $-4.996$ | $-4.178$ | $-4.009$ | — | — |
| $j=5$ | $-0.560$ | $0.740$ | $0.646$ | $0.388$ | — |
| $j=6$ | $-0.557$ | $0.743$ | $0.649$ | $0.392$ | $-7.317$ |

Let us calculate the cell "event 2, event 1" using the formula.

* $t_{21}$: Event $j=2$ occurred 6 hours after event $i=1$, that is, 0.25 days, or $0.25/365.25=0.0006845$ years.
* $r_{21}$: The longitudes of the events differ by 0.10°, so $r=11.119$ km and $r^{1.6}=47.18$.
* $10^{-bm}$: The magnitude of event 1 is 7.0, and $10^{-bm}=10^{-0.8686\cdot 7.0}=8.315\cdot 10^{-7}$.

We multiply: $\eta=0.0006845\cdot 47.18\cdot 8.315\cdot 10^{-7}=2.685\cdot 10^{-8}$. The base-10 logarithm $\log_{10}\eta=-7.571$ — this is the number in the table.

*Logarithm of the proximity measure.* In the training block of the catalogue, the proximity measures lie in the range from $10^{-11.8}$ to $10^{-2.4}$. But in calculations, we always work with their base-10 logarithms. First, the model requires it: the lognormal distribution of the quantity $\eta$ is the normal distribution of its base-10 logarithm $x$ (item 4). Second, the logarithm transforms the proximity formula from a product into a sum:
$$
x=\log_{10}\eta=\log_{10} t+d\,\log_{10} r-b\,m.
$$

For event 2 in the example: $\log_{10} t=-3.165$, $1.6\cdot\log_{10} r=1.674$, $-bm=-6.080$, and the sum is $-7.571$ — the same number as in the table.

The predecessor to which an event is linked by the proximity measure is not always the most recent shock. Event 5 shows this clearly.

* $\eta_{54}$: Event 5 is 61 days and 6649 km away from event 4; with a magnitude of 5.7, we get $\eta=2.445$ (column 4).
* $\eta_{51}$: It is 92 days and 6672 km away from event 1, but the magnitude of event 1 is 7.0, and we get $\eta=0.275$ (column 1) — almost 9 times smaller.
* The magnitude of event 1 is 1.3 greater, so the multiplier $10^{-bm}$ is $10^{0.8686\cdot 1.3}=13.5$ times smaller, and this outweighs the difference in time.

The number of days in a year does not affect the result. If all time values are multiplied by a single number, all $\eta$ values will be multiplied by the same number, all $x$ values will shift by the same amount, and the threshold (item 5) will shift along with them. Therefore, comparing with the threshold (item 6) will yield the same labels. In the code, 365.25 days (`DAYS_PER_YEAR`) is used simply to reflect reality.

## 4. Estimating a Mixture of Two Lognormal Distributions (Function `fit_mixture`)

After calculating the proximity measure $\eta$ for each event, we divide the data in the entire training block into two groups: mainshocks and aftershocks.

The division is based on the assumption that the $\eta$ values form two distinct clusters:

- **Small $\eta$** — events closely related to preceding shocks. These are clustered events that the method assigns to aftershocks.
- **Large $\eta$** — events whose relationship to preceding shocks is less pronounced. These are the mainshocks — the events not assigned to the aftershocks.

To describe both clusters at once, the distribution of $\eta$ values is represented as a mixture of two lognormal distributions:

$$
f(\eta)=\pi_1 f_1(\eta)+\pi_2 f_2(\eta),
$$

where $f_1$ and $f_2$ are the densities of the two lognormal distributions (aftershocks and mainshocks), and $\pi_1$ and $\pi_2$ are their weights, which sum to one.

The `fit_mixture` function estimates the parameters of the mixture. It takes as input the logarithms of the proximity measure $\log_{10}\eta_j$, all except for the first event, which does not have a proximity measure, and returns the mixture parameters in the form `Mixture(share, mean, spread)`: the weights $\pi_1, \pi_2$, the means $\mu_{1,2}$, and the standard deviations $\sigma_{1,2}$ of the two components.

A mixture of two components is needed to find the threshold between the clusters (item 5). The values $x=\log_{10}(\eta)$ of the events in the block form two clusters: small $x$ values are aftershocks, and large values are background events, that is, mainshocks (section 2.1.3). In the example block, the clusters are far apart: for the six aftershocks, $x$ ranges from $-7.966$ to $-4.996$, and for the six mainshocks with a predecessor, it ranges from $-0.560$ to $0.249$.

Each parameter of the mixture describes its cluster. The weight indicates what proportion of the values belong to the cluster; the mean indicates where the dome of the cluster is located; and the standard deviation indicates how widely the values are scattered around the dome. In the training block 1960–2006 of the study catalogue (item 5), the values of the aftershocks are scattered 2.2 times more widely than the values of the mainshocks: the standard deviation is 1.52 compared to 0.68.

### 4.1. Algorithm of the Numerical Method

#### 4.1.1. Densities and Likelihood

Each of the two clusters is described by a lognormal distribution. The quantity $\eta$ is lognormally distributed if its base-10 logarithm $x=\log_{10}(\eta)$ is normally distributed.

Any distribution of a scalar quantity $x$ has a function called the distribution density: by it one calculates what proportion of observations with a value of $x$ (out of the total number of observations) falls within an interval $\Delta x$. For a normal distribution with mean $\mu$ and standard deviation $\sigma$, the distribution density is well known and is described by the formula
$$
\varphi(x)=\frac{1}{\sigma\sqrt{2\pi}}\exp\left(-\frac{(x-\mu)^2}{2\sigma^2}\right),
$$

The proportion of examples in a narrow interval of width $\Delta x$ is approximately equal to the product of the density and the interval width, $\varphi(x)\,\Delta x$, where $x$ is any point in the interval: within a narrow interval, the density hardly changes. The narrower the interval, the more accurate the approximation. The higher the density graph above a certain point on the axis, the denser the examples are at that point.

The density is taken per unit of the abscissa axis, so its values depend on how the quantity is counted — here it is $x$ or $\eta$. The proportion of values in the interval does not depend on the way of counting. This is what we use: the same proportion of examples, calculated for $x=\log_{10}\eta$ and for $\eta$, links both densities $\varphi(x)$ and $f(\eta)$.

Let us compute the densities of the components $f_{1,2}(\eta)$ in terms of the densities $\varphi_{1,2}(x)$. Take a narrow interval of the $x$ axis — from $x$ to $x+\Delta x$ — and compute the proportion of values in it in two ways.

* On the $x$ scale, the proportion of observations is approximately equal to $\varphi_{1,2}(x)\,\Delta x$.
* On the $\eta$ scale, this is the same proportion of observations, approximately equal to $f_{1,2}(\eta)\Delta\eta$.

The observations themselves lie in the interval from $10^{x}$ to $10^{x+\Delta x}$. The width $\Delta\eta$ of this interval is equal to
$$
\Delta\eta=10^{x+\Delta x}-10^{x}=10^{x}\left(10^{\Delta x}-1\right)\approx 10^{x}\,\Delta x\,\ln 10,
$$

where:

* $\Delta x$ is the width of the same interval on the $x$ axis;
* $\ln 10\approx 2.303$ is the natural logarithm of ten.

The last equality is valid for a narrow interval and is obtained by expanding the base-10 logarithm in a Taylor series. Let $\varepsilon$ be the proportion by which $10^{x+\Delta x}$ is greater than $10^{x}$: $10^{x+\Delta x}=10^{x}(1+\varepsilon)$, then $10^{x+\Delta x}-10^{x}=10^{x}\varepsilon$. Let us take the base-10 logarithm of both sides of the first equality: $x+\Delta x=x+\log_{10}(1+\varepsilon)$, that is, $\Delta x=\log_{10}(1+\varepsilon)$. Let us expand the base-10 logarithm in a Taylor series. To do this, let us express it in terms of the natural logarithm: the natural logarithm is equal to the base-10 logarithm multiplied by $\ln 10$. The Taylor series of the natural logarithm is known, and we get
$$
\log_{10}(1+\varepsilon)=\frac{\ln(1+\varepsilon)}{\ln 10}=\frac{1}{\ln 10}\left(\varepsilon-\frac{\varepsilon^{2}}{2}+\frac{\varepsilon^{3}}{3}-\ldots\right).
$$

For small $\varepsilon$, each subsequent term in the series is much smaller than the previous one, so only the first one remains: $\Delta x=\log_{10}(1+\varepsilon)\approx\varepsilon/\ln 10$. Hence, $\varepsilon\approx\Delta x\ln 10$ and $10^{x+\Delta x}-10^{x}=10^{x}\varepsilon\approx 10^{x}\Delta x\ln 10$ — this is the last equality in the formula. For example, if $\Delta x=0.001$, then the proportion $\varepsilon=10^{0.001}-1=0.0023$, and $\Delta x\ln 10=0.001\cdot\ln 10=0.0023$.

Since the proportions of values, expressed in the coordinates $x$ and $\eta$, are equal, we can write this as:
$$
f_{1,2}(10^{x})\cdot 10^{x}\,\Delta x\,\ln 10\approx\varphi_{1,2}(x)\,\Delta x.
$$

Let us cancel out $\Delta x$ and replace $10^{x}$ with $\eta$, and $x$ with $\log_{10}\eta$. The narrower the interval, the more accurate the approximation; the exact formula below is the limit of this approximation as $\Delta x\to 0$:
$$
f_{1,2}(\eta)=\frac{\varphi_{1,2}(\log_{10}\eta)}{\eta\,\ln 10}.
$$

Now let us return to the mixture of two lognormal distributions:

$$
f(\eta)=\pi_1 f_1(\eta)+\pi_2 f_2(\eta),\qquad \pi_1+\pi_2=1,
$$

where:

* component 1 describes the cluster of aftershocks, and component 2 describes the cluster of mainshocks, as in section 2.1.3 of the protocol;
* $\mu_{1,2}$ is the mean of the first and the second component, respectively: the place of its dome on the $x$ axis;
* $\sigma_{1,2}$ is the standard deviation of each component: the width of its dome;
* $\pi_{1,2}$ is the weight of each component: the proportion of events belonging to its cluster.

The densities $f_1$ and $f_2$ are not calculated further: both the parameters of the mixture are fitted and the threshold is sought in $x$, through the densities $\varphi_1$ and $\varphi_2$. The same mixture, written in terms of $x$, is $\pi_1\varphi_1(x)+\pi_2\varphi_2(x)$ with the same weights, means, and standard deviations, and the formulas for $\varphi_{1,2}(x)$ are well known and explicitly contain the means and standard deviations.

This mixture has five parameters: two weights, two means, and two standard deviations (the second weight is determined by the first). To estimate the mixture expressed in this form means to find the parameters for which the observed values are most likely.

*How we fit the parameters numerically.* The probability that a single event falls within a narrow interval is equal to the density multiplied by the width of the interval. Therefore, for event $i$, the probability of falling within a narrow interval of width $\Delta x$ around the observed value $x_i$ is approximately equal to $\left(\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)\right)\Delta x$. And the probability of obtaining the whole set of observations exactly as they came out is equal to the product of the probabilities that an individual event falls into its interval exactly as observed (we consider the events independent):
$$
P=\prod_{i=1}^{n}\left[\left(\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)\right)\Delta x\right],
$$

where:

* $P$ is the probability of obtaining the whole set of observations that came out; it is called the likelihood;
* $\prod_{i=1}^{n}$ is the product over all events, from the first to the $n$th;
* $\Delta x$ is the width of the narrow interval around each observation with value $x_i$.

The better the densities $\varphi_{1,2}$ computed at given parameters agree with the distribution of $x$ that is actually observed, the greater the likelihood. Therefore, the parameters of the mixture are fitted so that $P$ is as large as possible.

However, when searching for the largest $P$, written as a product of small numbers, there is one technical problem. Since each factor is less than one, $P$ becomes a very small quantity: in the example block, with $\Delta x=0.001$, we get $5\cdot 10^{-44}$, and with a hundred events, the product goes beyond the numbers that a computer can represent and becomes zero.

Therefore, instead of the product of small values, its logarithm is taken, which transforms the product into a sum of logarithms of the factors:
$$
\ln P=\sum_{i=1}^{n}\ln\left(\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)\right)+n\ln\Delta x.
$$

The logarithm is an increasing function, so $P$ and $\ln P$ are largest for the same mixture parameters. The term $n\ln\Delta x$ does not depend on the mixture parameters, so it can be discarded: the maximum of the function with respect to the parameters will not shift.

This expression is called the log-likelihood: the sum over events of the logarithms of the density of the mixture at the observed values. It is convenient to take its average $\bar{l}$ per event:

$$
\bar{l}=\frac{1}{n}\sum_{i=1}^{n}\ln\left(\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)\right),
$$

where:

* $n$ is the number of observations;
* $x_i$ is the value of $\log_{10}\eta_i$ for event $i$.

The maximum of $\bar{l}$ is found iteratively using a numerical method called *expectation–maximization* (EM).

#### 4.1.2. Initial Parameters at the First Step of the Iteration

First, we define the initial parameters at the first step of the iteration. The values of $x$ are divided into two clusters using the $k$-means method from the scikit-learn library (version 1.10.0). The method deals with cluster centres. Let us denote the centres as $c_1$ and $c_2$.

*First centre.* $c_1$ is chosen randomly and uniformly among the values of $x$.

*Example.* Suppose there are 13 events in the training block, and all of them, except the first, have a proximity measure to the preceding events. Here are their values $x_i=\log_{10}\eta$ (the index $i$ is the number of the event):

| Event no. $i$ | Value $x_i=\log_{10}\eta$ |
|---:|---:|
| 2 | $-7.571$ |
| 3 | $-7.150$ |
| 4 | $-4.996$ |
| 5 | $-0.560$ |
| 6 | $-7.317$ |
| 7 | $-0.126$ |
| 8 | $-6.100$ |
| 9 | $-0.262$ |
| 10 | $-0.133$ |
| 11 | $0.249$ |
| 12 | $-7.966$ |
| 13 | $-0.152$ |

During a random draw, the value of event 4 was selected as the first centre ($c_1=x_4=-4.996$).

*Second centre.* $c_2$ is also chosen among the values of $x$, but not uniformly: the further the value of $x$ is from $c_1$, the higher its chance of becoming the second centre. The probability $p_i$ that the value $x_i$ will become the second centre is equal to
$$
p_i=\frac{\delta_i^{2}}{\sum_{j}\delta_j^{2}},\qquad \delta_i=\left|x_i-c_1\right|,
$$

where:

* $i$ is the number of the event with a proximity measure (in the example block, from 2 to 13);
* $\delta_i$ is the distance from the value $x_i$ to the first centre: the absolute difference $x_i-c_1$;
* $\sum_{j}$ is the sum over all such events.

*Example.* In the example table, the probability of becoming the second centre for the value furthest from the first centre, event no. 11 ($x_{11}=0.249$), is $p_{11}=0.165$, and for the closest, event no. 8 ($x_8=-6.100$), it is $p_8=0.007$.

The scikit-learn library selects the second centre $c_2$ as follows.

First, the interval of values $p$ from 0 to 1 is divided into segments: the values of $x$ are taken in chronological order, and each is assigned a segment of length equal to its probability $p_i$ from the formula above, following the previous one. The segments fill the interval completely: the sum of all segments is equal to 1, because the probabilities sum to one.

*Example.* In our 12 examples, the segments on the interval $(0,1)$ are as follows:

| Event no. $i$ | Value $x_i$ | Probability $p_i$ | Segment on the interval from 0 to 1 |
|---:|---:|---:|---|
| 2 | $-7.571$ | 0.040 | from 0.000 to 0.040 |
| 3 | $-7.150$ | 0.028 | from 0.040 to 0.067 |
| 4 | $-4.996$ | 0.000 | from 0.067 to 0.067 |
| 5 | $-0.560$ | 0.118 | from 0.067 to 0.185 |
| 6 | $-7.317$ | 0.032 | from 0.185 to 0.217 |
| 7 | $-0.126$ | 0.142 | from 0.217 to 0.359 |
| 8 | $-6.100$ | 0.007 | from 0.359 to 0.367 |
| 9 | $-0.262$ | 0.134 | from 0.367 to 0.501 |
| 10 | $-0.133$ | 0.141 | from 0.501 to 0.642 |
| 11 | $0.249$ | 0.165 | from 0.642 to 0.807 |
| 12 | $-7.966$ | 0.053 | from 0.807 to 0.860 |
| 13 | $-0.152$ | 0.140 | from 0.860 to 1.000 |

Then, the random number generator produces a decimal number $u$ uniformly distributed in the interval $p$ from 0 to 1, and the value $x_i$ on whose segment of length $p_i$ this random number has fallen is chosen: the chance of a share of length $p_i$ to be chosen in the draw is also $p_i$. This ensures a non-uniform selection of the candidate $c$ for the second centre $c_2$.

The draw is made twice, and two candidates for the second centre $c_2$ are obtained.

*Example of a draw.* Suppose the generator gave the numbers 0.413 and 0.977: the first fell into the segment of event 9 (from 0.367 to 0.501), the second into the segment of event 13 (from 0.860 to 1), and the candidates for the second centre became their values, $c = x_9=-0.262$ and $c=x_{13}=-0.152$.

For each candidate $c$ for the second centre, the sum of the squares of the distances from all values to the nearest of the two centres is calculated: the first $c_1$ and the candidate $c$:
$$
S(c)=\sum_{i}\min\left(\left(x_i-c_1\right)^{2},\,\left(x_i-c\right)^{2}\right),
$$

The second centre $c_2$ becomes the one of the two candidates $c$ whose $S(c)$ is smaller.

*Example of selecting the second centre.* The candidates are $c=-0.262$ (event 9) and $c=-0.152$ (event 13). For each candidate, $S(c)$ is calculated as follows: for each event, the smaller of the two squared distances is taken — to the first centre $c_1=-4.996$ and to the candidate — and the smaller ones are summed over all events:

| Event no. | $x_i$ | $(x_i-c_1)^2$ | $(x_i+0.262)^2$ | $(x_i+0.152)^2$ |
|---:|---:|---:|---:|---:|
| 2 | $-7.571$ | 6.631 | 53.423 | 55.049 |
| 3 | $-7.150$ | 4.638 | 47.440 | 48.973 |
| 4 | $-4.996$ | 0.000 | 22.411 | 23.469 |
| 5 | $-0.560$ | 19.677 | 0.089 | 0.167 |
| 6 | $-7.317$ | 5.389 | 49.779 | 51.349 |
| 7 | $-0.126$ | 23.718 | 0.019 | 0.001 |
| 8 | $-6.100$ | 1.220 | 34.088 | 35.389 |
| 9 | $-0.262$ | 22.411 | 0.000 | 0.012 |
| 10 | $-0.133$ | 23.648 | 0.017 | 0.000 |
| 11 | $0.249$ | 27.510 | 0.261 | 0.160 |
| 12 | $-7.966$ | 8.820 | 59.350 | 61.063 |
| 13 | $-0.152$ | 23.469 | 0.012 | 0.000 |

For events 2, 3, 4, 6, 8, and 12, the first centre is closer for both candidates: the sum of the squared distances to it is 26.70. For the remaining six values, one of the candidates is closer: the sum of the squared distances to them is 0.40 for $c=-0.262$ and 0.34 for $c=-0.152$. For these candidates, the sums $S(c)$ are:

* $S(-0.262)=26.70+0.40=27.10$ for $c=-0.262$;
* $S(-0.152)=26.70+0.34=27.04$ for $c=-0.152$,

and the second centre became the value of event 13, $c_2=-0.152$.

*Assignment and correction of centres.* Then, the method alternately performs two steps:

1. assigns each value $x$ to the nearest centre. Thus, each centre receives its own cluster of $x$ values.
2. Then it corrects each centre — moves it to the mean of the values of its cluster:

$$
c_{1,2}=\frac{1}{\left|K_{1,2}\right|}\sum_{x_i\in K_{1,2}}x_i,
$$

where:

* $K_{1,2}$ is the cluster: the values $x$ assigned to the centre $c_{1,2}$;
* $\left|K_{1,2}\right|$ is the number of examples in the cluster;
* $\sum_{x_i\in K_{1,2}}x_i$ is the sum of all values $x$ within the cluster.

These iterative steps are repeated until the cluster centres almost stop changing. After this, each value $x$ is taken to belong to its cluster with certainty, and the formulas of the maximization step (described below) with $\gamma_{i(1,2)}$ equal to 1 and 0 give the initial parameters: the weight, the mean and the variance of each cluster.

*Example in numbers.* So far, the centres have been $c_1=-4.996$ and $c_2=-0.152$. The method goes through the assignment and correction of centres several times, until the centres almost stop shifting.

First pass. Assignment step: each value is assigned to the closer of the two centres:

| Event no. | $x_i$ | Distance to $c_1=-4.996$ | Distance to $c_2=-0.152$ | Cluster |
|---:|---:|---:|---:|:---:|
| 2 | $-7.571$ | 2.575 | 7.420 | 1 |
| 3 | $-7.150$ | 2.154 | 6.998 | 1 |
| 4 | $-4.996$ | 0.000 | 4.844 | 1 |
| 5 | $-0.560$ | 4.436 | 0.409 | 2 |
| 6 | $-7.317$ | 2.321 | 7.166 | 1 |
| 7 | $-0.126$ | 4.870 | 0.026 | 2 |
| 8 | $-6.100$ | 1.104 | 5.949 | 1 |
| 9 | $-0.262$ | 4.734 | 0.110 | 2 |
| 10 | $-0.133$ | 4.863 | 0.018 | 2 |
| 11 | $0.249$ | 5.245 | 0.401 | 2 |
| 12 | $-7.966$ | 2.970 | 7.814 | 1 |
| 13 | $-0.152$ | 4.844 | 0.000 | 2 |

Correction step: the centre moves to the mean of the values of its cluster. For the first cluster (sum of values $-41.100$, six values), this gives $c_1=-6.850$, for the second (sum $-0.984$) — $c_2=-0.164$.

Second pass. Assignment step with the new centres:

| Event no. | $x_i$ | Distance to $c_1=-6.850$ | Distance to $c_2=-0.164$ | Cluster |
|---:|---:|---:|---:|:---:|
| 2 | $-7.571$ | 0.721 | 7.407 | 1 |
| 3 | $-7.150$ | 0.300 | 6.986 | 1 |
| 4 | $-4.996$ | 1.854 | 4.832 | 1 |
| 5 | $-0.560$ | 6.290 | 0.396 | 2 |
| 6 | $-7.317$ | 0.467 | 7.153 | 1 |
| 7 | $-0.126$ | 6.724 | 0.038 | 2 |
| 8 | $-6.100$ | 0.750 | 5.936 | 1 |
| 9 | $-0.262$ | 6.588 | 0.098 | 2 |
| 10 | $-0.133$ | 6.717 | 0.031 | 2 |
| 11 | $0.249$ | 7.099 | 0.413 | 2 |
| 12 | $-7.966$ | 1.116 | 7.802 | 1 |
| 13 | $-0.152$ | 6.699 | 0.012 | 2 |

Each value is still closer to its centre, so the clusters are the same. The correction step leaves the centres in place. Since the centres have not changed, the method stops.

The values are divided as follows: events 2, 3, 4, 6, 8, 12 — at centre $c_1=-6.850$, events 5, 7, 9, 10, 11, 13 — at centre $c_2=-0.164$. Initial parameters: weights of 0.5 each; means of $-6.850$ and $-0.164$; standard deviations of 1.006 and 0.238.

The first centre is selected randomly, so the whole fitting is repeated 20 times (`N_STARTS`). The random numbers are taken from a generator started with the initial value 2026 (`SEED`), so a repeated run gives the same numbers. Of the 20 results, the one with the larger $\bar{l}$ is taken. In the study catalogue, the result with one start, with five starts and with twenty starts is the same; the same result comes with four other initial values of the generator.

#### 4.1.3. Iteration Step

The iteration step consists of two stages — the expectation step and the maximization step.

*Expectation step.* Assume that we know the parameters of the mixture of lognormal distributions from the previous step (for the first step, the initial parameters are set as described above). For each value $x_i$, the probability that it belongs to the first or second component of the mixture of distributions is calculated. This is called the responsibility of the component:
$$
\gamma_{i(1,2)}=\frac{\pi_{1,2}\,\varphi_{1,2}(x_i)}{\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)},
$$

where $\gamma_{i(1,2)}$ is the responsibility of each component for the value $x_i$; the two responsibilities for one value, $\gamma_{i(1)}$ and $\gamma_{i(2)}$, sum to 1.

*Example in numbers: expectation step.* Let the values $x$ be $-8$, $-6$, $-4$, $-2$, and the parameters at the beginning of the iteration step be: $\pi_1=\pi_2=0.5$, $\mu_1=-7$, $\mu_2=-3$, $\sigma_1=\sigma_2=1$. The expectation step yields:

| Value $x_i$ | $\pi_1\varphi_1(x_i)$ | $\pi_2\varphi_2(x_i)$ | $\gamma_{i(1)}$ | $\gamma_{i(2)}$ |
|---|---:|---:|---:|---:|
| $-8$ | 0.120985 | 0.0000007 | 0.999994 | 0.000006 |
| $-6$ | 0.120985 | 0.002216 | 0.982014 | 0.017986 |
| $-4$ | 0.002216 | 0.120985 | 0.017986 | 0.982014 |
| $-2$ | 0.0000007 | 0.120985 | 0.000006 | 0.999994 |

Let us calculate the row for the value $-6$ using the formula.

* $\varphi_1(-6)$: the value is one standard deviation away from the mean of the first component: $\varphi_1(-6)=\frac{1}{1\cdot\sqrt{2\pi}}\exp\left(-\frac{(-6-(-7))^2}{2\cdot 1^2}\right)=0.3989\cdot e^{-0.5}=0.2420$.
* $\pi_1\varphi_1(-6)$: multiplying by the weight $\pi_1=0.5$ gives $0.120985$.
* $\pi_2\varphi_2(-6)$: the value is three standard deviations away from the mean of the second component: $0.3989\cdot e^{-4.5}\cdot 0.5=0.002216$.
* $\gamma_{2(1)}$: the responsibility is the proportion of the first component in the sum: $0.120985/(0.120985+0.002216)=0.982014$.
* $\gamma_{2(2)}$: the second responsibility is the complement to one: $1-0.982014=0.017986$.

*Maximization step.* The weight of a component $\pi_{1,2}$ and the responsibility $\gamma_{i(1,2)}$ answer the same question — what proportion of values belongs to the component — but in different ways. The weight is the proportion of all values at once: it is the same for any value, and before the expectation step it is the only thing known about which component a value belongs to. The responsibility is the proportion of one value $x_i$: the expectation step refines it for each value by where it lies under the domes of the components. Then the mixture parameters are recalculated as if each value $x_i$ belonged to each component only with its part — its responsibility: a value with a responsibility of 0.02 belongs to the component by 0.02. The responsibility is not substituted for the weight: the new weight of the component is the average responsibility for all values, $\pi_{1,2}=\frac{1}{n}\sum_{i=1}^{n}\gamma_{i(1,2)}$.

*Derivation of the formulas for the maximization step.* The task of the step is to find the parameters for which $\bar{l}$ is the largest. It is easy to identify such a point for the function: at this point, it no longer increases or decreases, so the derivative of $\bar{l}$ with respect to each parameter is equal to zero. The derivatives with respect to the mean, standard deviation, and weight are set to zero, and the three parameters are expressed from the three equations. Let us derive the formulas for the first component; the derivation for the second is the same, with index 2 instead of 1.

*Mean.* $\mu_1$ enters $\bar{l}$ only through $\varphi_1(x_i)$, and in the density formula $\mu_1$ enters only the exponent of $e$. The derivative of the logarithm of the density with respect to $\mu_1$ is
$$
\frac{\partial\ln\varphi_1(x_i)}{\partial\mu_1}=\frac{x_i-\mu_1}{\sigma_1^{2}}.
$$
Therefore,
$$
\frac{\partial\bar{l}}{\partial\mu_1}
=\frac{1}{n}\sum_{i=1}^{n}\frac{\pi_1\varphi_1(x_i)}{\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)}\cdot\frac{x_i-\mu_1}{\sigma_1^{2}}
=\frac{1}{n\sigma_1^{2}}\sum_{i=1}^{n}\gamma_{i(1)}\left(x_i-\mu_1\right).
$$
The fraction in the sum is the responsibility $\gamma_{i(1)}$ from the expectation step. Let the sum of the responsibilities over all values be $N_1=\sum_{i=1}^{n}\gamma_{i(1)}$ — this is the size of the first component. We set the derivative to zero: $\sum_{i=1}^{n}\gamma_{i(1)}x_i=\mu_1\sum_{i=1}^{n}\gamma_{i(1)}$, and
$$
\mu_1=\frac{1}{N_1}\sum_{i=1}^{n}\gamma_{i(1)}\,x_i.
$$

For the example numbers above, $\sum_{i=1}^{n}\gamma_{i(1)}\left(x_i-\mu_1\right)=0.999994\cdot(-1)+0.982014\cdot 1+0.017986\cdot 3+0.000006\cdot 5=0.036$ with $N_1=2$, so the mean shifts by $0.036/2=0.018$: it turns out to be $-6.982$ instead of $-7$.

*Standard deviation.* In the same way: first, the derivative of the logarithm of the density, $\frac{\partial\ln\varphi_1(x_i)}{\partial\sigma_1}=-\frac{1}{\sigma_1}+\frac{(x_i-\mu_1)^2}{\sigma_1^{3}}$, then the derivative of $\bar{l}$:
$$
\frac{\partial\bar{l}}{\partial\sigma_1}
=\frac{1}{n}\sum_{i=1}^{n}\gamma_{i(1)}\left(-\frac{1}{\sigma_1}+\frac{(x_i-\mu_1)^2}{\sigma_1^{3}}\right).
$$
We set the derivative to zero and multiply by $\sigma_1^{3}$: $-N_1\sigma_1^{2}+\sum_{i=1}^{n}\gamma_{i(1)}\left(x_i-\mu_1\right)^{2}=0$, and
$$
\sigma_1^{2}=\frac{1}{N_1}\sum_{i=1}^{n}\gamma_{i(1)}\left(x_i-\mu_1\right)^{2}.
$$

*Weight.* The weights are related by the condition $\pi_1+\pi_2=1$, so we differentiate with respect to $\pi_1$, assuming $\pi_2=1-\pi_1$:
$$
\frac{\partial\bar{l}}{\partial\pi_1}
=\frac{1}{n}\sum_{i=1}^{n}\frac{\varphi_1(x_i)-\varphi_2(x_i)}{\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)}.
$$
Let us rewrite each term in terms of the responsibilities: from the formula of the expectation step it follows that $\frac{\varphi_1(x_i)}{\pi_1\varphi_1(x_i)+\pi_2\varphi_2(x_i)}=\frac{\gamma_{i(1)}}{\pi_1}$ and similarly for the second component. Then
$$
\frac{\partial\bar{l}}{\partial\pi_1}=\frac{1}{n}\left(\frac{N_1}{\pi_1}-\frac{N_2}{\pi_2}\right).
$$
We set the derivative to zero: $N_1\pi_2=N_2\pi_1$. Together with $\pi_1+\pi_2=1$ and $N_1+N_2=n$, this gives
$$
\pi_1=\frac{N_1}{n}.
$$

This is how all three formulas of the maximization step are obtained.

$$
\begin{cases}
\pi_{1,2}=\frac{N_{1,2}}{n},\\
\mu_{1,2}=\frac{1}{N_{1,2}}\sum_{i=1}^{n}\gamma_{i(1,2)}\,x_i,\\
\sigma_{1,2}^2=\frac{1}{N_{1,2}}\sum_{i=1}^{n}\gamma_{i(1,2)}\,(x_i-\mu_{1,2})^2+10^{-6}.
\end{cases}
$$

where:

* $N_{1,2} = \sum_{i=1}^{n}\gamma_{i(1,2)}$ is the size of the first and the second component: the sum of the responsibilities, that is, how many values fall to the component if each value is counted with the part of it equal to the responsibility;
* $\pi_{1,2}$ is the new weight of the component: its size divided by the number of all values; in other words, the average responsibility for all values;
* $\mu_{1,2}$ is the new mean of the component: the weighted sum of the values divided by the size;
* $\sigma_{1,2}$ is the new standard deviation of the component; its square is the weighted average of the squared deviations from the mean.

The term $10^{-6}$ in the last formula is an addition to the variance (the `reg_covar` parameter of the library, its standard value). It prevents the variance from becoming zero if the component shrinks to one value. In the data of the catalogue, the addition does not change a single printed digit.

In these formulas, the responsibilities depend on the same parameters that we are looking for — therefore, iterations are needed: the responsibilities are taken at the current parameters (expectation step), the new parameters are found from the formulas (maximization step), the responsibilities are recalculated again — and so on until the parameters stop changing.

*Example in numbers.* The maximization step gives:

* $N_1$ and $N_2$: the sums of the responsibilities of the components are equal to $0.999994+0.982014+0.017986+0.000006=2.000000$, so the weights remain 0.5 each.
* $\mu_1=\frac{0.999994\cdot(-8)+0.982014\cdot(-6)+0.017986\cdot(-4)+0.000006\cdot(-2)}{2}=-6.982$; for the second component, $\mu_2=-3.018$.
* $\sigma_1^2=\frac{1.036327+0.946971+0.159939+0.000153}{2}+10^{-6}=1.0717$; for the second component, it is the same. The standard deviation of both components is 1.035.

The means of the components have moved slightly towards each other, and the spread has grown: the values $-6$ and $-4$ are pulled towards the other component with a weight of 0.018.

Each step does not decrease $\bar{l}$. The steps are repeated until $\bar{l}$ changes by less than $10^{-8}$ from step to step (`TOLERANCE`), but no more than 3000 times (`MAX_ITERATIONS`). In the study catalogue, 74 iterations are enough in the training block 1960–2006 and 72 in the block 1960–2012.

*Example of stopping iterations.* In the example block, the clusters stand far apart: for each value, the responsibility of its own component is 1.0000 to four digits (for event 4, the weighted densities of the components are 0.0363 and less than $10^{-8}$). Therefore, the steps of the iteration change almost nothing, and the fitting stops after two iterations with the same parameters — the initial ones.

This numerical method is already implemented in the `GaussianMixture` class of the scikit-learn library (version 1.10.0).

*About a small number of values.* With the four numbers in the example above, the `fit_mixture` function itself gives a different result than with a given start: the start is determined by $k$-means, and one component may shrink onto a single value. This does not happen in the example block, while the blocks of the study catalogue have thousands of values, and both components have a noticeable width.

## 5. Threshold Between Clusters (Function `crossing_between_domes`)

The threshold divides the events in the block into two groups: an event with $\eta<\eta_c$ is an aftershock, and an event with $\eta\ge\eta_c$ is a background event (section 2.1.3 of the protocol).

The `crossing_between_domes` function is responsible for finding the threshold. It takes as input the parameters of the mixture estimated on the training block (item 4) and returns the threshold as $\log_{10}\eta_c$ — a single number. If the mixture does not yield a threshold, the function returns `None`.

*What the function calculates.* The threshold $\eta_c$ is the value at which the weighted component densities are equal:
$$
\pi_1 f_1(\eta_c)=\pi_2 f_2(\eta_c),
$$

where:

* $\eta_c$ is the threshold: the value of the proximity measure, according to which the events in the block are divided into aftershocks and background events;
* $\pi_1$ and $f_1$ are the weight and density of the aftershock component, and $\pi_2$ and $f_2$ are the weight and density of the background component (item 4).

If the weighted densities intersect more than once, the intersection between the domes of the components is considered the threshold. If the mixture does not yield two clusters or an intersection between them, the threshold is not determined: no event is assigned to the aftershocks.

*An example of how the function calculates the threshold.* The function solves the equation exactly. Let $x=\log_{10}\eta$. By the formula of item 4, $f_{1,2}(\eta)=\varphi_{1,2}(x)/(\eta\,\ln 10)$. The factor $\eta\,\ln 10$ is the same for both parts, so the equality of the weighted densities is equivalent to the equality $\pi_1\varphi_1(x)=\pi_2\varphi_2(x)$. Let us take its logarithm.

The logarithm of the density is equal to $-\ln\sigma_{1,2}-\frac{1}{2}\ln(2\pi)-\frac{(x-\mu_{1,2})^2}{2\sigma_{1,2}^2}$; the term with $2\pi$ is the same for both parts and cancels out. After expanding the brackets, we get a quadratic equation:
$$
Ax^2+Bx+C=0
$$

with the following coefficients:

$$
A=\frac{1}{2}\left(\frac{1}{\sigma_2^2}-\frac{1}{\sigma_1^2}\right),\qquad
B=\frac{\mu_1}{\sigma_1^2}-\frac{\mu_2}{\sigma_2^2},\qquad
C=\ln\frac{\pi_1}{\pi_2}+\ln\frac{\sigma_2}{\sigma_1}+\frac{\mu_2^2}{2\sigma_2^2}-\frac{\mu_1^2}{2\sigma_1^2}.
$$

In the code, the coefficients are called `quadratic`, `linear`, and `constant`. The roots of the equation are the points where the weighted densities are equal; there are no more than two of them. There are three possible cases.

1. The standard deviations are the same (to within $10^{-12}$). Then $A=0$, the equation is linear, and there is only one root: $x=-C/B$. With equal weights, it equals half the sum of the means $(\mu_1+\mu_2)/2$.
2. The standard deviations differ, and the discriminant $D=B^2-4AC$ is negative. The weighted densities do not intersect anywhere, and the function returns `None`.
3. The standard deviations differ, and $D\ge 0$. There are two roots: $x=\dfrac{-B\pm\sqrt{D}}{2A}$.

The function takes the root that lies strictly between the means of the components $\mu_1$ and $\mu_2$: this is the intersection between the domes. If there is no such root, the function returns `None`: the mixture does not provide a threshold, and according to section 2.1.3, no event is assigned to the aftershocks.

## 6. Event Label (Function `is_main_shock`)

The function `is_main_shock` assigns the label "mainshock / aftershock". It takes as input the values $x$ of the events in the block and the threshold $x_c=\log_{10}\eta_c$ and outputs `True` (mainshock if $x_i\ge x_c$) or `False` (aftershock) for each event. The first event in the block always receives `True`; if the threshold is not defined (`None`), all events in the block receive `True`.

## 7. Diagnostic Counter of the Edge Effect (Function `edge_effect_count`)

The nearest predecessor is searched for only among the events of the block itself. Therefore, if the aftershocks at the beginning of the current block are a consequence of a shock from the previous block, then such aftershocks do not find a parent and receive the mainshock label (section 2.1.3 of the protocol). To see the scale of this edge effect, the protocol introduces a counter: the number of mainshocks in the first 90 days of the block within 100 km of a shock of the last 90 days of the previous block. The larger the counter, the more mainshocks at the beginning of the block may actually be aftershocks of the previous block.

The `edge_effect_count` function computes the diagnostic counter of the edge effect. It takes as input the mainshocks of the block, all events of the previous block — both mainshocks and aftershocks — and the first year of the block, and returns a single integer: the number of mainshocks at the beginning of the block that could potentially be aftershocks of the previous block.

*What the function calculates.* The block starts at $S$ — the spring equinox of the first year of the block; the previous block ends at the same time. The counter is equal to
$$
c=\sum_{i}\mathbf{1}\left[t_i<S+90\ \text{days}\right]\cdot\mathbf{1}\left[\min_{j:\,t_j\ge S-90\ \text{days}} r_{ij}\le 100\ \text{km}\right],
$$

where:

* $c$ is the value of the counter;
* $S$ is the start time of the block;
* $i$ is the number of the mainshock in the block, $t_i$ is its time;
* $j$ is the number of the event in the previous block, $t_j$ is its time;
* $r_{ij}$ is the distance in kilometres between shock $i$ and event $j$ (item 2);
* $\mathbf{1}[\cdot]$ is the number 1 if the condition in the brackets is met, and 0 otherwise.

The sum is taken over all mainshocks in the block. A shock increases the counter by 1 when it occurred in the first 90 days of the block and, among the events of the last 90 days of the previous block, there is one no more than 100 km away from it.

## 8. Events of the Block and Their Numbers (Functions `events_of_block`, `describe` and `main`)

The `events_of_block` function selects the events of a block. It takes as input a catalogue table with astronomical years, the first and last year of the block, and returns events with astronomical years from the first to the last year of the block. The `add_astronomical_year` function (section 2.1.1) adds the astronomical year of the event: the year is counted from the spring equinox.

The `describe` function counts the numbers of the block. It takes as input the block name, all its events, and its mainshocks, and prints four numbers:

* the number of events in the block after applying the fixed filters;
* the number of aftershocks;
* the number of mainshocks;
* the number remaining if only one mainshock is left in each grid cell and in each astronomical year.

The last number is computed by the functions of section 2.1.4 of the protocol. The grid cells have a size of 2°×2° and are counted from the point (0°, 0°); the canonical coordinates of the cell are its centre with odd coordinates (`add_cell_centers`). From several mainshocks in one cell and one year, one is left: the one with the largest magnitude; if the magnitudes are equal, the earliest one; if the magnitudes and time are equal, the one with the smallest `event_id` (`keep_one_event_per_cell_year`).

The `main` function defines the order of calculations. It does not take any arguments: it reads the catalogue, calculates the parameters and numbers for each block, and prints them. The order of calculation is described below.

## General Algorithm for Using the Formulas

1. Run as a script, the module reads the catalogue (`load_iscgem`), applies the fixed filters from section 2.1.2 (`apply_fixed_filters`), adds the astronomical years, and arranges the events in time.
2. The calculation is done twice — for two pairs of blocks. In the first pair, the training block 1960–2006 and the validation block 2007–2012 that follows it; in the second, the full training block 1960–2012 and the test block 2014–2021 that follows it. The years are taken from the `BLOCKS` constant in the `helpers/experiment.py` module.
3. For the training block of the pair, it estimates $b$ (item 1).
4. For the training block, it finds the proximity measure for each event (item 3) and takes its base-10 logarithm.
5. Based on these values, it estimates the mixture (item 4) and finds the threshold (item 5).
6. Based on the threshold, it assigns labels to the events in the training block (item 6). The values of item 4 are used again; the proximity measures are not computed a second time.
7. For the next block in the pair, it finds the proximity measure for each event using the same $b$ (item 3), assigns labels using the same threshold (item 6), and calculates the edge effect counter (item 7).
8. For both blocks, it prints the numbers from item 8.

The parameters $b$ and the threshold are estimated only from the training block. The events in the next block do not participate in any of these estimations.

## Result on the Study Catalogue

Run as a script, the module prints the numbers of each block. For version 13.0 of the ISC-GEM catalogue:

| Block | Events | Aftershocks | Mainshocks | One per cell and year | Edge effect counter |
|---|---:|---:|---:|---:|---:|
| Training block 1960–2006 | 17,409 | 4,712 | 12,697 | 9,509 | — |
| Validation block 2007–2012 | 2,499 | 920 | 1,579 | 1,171 | 12 |
| Full training block 1960–2012 | 19,908 | 5,646 | 14,262 | 10,670 | — |
| Test block 2014–2021 | 2,778 | 693 | 2,085 | 1,598 | 0 |

The training block 1960–2006 gives $b=1.0888$ and the threshold $\log_{10}\eta_c=-5.833$; they are applied to the block itself and to the validation block. The full training block 1960–2012 gives $b=1.0748$ and the threshold $-5.750$; they are applied to the block itself and to the test block.
