import numpy as np
import matplotlib.pyplot as plt

def calculate_route_cost(coords_cities, route, dist_fn):
    route = np.asarray(route)

    origins      = coords_cities[route[np.arange(0, len(route)-1)]]
    destinations = coords_cities[route[np.arange(1, len(route))]]
    
    costs = dist_fn(origins, destinations)

    return np.sum(costs, dtype=np.int64)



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