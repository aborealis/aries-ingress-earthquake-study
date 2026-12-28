"""The spread of the AUC on the test block for the expected number of pairs.

If the examples were independent, the AUC measured in one experiment would
deviate from its true value with the standard error
SE = sqrt((2N + 1) / (12N^2)), where N is the number of pairs (article
5.2.1). The measured AUC is taken as normally distributed around its true
value with this error. Two quantities follow:

- the chance ceiling, one half plus 1.96 standard errors: the AUC that
  chance alone exceeds in 2.5 % of the experiments when there is no
  relationship;
- for a true AUC, the share of the experiments in which the measured AUC
  exceeds the threshold 0.55: the power of one experiment. The full decision
  rule asks also for p < 0.025, which adds nothing while the permutation test
  rejects from an AUC below the threshold (article 5.2.1).

The script prints both for the number of pairs expected in the test block
(EXPECTED_PAIRS: about 1,000 by the rule of chains, article 2.2.7) and for
its upper bound (UPPER_BOUND: one pair for every event of the test block
after the fixed filters and the deduplication, article 5.2.1), then the
table of the shares for the expected number. The table and the figures of
article 5.2.1 are built from this output.

Usage: python planning/auc_spread.py

The numbers of pairs, the threshold and the true AUCs of the table are the
constants of the script.
"""

from math import sqrt
from statistics import NormalDist

EXPECTED_PAIRS = 1000
UPPER_BOUND = 1666
THRESHOLD = 0.55
TRUE_AUCS = (0.53, 0.54, 0.55, 0.56, 0.57, 0.58, 0.60)
TAIL = 0.025


def standard_error(pairs: int) -> float:
    """The standard error of the AUC measured on the given number of pairs.

    For example, one pair gives 0.5 and 1,000 pairs give 0.0129.
    """
    return sqrt((2 * pairs + 1) / (12 * pairs ** 2))


def share_above(true_auc: float, line: float, pairs: int) -> float:
    """The share of the experiments in which the measured AUC is above the line
    when the true AUC is the given one.

    The measured AUC is taken as normally distributed around its true value
    with the standard error of the given number of pairs.

    For example, with 1,000 pairs a true AUC of 0.58 gives the AUC above 0.55
    in 0.990 of the experiments, and a true AUC of 0.55, the line itself, in
    one half of them.
    """
    deviation = (true_auc - line) / standard_error(pairs)
    return NormalDist().cdf(deviation)


def chance_ceiling(pairs: int) -> float:
    """The AUC that chance alone exceeds in TAIL of the experiments when the
    true AUC is one half: one half plus 1.96 standard errors.

    For example, 1,000 pairs give 0.525.
    """
    quantile = NormalDist().inv_cdf(1 - TAIL)
    return 0.5 + quantile * standard_error(pairs)


def main() -> None:
    print('Pairs  Standard error  Chance ceiling  '
          'Margin of the threshold over it')
    for pairs in (EXPECTED_PAIRS, UPPER_BOUND):
        ceiling = chance_ceiling(pairs)
        print(f'{pairs:<6} {standard_error(pairs):.4f}          {ceiling:.3f}'
              f'           {THRESHOLD - ceiling:.3f}')

    print()
    print('Share of the experiments in which the measured AUC exceeds '
          f'{THRESHOLD}, with {EXPECTED_PAIRS} pairs:')
    for true_auc in TRUE_AUCS:
        share = share_above(true_auc, THRESHOLD, EXPECTED_PAIRS)
        print(f'  true AUC {true_auc:.2f}: {share:.2%}')


if __name__ == '__main__':
    main()
