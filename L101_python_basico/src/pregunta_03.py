from collections import defaultdict

from ._data import read_rows


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """

    totals = defaultdict(int)
    for row in read_rows():
        totals[row["letter"]] += row["value"]

    return sorted(totals.items())
