"""Reading of the ISC-GEM catalog file."""

from pathlib import Path

import pandas as pd


def load_iscgem(path: Path) -> pd.DataFrame:
    """Reads the catalog and keeps the six columns the study works with.

    The catalog file has no header row of its own: it starts with
    comment lines, and the names of the columns stand in the last of them.
    The returned table keeps the rows of the file in their order and has
    the columns event_id, time (Universal Time, without time zone),
    latitude, longitude, depth_km and magnitude.
    """
    with open(path, encoding='utf-8') as file:
        comment_lines = 0
        last_comment_line = ''
        for line in file:
            if not line.startswith('#'):
                break
            comment_lines += 1
            last_comment_line = line

    column_names = [name.strip() for name in last_comment_line[1:].split(',')]
    # Names of the columns read, in the order of the file, and the names
    # they get here.
    used_columns = {
        'eventid': 'event_id',
        'date': 'time',
        'lat': 'latitude',
        'lon': 'longitude',
        'depth': 'depth_km',
        'mw': 'magnitude',
    }
    positions = {column_names.index(name): name for name in used_columns}
    table = pd.read_csv(
        path,
        skiprows=comment_lines,
        header=None,
        usecols=sorted(positions),
        skipinitialspace=True,
    )
    table.columns = [positions[position] for position in sorted(positions)]
    events = table.loc[:, list(used_columns)].rename(columns=used_columns)
    events['time'] = pd.to_datetime(events['time'])
    events['event_id'] = events['event_id'].astype('int64')
    return events
