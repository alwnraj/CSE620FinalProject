import math
import unittest

from greedy import greedy_select, haversine_km, load_stations, run_case, DEFAULT_DATA


class GreedyTests(unittest.TestCase):
    def test_distance_basics(self):
        self.assertEqual(haversine_km(40.7, -74, 40.7, -74), 0)
        self.assertAlmostEqual(haversine_km(0, 0, 0, 1), 111.195, places=2)
        self.assertAlmostEqual(haversine_km(40.7, -74, 40.8, -73.9),
                               haversine_km(40.8, -73.9, 40.7, -74))

    def test_greedy_matches_independent_step_evaluations(self):
        distances = [[0, 4, 8, 9], [4, 0, 3, 8], [8, 3, 0, 1]]
        weights = [2, 3, 5]
        chosen, cost, evaluations = greedy_select(distances, weights, 3)
        selected = []
        def objective(indices):
            return sum(w * min(row[j] for j in indices)
                       for w, row in zip(weights, distances)) / sum(weights)
        for got in chosen:
            expected = min((objective(selected + [j]), j)
                           for j in range(4) if j not in selected)[1]
            self.assertEqual(got, expected)
            selected.append(got)
        self.assertAlmostEqual(cost, objective(chosen))
        self.assertEqual(evaluations, 4 + 3 + 2)
        self.assertEqual(len(set(chosen)), 3)

    def test_one_hub_matches_exhaustive_optimum(self):
        distances = [[1, 4, 2], [3, 1, 5], [2, 3, 1]]
        weights = [3, 2, 1]
        chosen, cost, _ = greedy_select(distances, weights, 1)
        exact = min((sum(w * row[j] for w, row in zip(weights, distances)) / sum(weights), j)
                    for j in range(3))
        self.assertEqual(chosen, [exact[1]])
        self.assertAlmostEqual(cost, exact[0])

    def test_invalid_inputs(self):
        for distances, weights, p in [([[1]], [0], 1), ([[1]], [-1], 1),
                                       ([[1]], [1], 2), ([[math.nan]], [1], 1),
                                       ([[1], [1, 2]], [1, 1], 1)]:
            with self.assertRaises(ValueError):
                greedy_select(distances, weights, p)

    def test_real_data_result_is_feasible(self):
        stations = load_stations(DEFAULT_DATA)
        result = run_case(stations, 30, 3)
        ids = result['hub_ids'].split(';')
        self.assertEqual(len(set(ids)), 3)
        self.assertTrue(set(ids).issubset({s['station_id'] for s in stations[:30]}))
        self.assertGreater(result['weighted_distance_km'], 0)
        self.assertEqual(result['evaluations'], 30 + 29 + 28)


if __name__ == '__main__':
    unittest.main()
