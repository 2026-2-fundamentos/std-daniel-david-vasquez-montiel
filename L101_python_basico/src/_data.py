"""Utilidades compartidas para leer el archivo de datos de la actividad."""

import gzip
from pathlib import Path


def read_rows():
    """Lea `data/data.csv.gz` y retorne una lista de registros.

    Cada registro es un diccionario con las columnas `letter`, `value`,
    `date`, `codes` y `metrics`. La columna `metrics` se retorna como una
    lista de tuplas `(clave, valor)`.
    """

    path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    rows = []

    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            if not line:
                continue

            letter, value, date, codes, metrics = line.split("\t")

            rows.append(
                {
                    "letter": letter,
                    "value": int(value),
                    "date": date,
                    "codes": codes.split(",") if codes else [],
                    "metrics": [
                        (key, int(metric_value))
                        for key, metric_value in (
                            pair.split(":") for pair in metrics.split(",") if pair
                        )
                    ],
                }
            )

    return rows
