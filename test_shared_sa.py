import unittest
from shared import objective
from simulated_annealing import annealing_select


class Tests(unittest.TestCase):
    def test_objective(self):
        self.assertEqual(objective([[0, 4], [4, 0]], [1, 3], [0]), 3)

    def test_sa(self):
        distances = [[0, 4, 8], [4, 0, 3], [8, 3, 0]]
        weights = [2, 3, 5]
        result = annealing_select(distances, weights, 2, seed=3, moves=100)
        hubs, cost, evaluations = result

        self.assertEqual(len(set(hubs)), 2)
        self.assertAlmostEqual(cost, objective(distances, weights, hubs))
        self.assertEqual(evaluations, 101)
        self.assertEqual(result, annealing_select(distances, weights, 2, seed=3, moves=100))

        # Compare against every possible pair in this tiny test problem.
        exact = min(objective(distances, weights, [i, j])
                    for i in range(3) for j in range(i + 1, 3))
        self.assertAlmostEqual(cost, exact)


if __name__ == '__main__':
    unittest.main()
