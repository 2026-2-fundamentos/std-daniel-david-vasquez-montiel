from pathlib import Path

import pandas as pd


DISCOUNT_BANDS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _assign_discount_band(discount: pd.Series) -> pd.Series:
    return pd.cut(
        discount,
        bins=[-float("inf"), 0.0, 0.05, 0.10, float("inf")],
        labels=DISCOUNT_BANDS,
    )


def _compute_metrics(df: pd.DataFrame) -> pd.Series:
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    is_loss = df["Profit"] < 0
    loss_lines = int(is_loss.sum())
    lines = int(len(df))
    lost_profit = float(-df.loc[is_loss, "Profit"].sum())
    return pd.Series(
        {
            "lines": lines,
            "sales": sales,
            "profit": profit,
            "profit_margin": profit / sales if sales else 0.0,
            "loss_lines": loss_lines,
            "loss_line_rate": loss_lines / lines if lines else 0.0,
            "lost_profit": lost_profit,
        }
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "superstore_orders.csv.gz"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_file, sep=";", decimal=",", encoding="utf-8-sig")
    df["discount_band"] = _assign_discount_band(df["Discount"])

    overall = _compute_metrics(df)
    profitability_summary = pd.DataFrame(
        [
            {
                "lines": int(overall["lines"]),
                "orders": int(df["Order ID"].nunique()),
                "sales": overall["sales"],
                "profit": overall["profit"],
                "profit_margin": overall["profit_margin"],
                "loss_lines": int(overall["loss_lines"]),
                "loss_line_rate": overall["loss_line_rate"],
                "lost_profit": overall["lost_profit"],
            }
        ]
    )

    discount_summary = (
        df.groupby("discount_band", observed=False)
        .apply(_compute_metrics, include_groups=False)
        .reset_index()
    )
    discount_summary["lines"] = discount_summary["lines"].astype(int)
    discount_summary = discount_summary[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    priority_segments = (
        df.groupby(["Customer Segment", "Product Category"], observed=True)
        .apply(_compute_metrics, include_groups=False)
        .reset_index()
    )
    priority_segments["lines"] = priority_segments["lines"].astype(int)
    priority_segments = (
        priority_segments.loc[priority_segments["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
    )

    profitability_summary.to_csv(submission_dir / "profitability_summary.csv", index=False)
    discount_summary.to_csv(submission_dir / "discount_summary.csv", index=False)
    priority_segments.to_csv(submission_dir / "priority_segments.csv", index=False)

    return profitability_summary, discount_summary, priority_segments
