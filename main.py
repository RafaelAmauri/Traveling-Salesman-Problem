import os
import numpy as np

from src.utils import file_utils, route_utils
from src.search_strategies import nearest_neighbor, two_opt, genetic_algorithm


print("┍━━━━━━━━━━━━━━━┑\n│               │\n│  Bem-Vindo!!  │\n│               │\n┕━━━━━━━━━━━━━━━┙\n")


heuristic = int(input("Selecione a estratégia que deseja usar:\n\n1 - Nearest Neighbor\n2 - Two-Opt\n3 - Algoritmo Genético\n\n"))
if heuristic <= 0  or heuristic >= 4:
    raise Exception(f"{heuristic} não é uma opção válida! Saindo do programa...\n")


for fileName in sorted(os.listdir("./data")):
    dataPath      = os.path.join("./data", fileName)
    data          = file_utils.read_file(dataPath)
    dist_fn       = file_utils.get_dist_fn(data)
    coords_cities = file_utils.get_coords_cities(data)

    dist_matrix = route_utils.precalculate_dist_matrix(coords_cities, dist_fn)

    print(f"Processando {dataPath}...")

    if heuristic == 1:
        # Finds the best starting city
        best_route = None
        best_route_cost = float('inf')
        for starting_city in range(len(coords_cities)):
            route = nearest_neighbor.nearest_neighbor(dist_matrix, starting_city)
            cost  = route_utils.calculate_route_cost(dist_matrix, route)

            if cost < best_route_cost:
                best_route = route
                best_route_cost = cost

        print(f"Distância total para o arquivo {dataPath}: {best_route_cost}")
        #route_utils.show_route(coords_cities, best_route, f"Nearest Neighbor: {dataPath}")


    elif heuristic == 2:
        # Gera todas as possíveis rotas com o Nearest Neighbor, otimiza todas com
        # o two-opt e retorna a melhor.
        best_route = None
        best_route_cost = float('inf')
        for starting_city in range(len(coords_cities)):
            route = nearest_neighbor.nearest_neighbor(dist_matrix, starting_city)
            route = two_opt.two_opt(dist_matrix, route)
            cost  = route_utils.calculate_route_cost(dist_matrix, route)

            if cost < best_route_cost:
                best_route      = route
                best_route_cost = cost
    
        print(f"Distância total para o arquivo {dataPath}: {best_route_cost}")
        #route_utils.show_route(coords_cities, best_route, f"Two-Opt: {dataPath}")


    elif heuristic == 3:
        # ---- All the parameters are explained in the class definition!! Check genetic_algorithm.Environment ----

        use_seeded_population = True  # Runs nearest neighbor and two-opt to generate a initial seeded population of 'good enough' routes.
        n_replications        = 5     # How many times to repeat the test
        population_size       = 500
        tolerance             = 300 # If the algorithm doesn't find an improvement after this many generations, it stops iterating
        logging_frequency     = 200 # Print the cost of the best route every 'logging_frequency' generations
        elite_size            = 50
        tourney_size          = 5
        mutation_rate         = 0.03
        
        if use_seeded_population:
            nn_population      = [ nearest_neighbor.nearest_neighbor(dist_matrix, starting_city) for starting_city in range(len(coords_cities)) ]
            two_opt_population = [ two_opt.two_opt(dist_matrix, route.copy()) for route in nn_population ]

            seeded_population  = nn_population + two_opt_population
        else:
            seeded_population = []

        best_results = []
        for _ in range(n_replications):
            tsp_environment   = genetic_algorithm.Environment(population_size, 
                                                            tolerance,
                                                            elite_size,
                                                            mutation_rate,
                                                            tourney_size,
                                                            coords_cities,
                                                            dist_matrix,
                                                            logging_frequency,
                                                            seeded_population
                                                            )
            
            best_route      = tsp_environment.solve()
            best_route_cost = route_utils.calculate_route_cost(dist_matrix, best_route)
            best_results.append(best_route_cost)
        
        print(f"Custo médio das {n_replications} melhores rotas para o arquivo {dataPath} = {np.mean(best_results)} +- {np.std(best_results)}")
        #route_utils.show_route(coords_cities, best_route, f"Genetic Algorithm: {dataPath}")