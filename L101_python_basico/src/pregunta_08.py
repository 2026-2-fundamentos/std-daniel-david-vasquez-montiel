from collections import defaultdict

from ._data import read_rows


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """

    letters_by_value = defaultdict(set)
    for row in read_rows():
        letters_by_value[row["value"]].add(row["letter"])

    return sorted(
        (value, sorted(letters)) for value, letters in letters_by_value.items()
    )
