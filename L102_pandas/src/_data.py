"""Utilidades compartidas para cargar las tablas de la actividad."""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_table(name):
    """Lea una tabla TSV de la carpeta `data/`."""

    return pd.read_csv(DATA_DIR / name, sep="\t")
