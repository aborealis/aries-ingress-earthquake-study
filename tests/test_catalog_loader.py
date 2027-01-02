"""Tests of catalog_data.raw_data.catalog_loader."""

from pathlib import Path

from catalog_data.raw_data.catalog_loader import load_iscgem

CATALOG_LINES = [
    '# ISC-GEM Global Instrumental Earthquake Catalogue',
    '# Version 13.0',
    '#         date          ,    lat   ,    lon   ,  depth ,   mw  ,   q , eventid',
    '2019-01-20 03:00:00.00 ,   10.0  ,   20.0  ,   10.0 ,  5.5  ,   A ,  101',
    '2019-05-20 04:00:00.00 ,   11.0  ,   21.0  ,   12.0 ,  6.0  ,   A ,  102',
]


def test_catalog_is_read_by_the_names_of_its_last_comment_line(
    tmp_path: Path,
) -> None:
    path = tmp_path / 'isc-gem-cat.csv'
    path.write_text('\n'.join(CATALOG_LINES), encoding='utf-8')

    events = load_iscgem(path)

    assert list(events.columns) == [
        'event_id', 'time', 'latitude', 'longitude', 'depth_km', 'magnitude',
    ]
    assert events['event_id'].tolist() == [101, 102]
    assert str(events['time'].iloc[0]) == '2019-01-20 03:00:00'
    assert events['magnitude'].tolist() == [5.5, 6.0]
