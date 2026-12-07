this is readme for final project for combinatorial heuristics

For now i think this is how we should collect data for this. 
## Data

We are going to use the full [January 2025 Citi Bike trip data](https://s3.amazonaws.com/tripdata/202501-citibike-tripdata.zip). We will read every CSV file in the archive. The [Citi Bike data page](https://citibikenyc.com/system-data) describes the files and their fields.

## Preparing the data

1. Keep trips that started in January 2025 and have a start-station ID and coordinates.
2. Keep stations within latitude 40.70–40.80 and longitude −74.02 to −73.93.
3. Count departures by station. Use each count as the station's demand weight and its average start coordinates as its location. Keep station IDs as strings.
4. Rank stations by departure count, breaking ties by station ID. Compare candidate sets of the top 30, 60, and 100 stations. All retained stations remain demand points.
5. Select 3 or 5 hubs. Use Haversine distance to calculate the demand-weighted average distance from each station to its nearest hub.

We will use the same prepared data for both algorithms. Trip counts are a proxy for maintenance demand, and straight-line distances do not represent actual travel time.

## Shared station data

Use `data/stations_january_2025.csv` for both algorithms. Each row is one station. `departure_count` is its demand weight, `demand_rank` is its rank by departures, and `candidate_30`, `candidate_60`, and `candidate_100` mark membership in each candidate set (1 means included). Read `station_id` as text.

The file contains 741 stations from all three January CSV files. `data/stations_january_2025_summary.json` records the source and counts. To rebuild the station file from the downloaded archive, run `python3 prepare_stations.py /path/to/202501-citibike-tripdata.zip`.

## Greedy search

Run all six cases with `python3 greedy.py`. To save the results, run `python3 greedy.py --output results/greedy_results.csv`. For one case, use `python3 greedy.py --candidates 30 --hubs 3`.

The output includes the selected station IDs, weighted average distance in kilometers, objective evaluations, and search time. The reported time excludes loading the data and building the distance matrix. Run the checks with `python3 -m unittest -v test_greedy`.

`greedy_select` accepts demand weights and a distance matrix. The script currently calculates Haversine distances itself so it can run independently; we can connect it to the shared distance calculation when that is ready.
