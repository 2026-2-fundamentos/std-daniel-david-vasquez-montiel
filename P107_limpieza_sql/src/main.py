from pathlib import Path

import duckdb


def main():
    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "ventas.csv"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)
    output_file = submission_dir / "ventas.csv"

    conn = duckdb.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE raw_ventas AS
        SELECT *
        FROM read_csv(?, delim=',', header=true, all_varchar=true, normalize_names=true)
        """,
        [str(input_file)],
    )

    clean_query = """
    WITH normalized AS (
        SELECT
            TRIM(supplier_id) AS supplier_id,
            REGEXP_REPLACE(TRIM(supplier), '\\s+', ' ', 'g') AS supplier,
            'COL' AS country,
            CASE LOWER(TRIM(city))
                WHEN 'bogota' THEN 'Bogotá'
                WHEN 'bogotá' THEN 'Bogotá'
                WHEN 'medellin' THEN 'Medellín'
                WHEN 'medellín' THEN 'Medellín'
                WHEN 'sopo' THEN 'Sopó'
                WHEN 'sopó' THEN 'Sopó'
                WHEN 'tenjo' THEN 'Tenjo'
                ELSE TRIM(city)
            END AS city,
            STRFTIME(
                COALESCE(
                    TRY_STRPTIME(TRIM(purchase_date), '%Y-%m-%d'),
                    TRY_STRPTIME(TRIM(purchase_date), '%Y/%m/%d'),
                    TRY_STRPTIME(TRIM(purchase_date), '%d/%m/%Y'),
                    TRY_STRPTIME(TRIM(purchase_date), '%m/%d/%Y'),
                    TRY_STRPTIME(TRIM(purchase_date), '%d-%m-%y'),
                    TRY_STRPTIME(TRIM(purchase_date), '%d.%m.%Y')
                ),
                '%Y-%m-%d'
            ) AS purchase_date,
            CASE
                WHEN TRIM(amount) = '' OR UPPER(TRIM(amount)) = 'N/A' THEN NULL
                WHEN UPPER(TRIM(amount)) LIKE '%K' THEN
                    TRY_CAST(REPLACE(REPLACE(REPLACE(UPPER(TRIM(amount)), '$', ''), 'COP', ''), 'K', '') AS DOUBLE) * 1000.0
                WHEN CONTAINS(amount, ',') THEN
                    TRY_CAST(REPLACE(REPLACE(REPLACE(TRIM(amount), '$', ''), 'COP', ''), ',', '') AS DOUBLE)
                WHEN REGEXP_MATCHES(TRIM(amount), '^\\d{1,3}(\\.\\d{3})+$') THEN
                    TRY_CAST(REPLACE(TRIM(amount), '.', '') AS DOUBLE)
                ELSE
                    TRY_CAST(REPLACE(REPLACE(TRIM(amount), '$', ''), 'COP', '') AS DOUBLE)
            END AS amount,
            CASE
                WHEN TRIM(discount) = '' OR UPPER(TRIM(discount)) = 'N/A' THEN NULL
                WHEN CONTAINS(discount, '%') THEN
                    TRY_CAST(TRIM(REPLACE(discount, '%', '')) AS DOUBLE) / 100.0
                WHEN TRY_CAST(TRIM(discount) AS DOUBLE) > 1.0 THEN
                    TRY_CAST(TRIM(discount) AS DOUBLE) / 100.0
                ELSE
                    TRY_CAST(TRIM(discount) AS DOUBLE)
            END AS discount,
            CASE
                WHEN TRIM(weight) = '' OR UPPER(TRIM(weight)) = 'N/A' THEN NULL
                WHEN LOWER(TRIM(weight)) LIKE '%ton' THEN
                    TRY_CAST(REPLACE(TRIM(REPLACE(LOWER(weight), 'ton', '')), ',', '.') AS DOUBLE) * 1000.0
                WHEN LOWER(TRIM(weight)) LIKE '%kg' THEN
                    TRY_CAST(REPLACE(TRIM(REPLACE(LOWER(weight), 'kg', '')), ',', '.') AS DOUBLE)
                WHEN LOWER(TRIM(weight)) LIKE '%g' THEN
                    TRY_CAST(REPLACE(TRIM(REPLACE(LOWER(weight), 'g', '')), ',', '.') AS DOUBLE) / 1000.0
                ELSE
                    TRY_CAST(REPLACE(TRIM(weight), ',', '.') AS DOUBLE)
            END AS weight,
            TRY_CAST(NULLIF(UPPER(TRIM(units)), 'N/A') AS BIGINT) AS units,
            ABS(
                CASE
                    WHEN TRIM(unit_price) = '' OR UPPER(TRIM(unit_price)) = 'N/A' THEN NULL
                    WHEN LENGTH(unit_price) - LENGTH(REPLACE(unit_price, '.', '')) > 1 THEN
                        TRY_CAST(
                            REPLACE(
                                REPLACE(
                                    REGEXP_REPLACE(
                                        REPLACE(REPLACE(TRIM(unit_price), '$', ''), ',', ''),
                                        '\\.(\\d+)$',
                                        '_DEC_\\1'
                                    ),
                                    '.',
                                    ''
                                ),
                                '_DEC_',
                                '.'
                            ) AS DOUBLE
                        )
                    ELSE
                        TRY_CAST(REPLACE(REPLACE(TRIM(unit_price), '$', ''), ',', '') AS DOUBLE)
                END
            ) AS unit_price,
            NULLIF(TRIM(contact_email), 'sin correo') AS contact_email,
            ROW_NUMBER() OVER (PARTITION BY TRIM(supplier_id) ORDER BY supplier_id) AS rn
        FROM raw_ventas
    )
    SELECT
        supplier_id,
        supplier,
        country,
        city,
        purchase_date,
        amount,
        discount,
        weight,
        units,
        unit_price,
        contact_email
    FROM normalized
    WHERE rn = 1
    ORDER BY supplier_id
    """

    df = conn.execute(clean_query).df()
    conn.close()
    df.to_csv(output_file, index=False)


if __name__ == "__main__":
    main()
