def nearest_neighbor(cities, dist_fn, starting_city):
    visited       = set()
    current_city  = starting_city
    total_dist    = 0

    visited.add(starting_city)
    while len(visited) != len(cities):
        best_dist     = float('inf')
        best_dist_idx = None
        for candidate_idx in range(len(cities)):
            if candidate_idx == current_city \
            or candidate_idx in visited:
                continue

            dist = dist_fn(cities[current_city], cities[candidate_idx])
            if dist < best_dist:
                best_dist     = dist
                best_dist_idx = candidate_idx

        total_dist += best_dist
        current_city = best_dist_idx
        visited.add(current_city)


    total_dist += dist_fn(cities[starting_city], cities[current_city])

    return total_dist