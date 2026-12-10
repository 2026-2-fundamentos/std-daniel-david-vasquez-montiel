from collections import defaultdict

from ._data import read_rows


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    values = defaultdict(list)
    for row in read_rows():
        values[row["letter"]].append(row["value"])

    return sorted(
        (letter, max(letter_values), min(letter_values))
        for letter, letter_values in values.items()
    )
