"""Greedy selection of bike-share maintenance hubs.

The selection function accepts a distance matrix so it can be used with the
team's shared distance code. The CLI includes a Haversine implementation for
running independently until that shared code is available.
"""
import argparse
import csv
import math
import time
from pathlib import Path

EARTH_RADIUS_KM = 6371.0088
DEFAULT_DATA = Path(__file__).resolve().parent / 'data' / 'stations_january_2025.csv'


def haversine_km(lat1, lon1, lat2, lon2):
    """Return great-circle distance in kilometers for two latitude/longitude pairs."""
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def greedy_select(distances, weights, hub_count):
    """Select hubs by greedy addition.

    distances[i][j] is the distance from demand station i to candidate j;
    weights[i] is the demand at station i. Candidate order breaks exact ties.
    Return selected candidate indices, weighted mean distance in km, and the
    number of candidate-set objective evaluations.
    """
    if not weights or len(distances) != len(weights):
        raise ValueError('Distances must contain one row per demand weight.')
    candidate_count = len(distances[0])
    if not 1 <= hub_count <= candidate_count:
        raise ValueError('Hub count must be between 1 and the candidate count.')
    if any(len(row) != candidate_count for row in distances):
        raise ValueError('All distance rows must have the same number of candidates.')
    if any(not math.isfinite(w) or w < 0 for w in weights) or sum(weights) <= 0:
        raise ValueError('Weights must be finite, nonnegative, and have a positive sum.')
    if any(not math.isfinite(d) or d < 0 for row in distances for d in row):
        raise ValueError('Distances must be finite and nonnegative.')

    chosen = []
    nearest = [math.inf] * len(weights)
    total_weight = sum(weights)
    evaluations = 0
    for _ in range(hub_count):
        best_index = None
        best_cost = math.inf
        for j in range(candidate_count):
            if j in chosen:
                continue
            weighted_sum = sum(w * min(nearest[i], row[j])
                               for i, (w, row) in enumerate(zip(weights, distances)))
            cost = weighted_sum / total_weight
            evaluations += 1
            if cost < best_cost:
                best_index, best_cost = j, cost
        chosen.append(best_index)
        nearest = [min(nearest[i], row[best_index]) for i, row in enumerate(distances)]
    return chosen, best_cost, evaluations


def load_stations(path):
    with Path(path).open(newline='', encoding='utf-8') as f:
        stations = list(csv.DictReader(f))
    if not stations:
        raise ValueError('The station file is empty.')
    for s in stations:
        s['latitude'] = float(s['latitude'])
        s['longitude'] = float(s['longitude'])
        s['departure_count'] = int(s['departure_count'])
        s['demand_rank'] = int(s['demand_rank'])
    stations.sort(key=lambda s: s['demand_rank'])
    return stations


def run_case(stations, candidate_count, hub_count):
    candidates = stations[:candidate_count]
    if len(candidates) != candidate_count:
        raise ValueError('The station file has fewer candidates than requested.')
    weights = [station['departure_count'] for station in stations]
    distances = [[haversine_km(s['latitude'], s['longitude'], c['latitude'], c['longitude'])
                  for c in candidates] for s in stations]
    start = time.perf_counter()
    indices, cost, evaluations = greedy_select(distances, weights, hub_count)
    elapsed = time.perf_counter() - start
    hubs = [candidates[i] for i in indices]
    return {'candidates': candidate_count, 'hubs': hub_count,
            'weighted_distance_km': cost, 'evaluations': evaluations,
            'search_seconds': elapsed, 'hub_ids': ';'.join(h['station_id'] for h in hubs),
            'hub_names': ';'.join(h['station_name'] for h in hubs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DEFAULT_DATA)
    parser.add_argument('--candidates', type=int, choices=(30, 60, 100))
    parser.add_argument('--hubs', type=int, choices=(3, 5))
    parser.add_argument('--output', type=Path, help='Optional CSV output path')
    args = parser.parse_args()
    stations = load_stations(args.data)
    counts = (args.candidates,) if args.candidates else (30, 60, 100)
    hub_counts = (args.hubs,) if args.hubs else (3, 5)
    results = [run_case(stations, m, p) for m in counts for p in hub_counts]
    for r in results:
        print(f"{r['candidates']} candidates, {r['hubs']} hubs: "
              f"{r['weighted_distance_km']:.6f} km; hubs {r['hub_ids']}; "
              f"{r['evaluations']} evaluations; {r['search_seconds']:.4f} s")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print(f'Saved {args.output}')


if __name__ == '__main__':
    main()
