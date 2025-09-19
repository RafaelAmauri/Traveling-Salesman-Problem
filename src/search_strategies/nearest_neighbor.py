import numpy as np

def nearest_neighbor(dist_matrix, starting_city):
    visited       = set()
    current_city  = starting_city
    route         = [starting_city]
    n_cities      = len(dist_matrix[0])

    visited.add(starting_city)
    while len(visited) != n_cities:
        best_dist     = float('inf')
        idx_best_city = None

        for candidate_idx in range(n_cities):
            if candidate_idx == current_city \
            or candidate_idx in visited:
                continue
            

            dist = dist_matrix[current_city][candidate_idx]
            
            if dist < best_dist:
                best_dist     = dist
                idx_best_city = candidate_idx

        route.append(idx_best_city)

        current_city = idx_best_city
        visited.add(current_city)

    route.append(starting_city)

    return route