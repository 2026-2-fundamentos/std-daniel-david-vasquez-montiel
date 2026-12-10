import re
from pathlib import Path

import pandas as pd

CLUSTER_PATTERN = re.compile(
    r"^\s*(\d+)\s+(\d+)\s+([\d.,]+)\s*%\s+(.*)$"
)


def _clean_keywords(text):
    """Normaliza los espacios y une las palabras clave separadas por comas."""

    normalized = re.sub(r"\s+", " ", text).strip().rstrip(".")
    keywords = [keyword.strip() for keyword in normalized.split(",")]
    return ", ".join(keyword for keyword in keywords if keyword)


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    path = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"
    records = []
    current = None

    with open(path, encoding="utf-8") as file:
        for line in file:
            match = CLUSTER_PATTERN.match(line)

            if match:
                if current is not None:
                    records.append(current)

                cluster, quantity, percentage, keywords = match.groups()
                current = {
                    "cluster": int(cluster),
                    "cantidad_de_palabras_clave": int(quantity),
                    "porcentaje_de_palabras_clave": float(
                        percentage.replace(",", ".")
                    ),
                    "_keywords": keywords.strip(),
                }
            elif current is not None:
                stripped = line.strip()
                if stripped:
                    current["_keywords"] += " " + stripped
                elif current["_keywords"]:
                    records.append(current)
                    current = None

    if current is not None:
        records.append(current)

    for record in records:
        record["principales_palabras_clave"] = _clean_keywords(
            record.pop("_keywords")
        )

    return pd.DataFrame(
        records,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
