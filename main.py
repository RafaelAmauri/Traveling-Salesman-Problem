import os

from src.utils import file_utils, route_utils
from src.search_strategies import nearest_neighbor, two_opt


heuristic = int(input("#####\n#  Bem-Vindo!!\n#####\n\nSelecione a heurística que deseja usar:\n1 - Nearest Neighbor\n2 - Two-Opt\n\n"))
if heuristic <= 0  or heuristic >= 3:
    raise Exception(f"{heuristic} não é uma opção válida! Saindo do programa...\n")


for fileName in sorted(os.listdir("./data")):
    dataPath = os.path.join("./data", fileName)
    print(f"Result for file {dataPath}:")
    data          = file_utils.read_file(dataPath)
    dist_fn       = file_utils.get_dist_fn(data)
    coords_cities = file_utils.get_coords_cities(data)

    if heuristic == 1:
        route = nearest_neighbor.nearest_neighbor(coords_cities, 0, dist_fn)
        print(route_utils.calculate_route_cost(coords_cities, route, dist_fn))
        #route_utils.show_route(coords_cities, route, "Route: Nearest Neighbor")


    elif heuristic == 2:
        route = nearest_neighbor.nearest_neighbor(coords_cities, 0, dist_fn)
        route = two_opt.two_opt(coords_cities, route, dist_fn)
        print(route_utils.calculate_route_cost(coords_cities, route, dist_fn))
        #route_utils.show_route(coords_cities, route, "Route: Two-Opt")