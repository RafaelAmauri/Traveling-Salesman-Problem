from src.utils import file_utils, route_utils
from src.search_strategies import nearest_neighbor, two_opt

import numpy as np

# Clear the data and get the necessary properties from the problem
data          = file_utils.read_file("./att48.tsp")
dist_fn       = file_utils.get_dist_fn(data)
coords_cities = file_utils.get_coords_cities(data)

route = nearest_neighbor.nearest_neighbor(coords_cities, 0, dist_fn)
print(route_utils.calculate_route_cost(coords_cities, route, dist_fn))
route_utils.show_route(coords_cities, route, "Route: Nearest Neighbor")


route = two_opt.two_opt(coords_cities, route, dist_fn)
print(route_utils.calculate_route_cost(coords_cities, route, dist_fn))
route_utils.show_route(coords_cities, route, "Route: Two-Opt")