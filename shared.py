"""Distance and objective functions used by both algorithms."""
import math


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in kilometers."""
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (math.sin((lat2 - lat1) / 2)**2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2)**2)
    return 2 * 6371.0088 * math.asin(math.sqrt(min(1, max(0, a))))


def build_distance_matrix(stations, candidates):
    """One row per demand station, one column per candidate hub."""
    return [
        [haversine_km(s['latitude'], s['longitude'],
                      c['latitude'], c['longitude']) for c in candidates]
        for s in stations
    ]


def weighted_mean(nearest, weights):
    return sum(w * d for w, d in zip(weights, nearest)) / sum(weights)


def objective(distances, weights, hubs):
    nearest = [min(row[j] for j in hubs) for row in distances]
    return weighted_mean(nearest, weights)
