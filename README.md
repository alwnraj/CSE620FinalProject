# CSE620 Final Project: Bike-Share Maintenance Hub Optimization 
## Data

We use the full [January 2025 Citi Bike trip data](https://s3.amazonaws.com/tripdata/202501-citibike-tripdata.zip). The preparation script reads every CSV file in the archive. The [Citi Bike data page](https://citibikenyc.com/system-data) describes the files and their fields.

## Preparing the data

1. Keep trips that started in January 2025 and have a start-station ID and coordinates.
2. Keep stations within latitude 40.70–40.80 and longitude −74.02 to −73.93.
3. Count departures by station. Use each count as the station's demand weight and its average start coordinates as its location. Keep station IDs as strings.
4. Rank stations by departure count, breaking ties by station ID. Compare candidate sets of the top 30, 60, and 100 stations. All retained stations remain demand points.
5. Select 3 or 5 hubs. Use Haversine distance to calculate the demand-weighted average distance from each station to its nearest hub.

Both algorithms use the same prepared data for both algorithms. Trip counts are a proxy for maintenance demand, and straight-line distances do not represent actual travel time.

## Shared station data

Use `data/stations_january_2025.csv` for both algorithms. Each row is one station. `departure_count` is its demand weight, `demand_rank` is its rank by departures, and `candidate_30`, `candidate_60`, and `candidate_100` mark membership in each candidate set (1 means included). Read `station_id` as text.

The file contains 741 stations from all three January CSV files. `data/stations_january_2025_summary.json` records the source and counts. To rebuild the station file from the downloaded archive, run `python3 prepare_stations.py /path/to/202501-citibike-tripdata.zip`.

## Greedy search

Run all six cases with `python3 greedy.py`. To save the results, run `python3 greedy.py --output results/greedy_results.csv`. For one case, use `python3 greedy.py --candidates 30 --hubs 3`.

The output includes the selected station IDs, weighted average distance in kilometers, objective evaluations, and search time. The reported time excludes loading the data and building the distance matrix. Run the checks with `python3 -m unittest -v test_greedy`.

`greedy_select` accepts demand weights and a distance matrix. The script imports the common Haversine distance, distance matrix, and weighted mean functions from `shared.py`.


## Shared calculations and simulated annealing

Python 3, standard library only for search. Keep the existing data directory and prepare_stations.py.

Run `python -m unittest -v test_greedy test_shared_sa` then `python run_experiments.py` from the repository root. The updated greedy.py retains its original CLI and uses shared.py. The original greedy_results.csv is preserved. The comparison runner reruns greedy on the same machine as SA.

SA uses random distinct hubs, one selected/unselected swap per move, 500 moves, seeds 0–9 per case, geometric cooling from 0.1 to 0.0001 km, and best-so-far retention. One initial evaluation plus 500 proposals gives 501 evaluations. All 741 demand stations are retained. Candidate sets and hub counts match the original README. Timing includes validation and search, excludes matrix construction and final independent objective check. The CSV files contain individual runs and summary statistics (sample SD). Lower distance is better; positive improvement means SA mean is lower than greedy. The PNG compares means with sample SD error bars. Runtime varies by machine. Evaluation counts are not matched and greedy evaluates partial sets, so do not interpret this as an equal-budget comparison or proof of optimality.

## Repository outputs

- `results/greedy_results.csv`: original greedy baseline.
- `results/comparison_runs.csv`: individual greedy and SA runs.
- `results/comparison_summary.csv`: aggregate comparison.
- `results/comparison_distance.png`: saved comparison plot (the experiment runner regenerates CSVs, not the plot).
- `results/analysis_notes.md`: interpretation of the experiments.
