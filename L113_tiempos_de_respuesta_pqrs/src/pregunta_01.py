from pathlib import Path

import numpy as np
import pandas as pd


DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    activity_dir = Path(__file__).resolve().parents[1]
    data_dir = activity_dir / "data"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    channel_files = {
        "letter": data_dir / "historical_requests_letter.csv.gz",
        "web": data_dir / "historical_requests_web.csv.gz",
    }

    frames = []
    for channel, path in channel_files.items():
        part = pd.read_csv(path).drop_duplicates().copy()
        part["channel"] = channel
        frames.append(part)

    df = pd.concat(frames, ignore_index=True)
    in_dates = pd.to_datetime(df["in_date"])
    out_dates = pd.to_datetime(df["out_date"])
    answered_mask = out_dates.notna()

    business_days = np.full(len(df), np.nan)
    business_days[answered_mask] = np.busday_count(
        (in_dates[answered_mask] + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
        (out_dates[answered_mask] + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
    )

    df["year"] = in_dates.dt.year
    df["is_answered"] = answered_mask
    df["is_pending"] = ~answered_mask
    df["calendar_days"] = (out_dates - in_dates).dt.days
    df["business_days"] = business_days
    df["on_time"] = df["business_days"].le(15).fillna(False)

    channel_summary = (
        df.groupby("channel", as_index=False)
        .agg(
            requests=("channel", "size"),
            answered=("is_answered", "sum"),
            pending=("is_pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .sort_values("channel")
        .reset_index(drop=True)
    )
    channel_summary[["requests", "answered", "pending"]] = channel_summary[
        ["requests", "answered", "pending"]
    ].astype(int)

    yearly_summary = (
        df.groupby(["year", "channel"], as_index=False)
        .agg(
            requests=("channel", "size"),
            pending=("is_pending", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .sort_values(["year", "channel"])
        .reset_index(drop=True)
    )
    yearly_summary[["year", "requests", "pending"]] = yearly_summary[
        ["year", "requests", "pending"]
    ].astype(int)

    df["day_name"] = pd.Categorical(df["day_name"], categories=DAY_ORDER, ordered=True)
    entry_day_summary = (
        df.groupby("day_name", as_index=False, observed=False)
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .sort_values("day_name")
        .reset_index(drop=True)
    )
    entry_day_summary["day_name"] = entry_day_summary["day_name"].astype(str)
    entry_day_summary["requests"] = entry_day_summary["requests"].astype(int)

    channel_summary.to_csv(submission_dir / "channel_summary.csv", index=False)
    yearly_summary.to_csv(submission_dir / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(submission_dir / "entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
