import numpy as np
from src.utils import route_utils

# Class implementation to save a bunch of useful parameters as attributes and allow things to be more organized
class Environment():
    def __init__(self, population_size, generations, n_best, mutation_chance, tourney_size, coords_cities, dist_fn):
        self.population_size = population_size
        self.generations     = generations
        self.n_best          = n_best
        self.mutation_chance = mutation_chance
        self.tourney_size    = tourney_size
        self.n_cities        = len(coords_cities)

        self.coords_cities   = coords_cities
        self.dist_fn         = dist_fn


    def create_initial_population(self):
        # Creates 'population_size' random routes
        routes = np.asarray([ np.arange(len(self.coords_cities)) for _ in range(self.population_size)])
        
        [ np.random.shuffle(routes[i]) for i in range(self.population_size) ]

        # Concatenates the initial city into the route
        routes = np.concatenate((routes, routes[:, 0:1] ), axis=1)

        return routes


    def mutation(self, route):
        """With chance self.mutation_chance, swaps the position of a gene
        with a random one.

        Args:
            route (ArrayLike): The route to be changed

        Returns:
            ArrayLike: The changed route
        """
        for i in range(1, self.n_cities - 1):
            # Chance of changing in route
            if np.random.rand() <= self.mutation_chance:
                swap_idx = np.random.randint(1, self.n_cities - 1)
                
                route[i], route[swap_idx] = route[swap_idx], route[i]
    
            # Chance of changing initial city
            if np.random.rand() <= self.mutation_chance:
                swap_idx = np.random.randint(1, self.n_cities - 2)

                route[0], route[-1], route[swap_idx] = route[swap_idx], route[swap_idx], route[-1]                


        return route


    def solve(self):
        routes = self.create_initial_population()

        # For each generation
        for gen in range(self.generations):
            costs  = np.asarray([ route_utils.calculate_route_cost(self.coords_cities, r, self.dist_fn)
                    for r in routes ])
            

            sorted_indices = np.argsort(costs)
            sorted_routes  = routes[sorted_indices]

            next_gen = list(sorted_routes[ : self.n_best])
            for i in range(self.population_size - self.n_best):
                # Randomly generate positions and get the two lowest. Since sorted_routes is sorted by lowest cost,
                # we use the two lowest positions as the positions of the fathers.
                competitors_idx          = np.random.randint(low=0, high=self.population_size, size=self.tourney_size)
                parent1_idx, parent2_idx = np.sort(competitors_idx)[ : 2]

                parent1 = sorted_routes[parent1_idx]
                parent2 = sorted_routes[parent2_idx]

                child = self.crossover(parent1,
                                       parent2
                                       )
                
                next_gen.append(child)


            routes = np.asarray(next_gen)
            for i in range(self.n_best, self.population_size):
                routes[i] = self.mutation(routes[i])

            routes = np.asarray(routes)

            if gen % 50 == 0:
                costs  = np.asarray([ route_utils.calculate_route_cost(self.coords_cities, r, self.dist_fn)
                    for r in routes ])
                sorted_indices = np.argsort(costs)
                sorted_routes  = routes[sorted_indices]

                print(f"Gen[{gen}] = {route_utils.calculate_route_cost(self.coords_cities, sorted_routes[0], self.dist_fn)}")

        return routes[0]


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
        child = list(p1[cutoff_start : cutoff_end])

        # And concatenates with the DNA of the second parent
        for gene in p2:
            if gene not in child and gene != parent1[0]:
                child.append(gene)

        # Add back the initial city from the first parent
        child = np.concatenate(([parent1[0]], child, [parent1[0]]))

        return child