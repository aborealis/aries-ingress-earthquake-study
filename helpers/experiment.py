"""What every stage of the experiment shares: the catalog file and the
blocks of years (article, section 2.2.2)."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CATALOG = PROJECT_ROOT / 'data' / 'raw' / 'isc-gem-cat.csv'

BLOCKS: tuple[tuple[str, int, int], ...] = (
    ('training block', 1960, 2006),
    ('validation block', 2007, 2012),
    ('full training block', 1960, 2012),
    ('test block', 2014, 2021),
)
