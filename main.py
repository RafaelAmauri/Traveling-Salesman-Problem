from src.utils import file_utils
from src.search_strategies import nearest_neighbor


# Clear the data and get the necessary properties from the problem
data    = file_utils.read_file("./att48.tsp")
dist_fn = file_utils.get_dist_fn(data)
cities  = file_utils.get_cities(data)


print(nearest_neighbor.nearest_neighbor(cities, dist_fn, 0))