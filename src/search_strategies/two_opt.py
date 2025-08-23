def two_opt(coords_cities, route, dist_fn):
    n_cities    = len(route)

    is_improved = True
    while is_improved:
        is_improved = False
        
        for i in range(1, n_cities):
            idx_city1 = route[i-1]
            idx_city2 = route[i]
            
            for j in range(i+1, n_cities):
                
                idx_city3 = route[j-1]
                idx_city4 = route[j]

                coords_city1 = coords_cities[idx_city1]
                coords_city2 = coords_cities[idx_city2]
                coords_city3 = coords_cities[idx_city3]
                coords_city4 = coords_cities[idx_city4]

                
                orig_dist = dist_fn(coords_city1, coords_city2) + \
                            dist_fn(coords_city3, coords_city4)
                
                
                alt_dist  = dist_fn(coords_city1, coords_city3) + \
                            dist_fn(coords_city2, coords_city4)
                

                if alt_dist < orig_dist:
                    is_improved = True

                    inverted_segment = route[i : j]
                    inverted_segment.reverse()
                    route[i : j] = inverted_segment

                    break
                
            if is_improved:
                break
        
    return route