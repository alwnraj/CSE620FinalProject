"""Simulated annealing for selecting maintenance hubs."""
import math
import random
from shared import objective


def annealing_select(distances, weights, hub_count, seed=0, moves=500,
                     initial_temp=0.1, final_temp=0.0001):
    # Validate the inputs before searching.
    if not weights or len(distances) != len(weights):
        raise ValueError('Invalid weights or matrix')
    if any(w < 0 or not math.isfinite(w) for w in weights) or sum(weights) <= 0:
        raise ValueError('Invalid demand weights')

    m = len(distances[0])
    if not 1 <= hub_count <= m or any(len(row) != m for row in distances):
        raise ValueError('Invalid matrix or hub count')
    if any(d < 0 or not math.isfinite(d) for row in distances for d in row):
        raise ValueError('Invalid distances')
    if moves < 1 or not 0 < final_temp <= initial_temp < math.inf:
        raise ValueError('Invalid cooling schedule')

    # Start with randomly selected, distinct hubs.
    rng = random.Random(seed)
    current = rng.sample(range(m), hub_count)
    cost = objective(distances, weights, current)
    best = current[:]
    best_cost = cost

    if hub_count == m:
        return best, best_cost, 1

    for step in range(moves):
        # Geometric cooling from initial_temp to final_temp.
        temp = initial_temp * (final_temp / initial_temp)**(step / max(1, moves - 1))

        # Replace one selected hub with an unselected candidate.
        neighbor = current[:]
        available = [j for j in range(m) if j not in current]
        replacement = rng.choice(available)
        position = rng.randrange(hub_count)
        neighbor[position] = replacement

        new_cost = objective(distances, weights, neighbor)
        delta = new_cost - cost

        # Accept improvements; sometimes accept worse solutions.
        if delta <= 0 or rng.random() < math.exp(-delta / temp):
            current = neighbor
            cost = new_cost

            if cost < best_cost:
                best = current[:]
                best_cost = cost

    # One initial evaluation and one evaluation per move.
    return best, best_cost, moves + 1
