import numpy as np

def euc2d(coord1, coord2):
    """
        Função euclidiana descrita no pdf, seção 2.1
    """
    deltas    = coord1 - coord2
    distances = np.hypot(*deltas.T)

    return np.round(distances)


def att(coord1, coord2):
    """
        Função pseudo-euclidiana descrita no pdf, seção 2.5
    """

    deltas     = coord1 - coord2
    sum_deltas = np.sum((deltas**2) / 10.0, axis=-1)


    rij    = np.sqrt(sum_deltas)
    tij    = np.round(rij)

    return np.where(tij < rij, tij + 1, tij)