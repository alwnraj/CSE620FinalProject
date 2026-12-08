"""Run greedy and simulated annealing on the same six problem instances."""
import csv
import statistics
import time
from pathlib import Path
from greedy import load_stations, DEFAULT_DATA, greedy_select
from shared import build_distance_matrix, objective
from simulated_annealing import annealing_select


def save(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    stations = load_stations(DEFAULT_DATA)
    weights = [s['departure_count'] for s in stations]
    output = Path(__file__).resolve().parent / 'results'
    output.mkdir(exist_ok=True)
    rows = []
    summary = []

    for m in (30, 60, 100):
        candidates = stations[:m]
        distances = build_distance_matrix(stations, candidates)

        for p in (3, 5):
            case = []
            # One deterministic greedy run and ten independent SA runs.
            for method, seed in [('greedy', 0)] + [('sa', s) for s in range(10)]:
                start = time.perf_counter()
                if method == 'greedy':
                    hubs, cost, evaluations = greedy_select(distances, weights, p)
                else:
                    hubs, cost, evaluations = annealing_select(distances, weights, p, seed)
                elapsed = time.perf_counter() - start

                # Check the returned solution outside the timed search.
                assert len(set(hubs)) == p
                assert abs(cost - objective(distances, weights, hubs)) < 1e-10
                case.append(dict(
                    candidates=m, hubs=p, method=method, seed=seed,
                    weighted_distance_km=cost, evaluations=evaluations,
                    search_seconds=elapsed,
                    hub_ids=';'.join(candidates[j]['station_id'] for j in hubs)
                ))

            rows.extend(case)
            greedy = case[0]
            sa_runs = case[1:]
            costs = [r['weighted_distance_km'] for r in sa_runs]
            mean_cost = statistics.mean(costs)
            greedy_cost = greedy['weighted_distance_km']
            summary.append(dict(
                candidates=m, hubs=p, greedy_km=greedy_cost,
                sa_mean_km=mean_cost, sa_best_km=min(costs),
                sa_sd_km=statistics.stdev(costs),
                improvement_pct=100 * (greedy_cost - mean_cost) / greedy_cost,
                greedy_seconds=greedy['search_seconds'],
                sa_mean_seconds=statistics.mean(r['search_seconds'] for r in sa_runs),
                greedy_evaluations=greedy['evaluations'],
                sa_evaluations=sa_runs[0]['evaluations']
            ))

    save(output / 'comparison_runs.csv', rows)
    save(output / 'comparison_summary.csv', summary)


if __name__ == '__main__':
    main()
