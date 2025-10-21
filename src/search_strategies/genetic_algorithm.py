import os
import numpy as np
import concurrent.futures

from src.utils import route_utils
from src.search_strategies import two_opt


# Class implementation to save a bunch of useful parameters as attributes and allow things to be more organized
class Environment():
    """
    Creates the environment the genetic algorithm will run on.

    * population size: How many routes will be evaluated at any given time.
    
    * tolerance: Stops the evolution if the route hasn't improved after 'tolerance' generations.
    
    * elite_size: How many routes will be saved and passed over to the next generation \
        without modifying.
    
    * mutation_rate: The chance of two positions in a route swapping places after the \
        crossover. Only applies to the individuals outside the elite.

    * tourney_size: When deciding the two parents for the crossover operation, the \
        tourney size defines how many routes will "fight" to become a parent. The two
        routess with the lowest costs from a randomly sampled distribution with 'tourney_size'
        elements are selected.
    """
    def __init__(self, 
                 population_size, 
                 tolerance, 
                 elite_size, 
                 mutation_rate, 
                 tourney_size, 
                 coords_cities,
                 dist_matrix,
                 logging_frequency,
                 seeded_population=[]
                 ):
        
        self.population_size   = population_size
        self.tolerance         = tolerance
        self.elite_size        = elite_size
        self.mutation_rate     = mutation_rate
        self.tourney_size      = tourney_size
        self.coords_cities     = coords_cities
        self.dist_matrix       = dist_matrix
        self.seeded_population = np.asarray(seeded_population)
        self.logging_frequency = logging_frequency

        self.n_cities          = len(coords_cities)


    def create_initial_population(self):
        if self.seeded_population.size > 0:
            needed_population = self.population_size - len(self.seeded_population)
        else:
            needed_population = self.population_size

        # Creates 'population_size' random routes
        routes = np.asarray([ np.arange(self.n_cities) for _ in range(needed_population)])
        
        [ np.random.shuffle(routes[i]) for i in range(needed_population) ]

        # Concatenates the initial city into the route
        routes = np.concatenate((routes, routes[:, 0:1] ), axis=1)

        # Add the seeded population
        if self.seeded_population.size > 0:
            routes = np.append(self.seeded_population, routes, axis=0)

        return routes


    def solve(self):
        """Solves the environment with the genetic algorithm.

        The rough outline of how the algorithm works is as follows:

        1) We generate a population of routes.
        2) We evaluate each member of the population with the distance function.
        3) We get the self.elite_size best ones and pass them over to the next generation without modifying them.
        4) For the rest, we generate self.population_size - self.elite_size members by randomly selecting two parents and
            combining them. We generate self.tourney_size random parents and select the two that have the lowest
            cost routes.
        5) For every one of the members that are the combination of two parent routes, we swap the positions of two cities
            with chance self.mutation_rate
        6) Repeat until we have waited for self.tolerance generations without seeing an improvement.

        Returns:
            ArrayLike: The best route that the environment came up with.
        """
        routes                        = self.create_initial_population()
        previous_best_cost            = float('inf')
        current_generation            = 0
        generations_since_improvement = 0

        with concurrent.futures.ProcessPoolExecutor(max_workers=os.process_cpu_count()//2) as executor:

            # If there's no improvement for self.tolerance generations, stop searching.
            while generations_since_improvement <= self.tolerance:
                # Calculate the cost of the generated routes and sort them by distance
                costs  = np.asarray([ route_utils.calculate_route_cost(self.dist_matrix, r)
                                    for r in routes ])

                sorted_indices = np.argsort(costs)
                sorted_routes  = routes[sorted_indices]
                
                # Seleciona a elite pra próxima geração.
                next_gen = list(sorted_routes[ : self.elite_size])

                # Since the elite already got copied over to the next generation, we still 
                # need to generate the remaining members of the population. 
                # The crossover operator does this by combining the genes of two randomly
                # selected parents. Here we create the parent pairs.
                parent_pairs = []
                for _ in range(self.population_size - self.elite_size):
                    competitors_idx = np.random.randint(low=0, high=self.population_size, size=self.tourney_size)
                    parent1_idx, parent2_idx = np.sort(competitors_idx)[:2]
                    parent_pairs.append((sorted_routes[parent1_idx], sorted_routes[parent2_idx]))

                # Run crossover in parallel and add the results to the next gen.
                next_gen.extend(list(executor.map(self.crossover, parent_pairs)))


                # Mutate all the members outside the elite
                for i in range(self.elite_size, self.population_size):
                    next_gen[i] = self.mutation(next_gen[i])


                # Use two-opt to optimize the members outside the elite.
                # By default it uses half the amount of cpu threads in the system.
                next_gen[self.elite_size : self.population_size] = executor.map(two_opt.two_opt, 
                                                                                [self.dist_matrix] * (self.population_size - self.elite_size), 
                                                                                next_gen[self.elite_size : self.population_size]
                                                                                )

                routes = np.asarray(next_gen)

                if current_generation % self.logging_frequency == 0:
                    print(f"Gen[{current_generation}] = {costs[sorted_indices][0]}")


                current_generation += 1

                if min(costs) < previous_best_cost:
                    generations_since_improvement = 0
                    previous_best_cost            = min(costs)
                else:
                    generations_since_improvement += 1


        return sorted_routes[0]


    
    def crossover(self, parent_pair):
        """Mixes in the genetics of the two parents
        to create a new route that has elements of both parents.

        This crossover function uses ERX, which is considered one of the best
        crossover operators for TSP. Implementation based on the description found
        on https://en.wikipedia.org/wiki/Edge_recombination_operator.

        Args:
            parent_pair (tuple): Tuple containing the two parent routes.

        Returns:
            ArrayLike: A new route that mixes aspects of both parents.
        """


        parent1, parent2 = parent_pair

        # Remove the duplicated start/end city from both parents
        # to avoid having the same city twice in the edge table
        p1 = parent1[1:-1]
        p2 = parent2[1:-1]

        
        # Create the edge table. Each city has a set containing
        # all its adjacent cities from both parents
        edge_table = {city: set() for city in p1}

        
        # Add the neighboring connections from both parents.
        # For each city, we connect it with its left and right neighbors
        # according to each parent route
        for p in [p1, p2]:
            for i in range(len(p)):
                city = p[i]
                left = p[i - 1]
                right = p[(i + 1) % len(p)]
                if city in edge_table:
                    if left in edge_table:  edge_table[city].add(left)
                    if right in edge_table: edge_table[city].add(right)


        current_city = np.random.choice(p1)
        child = [current_city]


        while len(child) < len(p1):            
            # Removes the current city from all edge tables
            # so it can't be selected again
            for edges in edge_table.values():
                edges.discard(current_city)


            # Removes the current city entirely from the edge table
            edge_table.pop(current_city, None)

            # Stop if there are no remaining cities to choose from
            if not edge_table:
                break

            candidates = [c for c in edge_table if c not in child]
            if not candidates:
                break

            # Find the cities connected to the current one
            possible_next = list(edge_table.keys())
            if possible_next:
                # If there are still neighbors connected to the current city,
                # choose the one with the smallest remaining adjacency count
                neighbors = [c for c in edge_table if current_city in edge_table[c]]
                if neighbors:
                    current_city = min(neighbors, key=lambda c: len(edge_table[c]))
                # Otherwise, pick the city with the fewest edges overall
                else:
                    current_city = min(edge_table, key=lambda c: len(edge_table[c]))
            else:
                # If nothing else works, just choose a random city
                current_city = np.random.choice(candidates)

            # Add the chosen city to the child route.
            child.append(current_city)

        # Add back the starting city to complete the route.
        child = np.concatenate(([parent1[0]], child, [parent1[0]]))
        return child
        
    

    def mutation(self, route):
        """With chance self.mutation_rate, reverses a genome sequence.

        Args:
            route (ArrayLike): The route to be changed

        Returns:
            ArrayLike: The changed route
        """
        if np.random.rand() <= self.mutation_rate:
            idx1, idx2 = np.random.randint(low=1, high=len(route)-1, size=2)
            route[idx1:idx2+1] = route[idx2:idx1-1:-1]
        
        return route