from pathlib import Path

import pandas as pd


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "solicitudes_de_credito.csv.gz"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)
    output_file = submission_dir / "solicitudes_de_credito.csv"

    columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito",
    ]
    text_columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]

    df = pd.read_csv(input_file, sep=";", index_col=0)
    df = df[columns].copy()
    required_columns = [col for col in columns if col != "comuna_ciudadano"]
    df = df.dropna(subset=required_columns).copy()

    for col in text_columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.lower()
            .str.replace("-", " ", regex=False)
            .str.replace("_", " ", regex=False)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

    dates = pd.to_datetime(df["fecha_de_beneficio"], format="%d/%m/%Y", errors="coerce")
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        dates = dates.fillna(pd.to_datetime(df["fecha_de_beneficio"], format=fmt, errors="coerce"))
    df["fecha_de_beneficio"] = dates.dt.strftime("%Y-%m-%d")

    df["estrato"] = pd.to_numeric(df["estrato"]).astype(int)
    df["comuna_ciudadano"] = pd.to_numeric(df["comuna_ciudadano"], errors="coerce").astype("Int64")
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(float)
        .astype(int)
    )

    df = df.drop_duplicates().reset_index(drop=True)
    df.to_csv(output_file, sep=";", index=False)
    return df
