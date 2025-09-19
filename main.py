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


    dist_matrix = route_utils.precalculate_dist_matrix(coords_cities, dist_fn)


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
        route_utils.show_route(coords_cities, best_route, f"Two-Opt: {dataPath}")


    elif heuristic == 3:
        population_size = 500
        tolerance       = 500
        elite_size      = 150
        tourney_size    = 15
        mutation_rate   = 0.02
        
        # Optional. Instead of all routes being random, this makes some of them 
        # 
        # Ao invés de todas as rotas serem aleatórias, a maioria continua sendo aleatória, mas algumas
        # serão cópias de rotas geradas por algum algoritmo. No caso eu escolhi o nearest neighbor e o two-opt pra começar a seed. Isso garante que a 
        # pior rota encontrada será, no pior caso, igual ao resultado que já teria com two-opt ou nearest neighbor.

        # Se for usar a seeded_population, é interessante deixar uma taxa de mutação mais baixa, porque as rotas geradas por esses 2 algoritmos
        # tendem a ter pouco espaço pra melhoria, e uma taxa de mutação alta pode deixar a evolução ruidosa.
        nn_population      = [ nearest_neighbor.nearest_neighbor(dist_matrix, starting_city) for starting_city in range(len(coords_cities)) ]
        two_opt_population = [ two_opt.two_opt(dist_matrix, route.copy()) for route in nn_population ]

        seeded_population  = nn_population + two_opt_population

        means = []
        for i in range(5):
            tsp_environment   = genetic_algorithm.Environment(population_size, 
                                                            tolerance,
                                                            elite_size,
                                                            mutation_rate,
                                                            tourney_size,
                                                            coords_cities,
                                                            dist_matrix,
                                                            seeded_population
                                                            )
            
            best_route      = tsp_environment.solve()
            best_route_cost = route_utils.calculate_route_cost(dist_matrix, best_route)
            means.append(best_route_cost)
        
        import numpy as np
        print(f"Mean = {np.mean(means)}")
        
        #print(f"Distância total para o arquivo {dataPath}: {best_route_cost}")
        #route_utils.show_route(coords_cities, best_route, f"Genetic Algorithm: {dataPath}")

    raise Exception