import numpy as np

def euc2d(coord1, coord2):
    """
        Função euclidiana descrita no pdf, seção 2.1
    """
    
    return round(np.hypot(*(coord1 - coord2)))


def att(coord1, coord2):
    """
        Função pseudo-euclidiana descrita no pdf, seção 2.5
    """
    
    deltas = coord1 - coord2
    rij    = np.sqrt( np.sum((deltas**2) / 10.0))
    tij    = round(rij)

    return tij+1 if tij < rij else tij