import numpy as np
import matplotlib.pyplot as plt

def calculate_route_cost(dist_matrix, route):
    origins      = route[   : -1 ]
    destinations = route[ 1 :    ]
    
    route_cost   = np.sum(dist_matrix[origins, destinations])

    return route_cost



def show_route(coords_cities, route, title):
    fig, ax = plt.subplots(figsize=(10, 8))

    # Plot the edges (the route)
    for i in range(1, len(route)):
        
        idx_city1 = route[i-1]
        idx_city2 = route[i]
        # Get the coordinates from the coords_cities array
        coords_city1 = coords_cities[idx_city1]
        coords_city2 = coords_cities[idx_city2]
        
        # Plot a line between the two coords_cities
        ax.plot([coords_city1[0], coords_city2[0]], 
                [coords_city1[1], coords_city2[1]], 'r-')

    # Plot the coords_cities as blue dots on top of the lines
    ax.plot(coords_cities[:, 0], coords_cities[:, 1], 'bo', markersize=5)

    # Add labels for each city
    for i, (x, y) in enumerate(coords_cities):
        ax.text(x, y + 0.5, str(i), fontsize=9, ha='center')

    # Set plot properties
    ax.set_title(title)
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    ax.grid(True)
    plt.show()


def precalculate_dist_matrix(coords_cities, dist_fn):
    dist_matrix = np.zeros(shape=(len(coords_cities), len(coords_cities),), dtype=np.uint32)

    for i in range(len(coords_cities)):
        for j in range(i+1, len(coords_cities)):
            dist = dist_fn(coords_cities[i], coords_cities[j])

            dist_matrix[i][j] = dist
            dist_matrix[j][i] = dist

    return dist_matrix