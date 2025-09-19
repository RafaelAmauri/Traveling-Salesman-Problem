import os

from src.utils import file_utils, route_utils
from src.search_strategies import nearest_neighbor, two_opt, genetic_algorithm


print("┍━━━━━━━━━━━━━━━┑\n│               │\n│  Bem-Vindo!!  │\n│               │\n┕━━━━━━━━━━━━━━━┙\n")


heuristic = 3#int(input("Selecione a heurística que deseja usar:\n1 - Nearest Neighbor\n2 - Two-Opt\n\n3 - Algoritmo Genético\n\n"))
if heuristic <= 0  or heuristic >= 4:
    raise Exception(f"{heuristic} não é uma opção válida! Saindo do programa...\n")


for fileName in sorted(os.listdir("./data")):
    dataPath = os.path.join("./data", fileName)
    data          = file_utils.read_file(dataPath)
    dist_fn       = file_utils.get_dist_fn(data)
    coords_cities = file_utils.get_coords_cities(data)

    if heuristic == 1:
        # Finds the best starting city
        best_route = None
        best_route_cost = float('inf')
        for starting_city in range(len(coords_cities)):
            route = nearest_neighbor.nearest_neighbor(coords_cities, starting_city, dist_fn)
            cost  = route_utils.calculate_route_cost(coords_cities, route, dist_fn)

            if cost < best_route_cost:
                best_route = route
                best_route_cost = cost
        
        print(f"Distância total para o arquivo {dataPath}: {best_route_cost}")
        route_utils.show_route(coords_cities, best_route, f"Nearest Neighbor: {dataPath}")


    elif heuristic == 2:
        # Finds the best starting city
        best_route = None
        best_route_cost = float('inf')
        for starting_city in range(len(coords_cities)):
            route = nearest_neighbor.nearest_neighbor(coords_cities, starting_city, dist_fn)
            cost  = route_utils.calculate_route_cost(coords_cities, route, dist_fn)

            if cost < best_route_cost:
                best_route = route
                best_route_cost = cost
        

        best_route = two_opt.two_opt(coords_cities, best_route, dist_fn)
        best_route_cost = route_utils.calculate_route_cost(coords_cities, best_route, dist_fn)

        print(f"Distância total para o arquivo {dataPath}: {best_route}")
        route_utils.show_route(coords_cities, best_route, f"Two-Opt: {dataPath}")


    elif heuristic == 3:
        population_size = 500
        tolerance       = 500
        elite_size      = 250
        tourney_size    = 15
        mutation_rate   = 0.03

        tsp_environment = genetic_algorithm.Environment(population_size, 
                                                        tolerance,
                                                        elite_size,
                                                        mutation_rate,
                                                        tourney_size,
                                                        coords_cities,
                                                        dist_fn
                                                        )
        
        best_route      = tsp_environment.solve()
        best_route_cost = route_utils.calculate_route_cost(coords_cities, best_route, dist_fn)
        
        print(f"Distância total para o arquivo {dataPath}: {best_route_cost}")
        #route_utils.show_route(coords_cities, best_route, f"Genetic Algorithm: {dataPath}")
    

    #raise Exception