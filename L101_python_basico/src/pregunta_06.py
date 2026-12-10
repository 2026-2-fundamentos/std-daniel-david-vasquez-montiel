from collections import defaultdict

from ._data import read_rows


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    values = defaultdict(list)
    for row in read_rows():
        for key, value in row["metrics"]:
            values[key].append(value)

    return sorted(
        (key, min(key_values), max(key_values))
        for key, key_values in values.items()
    )
