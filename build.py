"""Reconstruye exclusivamente tablas agregadas del corte FCM."""
import argparse
import csv
import tempfile
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
COUNTS = "count(*) n, count(paid) conocidos, countif(paid = 1) pagados"
ELIGIBLE = "year(fecha) BETWEEN 2019 AND 2025"
AMOUNT = "valor > 0"
QUERIES = {
    "calidad": f"""
        SELECT count(*) filas, countif({ELIGIBLE}) periodo,
        countif(fecha IS NULL) fecha_invalida,
        countif(NOT ({ELIGIBLE})) fuera_periodo,
        countif(({ELIGIBLE}) AND (vigencia IS DISTINCT FROM year(fecha))) vigencia_discrepa,
        countif(({ELIGIBLE}) AND valor IS NULL) valor_invalido,
        countif(({ELIGIBLE}) AND valor <= 0) valor_no_positivo,
        countif(({ELIGIBLE}) AND paid IS NULL) pago_desconocido,
        countif(({ELIGIBLE}) AND depto IS NULL) departamento_faltante,
        countif(({ELIGIBLE}) AND ciudad IS NULL) ciudad_faltante,
        min(fecha) primera_fecha, max(fecha) ultima_fecha
        FROM base
    """,
    "anual": f"""
        SELECT year(fecha) anio, {COUNTS}, countif({AMOUNT}) valores_validos,
        median(valor) FILTER (WHERE {AMOUNT}) mediana_cop
        FROM base WHERE {ELIGIBLE} GROUP BY 1 ORDER BY 1
    """,
    "rangos": f"""
        SELECT year(fecha) anio,
        CASE WHEN valor < 250000 THEN '1: <250 mil'
             WHEN valor < 500000 THEN '2: 250 a <500 mil'
             WHEN valor < 1000000 THEN '3: 500 mil a <1 millón'
             ELSE '4: 1 millón o más' END tramo, {COUNTS}
        FROM base WHERE ({ELIGIBLE}) AND {AMOUNT} GROUP BY 1,2 ORDER BY 1,2
    """,
    "territorio": f"""
        WITH grupos AS (
            SELECT coalesce(depto, 'SIN DATO') departamento, {COUNTS}
            FROM base WHERE {ELIGIBLE} GROUP BY 1
        )
        SELECT CASE WHEN n >= 100 THEN departamento ELSE 'OTROS (GRUPOS PEQUEÑOS)' END zona,
               sum(n) n, sum(conocidos) conocidos, sum(pagados) pagados
        FROM grupos GROUP BY 1 HAVING sum(n) >= 100 ORDER BY n DESC, zona
    """,
    "sensibilidad": f"""
        SELECT umbral, {COUNTS}, countif(({AMOUNT}) AND paid IS NOT NULL) pares,
        round(corr(valor, paid) FILTER (WHERE {AMOUNT}), 6) correlacion
        FROM base CROSS JOIN (VALUES (2023), (2024), (2025)) t(umbral)
        WHERE year(fecha) BETWEEN 2019 AND umbral GROUP BY 1 ORDER BY 1
    """,
}


def build(source):
    with tempfile.TemporaryDirectory() as scratch, duckdb.connect() as db:
        db.execute("SET memory_limit='768MB'")
        db.execute("SET threads=2")
        db.execute("SET temp_directory=?", [scratch])
        db.execute("""
            CREATE TEMP TABLE base AS
            SELECT coalesce(try_cast(FECHA_MULTA AS DATE),
                            cast(try_strptime(trim(FECHA_MULTA), '%d/%m/%Y') AS DATE)) fecha,
                   try_cast(VIGENCIA AS INTEGER) vigencia,
                   CASE WHEN regexp_full_match(trim(VALOR_MULTA), '[+-]?([0-9]+|[0-9]{1,3}(,[0-9]{3})+)')
                        THEN try_cast(replace(trim(VALOR_MULTA), ',', '') AS BIGINT)
                   END valor,
                   nullif(upper(trim(DEPARTAMENTO)), '') depto,
                   nullif(trim(CIUDAD), '') ciudad,
                   CASE nfc_normalize(upper(trim(PAGADO_SI_NO)))
                       WHEN 'SI' THEN 1 WHEN 'SÍ' THEN 1 WHEN 'NO' THEN 0 END paid
            FROM read_csv(?, header=true, delim=',', quote='"', escape='"',
                          all_varchar=true, auto_detect=false,
                          columns={'VIGENCIA':'VARCHAR','PLACA':'VARCHAR','FECHA_MULTA':'VARCHAR',
                                   'VALOR_MULTA':'VARCHAR','DEPARTAMENTO':'VARCHAR',
                                   'CIUDAD':'VARCHAR','PAGADO_SI_NO':'VARCHAR'})
        """, [str(source)])
        for name, query in QUERIES.items():
            result = db.execute(query)
            with (ROOT / 'data/aggregates' / f'{name}.csv').open('w', encoding='utf-8', newline='') as out:
                writer = csv.writer(out, lineterminator="\n")
                writer.writerow(column[0] for column in result.description)
                writer.writerows(result.fetchall())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    args = parser.parse_args()
    try:
        build(args.csv)
    except (duckdb.Error, OSError):
        parser.exit(1, 'Error de lectura o escritura. Comprueba CSV UTF-8, esquema y espacio temporal.\n')
    print('Cinco tablas agregadas generadas.')
