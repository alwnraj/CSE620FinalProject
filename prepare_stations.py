"""Prepare January 2025 station demand from the full Citi Bike archive.

Usage: python3 prepare_stations.py /path/to/202501-citibike-tripdata.zip
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

SOURCE = 'https://s3.amazonaws.com/tripdata/202501-citibike-tripdata.zip'
OUTPUT = Path(__file__).resolve().parent / 'data'
FIELDS = ['started_at', 'start_station_id', 'start_station_name', 'start_lat', 'start_lng']


def prepare(archive_path):
    totals = {}
    file_stats = []
    with zipfile.ZipFile(archive_path) as archive:
        members = sorted(name for name in archive.namelist() if name.lower().endswith('.csv') and not name.startswith('__MACOSX/'))
        if not members:
            raise ValueError('The archive does not contain CSV files.')
        for member in members:
            rows = eligible = 0
            print(f'Reading {member}', flush=True)
            with archive.open(member) as source:
                chunks = pd.read_csv(source, usecols=FIELDS, dtype={'started_at': 'string', 'start_station_id': 'string', 'start_station_name': 'string'}, chunksize=200_000)
                for chunk in chunks:
                    rows += len(chunk)
                    chunk['start_lat'] = pd.to_numeric(chunk['start_lat'], errors='coerce')
                    chunk['start_lng'] = pd.to_numeric(chunk['start_lng'], errors='coerce')
                    mask = chunk['started_at'].str.startswith('2025-01', na=False) & chunk['start_station_id'].notna()
                    mask &= chunk['start_lat'].between(40.70, 40.80) & chunk['start_lng'].between(-74.02, -73.93)
                    filtered = chunk.loc[mask]
                    eligible += len(filtered)
                    grouped = filtered.groupby('start_station_id', sort=False).agg(
                        trips=('start_lat', 'size'), latitude_sum=('start_lat', 'sum'),
                        longitude_sum=('start_lng', 'sum'), name=('start_station_name', 'first'))
                    for station_id, row in grouped.iterrows():
                        previous = totals.setdefault(str(station_id), [0, 0.0, 0.0, None])
                        previous[0] += int(row['trips'])
                        previous[1] += float(row['latitude_sum'])
                        previous[2] += float(row['longitude_sum'])
                        if previous[3] is None and pd.notna(row['name']):
                            previous[3] = str(row['name'])
            file_stats.append({'file': member, 'rows_read': rows, 'eligible_departures': eligible})
    stations = []
    for station_id, (count, lat_sum, lon_sum, name) in totals.items():
        stations.append({'station_id': station_id, 'station_name': name or '', 'latitude': lat_sum/count,
                         'longitude': lon_sum/count, 'departure_count': count})
    stations.sort(key=lambda row: (-row['departure_count'], row['station_id']))
    if len(stations) < 100:
        raise ValueError(f'Expected at least 100 eligible stations; found {len(stations)}.')
    for rank, station in enumerate(stations, 1):
        station['demand_rank'] = rank
        for n in (30, 60, 100):
            station[f'candidate_{n}'] = int(rank <= n)
    OUTPUT.mkdir(exist_ok=True)
    csv_path = OUTPUT / 'stations_january_2025.csv'
    pd.DataFrame(stations).to_csv(csv_path, index=False, float_format='%.10f')
    digest = hashlib.sha256()
    with open(archive_path, 'rb') as raw:
        for block in iter(lambda: raw.read(1024 * 1024), b''):
            digest.update(block)
    summary = {'source': SOURCE, 'archive_sha256': digest.hexdigest(), 'files': file_stats,
               'rows_read': sum(s['rows_read'] for s in file_stats),
               'eligible_departures': sum(s['eligible_departures'] for s in file_stats),
               'station_count': len(stations), 'station_name_rule': 'first non-missing name in sorted file order',
               'filters': 'January 2025 starts, nonmissing station ID, latitude 40.70–40.80, longitude -74.02–-73.93',
               'ranking': 'departure count descending, station ID ascending',
               'candidate_counts': [30, 60, 100], 'coordinate_rule': 'mean of retained trip start coordinates per station'}
    (OUTPUT / 'stations_january_2025_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2), flush=True)
    print(f'Saved {csv_path}', flush=True)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 prepare_stations.py /path/to/202501-citibike-tripdata.zip')
    prepare(Path(sys.argv[1]))
