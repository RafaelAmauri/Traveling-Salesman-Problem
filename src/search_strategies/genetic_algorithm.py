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


                for i in range(self.population_size - self.elite_size):
                    # Randomly generate positions and get the two lowest ones. Since sorted_routes is sorted by lowest cost,
                    # we use the two lowest positions as the positions of the fathers.
                    competitors_idx          = np.random.randint(low=0, high=self.population_size, size=self.tourney_size)
                    parent1_idx, parent2_idx = np.sort(competitors_idx)[ : 2]

                    parent1 = sorted_routes[parent1_idx]
                    parent2 = sorted_routes[parent2_idx]

                    child = self.crossover(parent1, parent2)
                    
                    next_gen.append(child)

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

                if current_generation % 50 == 0:
                    print(f"Gen[{current_generation}] = {costs[sorted_indices][0]}")


                current_generation += 1

                if min(costs) < previous_best_cost:
                    generations_since_improvement = 0
                    previous_best_cost            = min(costs)
                else:
                    generations_since_improvement += 1


        return sorted_routes[0]


    
    def crossover(self, parent1, parent2):
        """Mixes in the genetics of the two parents
        to create a new route that has elements of both parents

        Args:
            parent1 (ArrayLike): The first route
            parent2 (ArrayLike): The second route

        Returns:
            ArrayLike: A third route that mixes in aspects of both parents
        """

        # Remove the initial city from both
        p1 = parent1[1 : -1]
        p2 = parent2


        # Samples the two cutting points
        # for the first parent's DNA
        gene_a = np.random.randint(0, len(p1))
        gene_b = np.random.randint(0, len(p1))

        cutoff_start = min(gene_a, gene_b)
        cutoff_end   = max(gene_a, gene_b)

        # Gets the DNA from the first parent
        child     = list(p1[cutoff_start : cutoff_end])
        child_set = set(child)
        # And concatenates with the DNA of the second parent
        for gene in p2:
            if gene not in child_set and gene != parent1[0]:
                child.append(gene)
                child_set.add(gene)

        # Add back the initial city from the first parent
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