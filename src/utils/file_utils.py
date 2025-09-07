import numpy as np

from src.utils import dist_functions

def read_file(path):
    with open(path,"r") as f:
        data = f.readlines()
    
    return data


def get_dist_fn(data):
    """
        Reads the data from the header to find which distance function to use and returns a pointer to said function.
    """
    
    dist_fn = data[4].removesuffix("\n").split(": ")[-1]
    if dist_fn == "EUC_2D":
        return dist_functions.euc2d
    elif dist_fn == "ATT":
        return dist_functions.att
    else:
        raise Exception(f"Couldn't find distance function: \"{dist_fn}\"")


def remove_header(data):
    """
        Clears the header and the EOF line at the end of the file
    """

    return data[6 : -1]


def get_coords_cities(data):
    """
        Reads the data, formats it and returns an array filled with the coordinates for each
        city, in the order they appear in the data.
    """

    data = remove_header(data)
    n_cities = len(data)-1 # -1 because of EOF line
    coords_cities = np.empty(shape=(n_cities, 2), dtype=np.int32)
    for i in range(n_cities):
        d = data[i]
        d = d.removesuffix("\n").split()[1 : 3]
        d = [float(x) for x in d]

        coords_cities[i] = np.asarray(d, dtype=np.int32)


    return coords_cities