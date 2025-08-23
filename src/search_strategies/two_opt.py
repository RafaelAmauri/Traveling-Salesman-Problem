def two_opt(coords_cities, route, dist_fn):
    """
    Implementation based on https://en.wikipedia.org/wiki/2-opt
    """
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

                # Get the coords for all 4 cities
                coords_city1 = coords_cities[idx_city1]
                coords_city2 = coords_cities[idx_city2]
                coords_city3 = coords_cities[idx_city3]
                coords_city4 = coords_cities[idx_city4]

                # The original distance
                orig_dist = dist_fn(coords_city1, coords_city2) + \
                            dist_fn(coords_city3, coords_city4)
                
                # The alternative, proposed distance
                alt_dist  = dist_fn(coords_city1, coords_city3) + \
                            dist_fn(coords_city2, coords_city4)
                
                # If the alternative is better, invert the middle
                # segment. If the original route is, for example:
                # [0, 1, 2, 3, 4, 5, 6] 
                # and two-opt proposes to switch (0, 1) + (5, 6) with (0, 5) + (1, 6),
                # then we could just revert the middle part.
                # This way the new order is:
                # [0, 5, 4, 3, 2, 1, 6]
                # This way, we perform two-opt's suggestion and the middle segment 
                # maintains the original connections (5 connected to 4, and 2 connected to 1).
                # If we didn't inverse the middle segment and just performed the 
                # switch, we would end up with:
                # [0, 5, 2, 3, 4, 1, 6]
                # which isn't right because 5 isn't supposed to connect to 2 and 4 isn't supposed to
                # connect to 1.
                if alt_dist < orig_dist:
                    is_improved = True

                    inverted_segment = route[i : j]
                    inverted_segment.reverse()
                    route[i : j] = inverted_segment

                    break
                
            if is_improved:
                break
        
    return route