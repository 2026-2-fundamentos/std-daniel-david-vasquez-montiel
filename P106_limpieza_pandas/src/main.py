import re
from pathlib import Path

import pandas as pd


CITY_MAP = {
    "bogota": "Bogotá",
    "bogotá": "Bogotá",
    "medellin": "Medellín",
    "medellín": "Medellín",
    "sopo": "Sopó",
    "sopó": "Sopó",
    "tenjo": "Tenjo",
}


def _parse_amount(value: str):
    text = value.strip()
    if not text or text.upper() == "N/A":
        return pd.NA
    text = text.replace("$", "").replace("COP", "").strip()
    if text.upper().endswith("K"):
        return float(text[:-1].replace(",", "").strip()) * 1000.0
    if "," in text:
        text = text.replace(",", "")
    elif text.count(".") >= 1:
        parts = text.split(".")
        if all(len(part) == 3 for part in parts[1:]):
            text = "".join(parts)
    return float(text)


def _parse_discount(value: str):
    text = value.strip()
    if not text or text.upper() == "N/A":
        return pd.NA
    has_pct = text.endswith("%")
    num = float(text.rstrip("%").strip())
    if has_pct or num > 1.0:
        num = num / 100.0
    return num


def _parse_weight_kg(value: str):
    text = value.strip().lower()
    if not text or text == "n/a":
        return pd.NA
    text = text.replace(",", ".")
    match = re.fullmatch(r"([+-]?\d+(?:\.\d+)?)\s*(kg|g|ton)?", text)
    if not match:
        return pd.NA
    number = float(match.group(1))
    unit = match.group(2) or "kg"
    if unit == "g":
        return number / 1000.0
    if unit == "ton":
        return number * 1000.0
    return number


def _parse_unit_price(value: str):
    text = value.strip()
    if not text or text.upper() == "N/A":
        return pd.NA
    text = text.replace("$", "").replace(",", "").strip()
    if text.count(".") > 1:
        parts = text.split(".")
        text = "".join(parts[:-1]) + "." + parts[-1]
    return abs(float(text))


def _parse_dates(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.strip()
    parsed = pd.Series(pd.NaT, index=cleaned.index, dtype="datetime64[ns]")
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%y", "%d.%m.%Y"):
        parsed = parsed.fillna(pd.to_datetime(cleaned, format=fmt, errors="coerce"))
    return parsed.dt.strftime("%Y-%m-%d")


def main():
    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "ventas.csv"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)
    output_file = submission_dir / "ventas.csv"

    df = pd.read_csv(input_file, dtype=str, keep_default_na=False)
    df.columns = [
        col.lstrip("\ufeff").strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    df["supplier_id"] = df["supplier_id"].str.strip()
    df["supplier"] = (
        df["supplier"].str.strip().str.replace(r"\s+", " ", regex=True)
    )
    df["country"] = "COL"
    df["city"] = df["city"].str.strip().str.lower().map(CITY_MAP)
    df["purchase_date"] = _parse_dates(df["purchase_date"])
    df["amount"] = df["amount"].map(_parse_amount)
    df["discount"] = df["discount"].map(_parse_discount)
    df["weight"] = df["weight"].map(_parse_weight_kg)
    df["units"] = pd.to_numeric(df["units"].replace("N/A", ""), errors="coerce").astype("Int64")
    df["unit_price"] = df["unit_price"].map(_parse_unit_price)
    df["contact_email"] = df["contact_email"].str.strip().replace("sin correo", pd.NA)

    df = df.drop_duplicates(subset=["supplier_id"]).reset_index(drop=True)
    df.to_csv(output_file, index=False)


if __name__ == "__main__":
    main()
