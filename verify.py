"""Comprueba conciliaciones, resultados publicados y contrato de los agregados."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'aggregates'


def load(name, fields):
    with (DATA / f'{name}.csv').open(encoding='utf-8', newline='') as source:
        reader = csv.DictReader(source)
        assert reader.fieldnames == fields.split(), name
        rows = list(reader)
    assert rows and all(None not in row and None not in row.values() for row in rows), name
    if 'n' in fields.split():
        assert all(0 <= int(r['pagados']) <= int(r['conocidos']) <= int(r['n']) and int(r['n']) >= 100
                   for r in rows), name
    return rows


def total(rows, column):
    return sum(int(row[column]) for row in rows)


def main():
    quality, = load('calidad', 'filas periodo fecha_invalida fuera_periodo vigencia_discrepa valor_invalido '
                               'valor_no_positivo pago_desconocido departamento_faltante ciudad_faltante '
                               'primera_fecha ultima_fecha')
    years = load('anual', 'anio n conocidos pagados valores_validos mediana_cop')
    bands = load('rangos', 'anio tramo n conocidos pagados')
    zones = load('territorio', 'zona n conocidos pagados')
    sensitivity = load('sensibilidad', 'umbral n conocidos pagados pares correlacion')
    assert {file.stem for file in DATA.glob('*.csv')} == {'calidad', 'anual', 'rangos', 'territorio', 'sensibilidad'}
    assert [int(row['anio']) for row in years] == list(range(2019, 2026))
    assert [int(row['umbral']) for row in sensitivity] == [2023, 2024, 2025]
    assert int(quality['filas']) == 31839717 == sum(int(quality[k]) for k in ('periodo', 'fecha_invalida', 'fuera_periodo'))
    assert int(quality['periodo']) == total(years, 'n')
    assert total(years, 'n') - total(years, 'conocidos') == int(quality['pago_desconocido'])
    assert total(years, 'n') - total(years, 'valores_validos') == int(quality['valor_invalido']) + int(quality['valor_no_positivo'])
    assert all(re.fullmatch(r'[A-ZÁÉÍÓÚÑÜ .()]+', row['zona']) for row in zones)
    assert len({row['zona'] for row in zones}) == len(zones)
    for field in ('n', 'conocidos', 'pagados'):
        assert total(zones, field) == total(years, field)
        for row in sensitivity:
            assert int(row[field]) == total([year for year in years if year['anio'] <= row['umbral']], field)
    for year in years:
        cells = [row for row in bands if row['anio'] == year['anio']]
        assert sorted(row['tramo'].split(':')[0] for row in cells) == list('1234')
        assert total(cells, 'n') == int(year['valores_validos'])
        assert total(cells, 'pagados') <= int(year['pagados'])
        assert total(cells, 'conocidos') <= int(year['conocidos'])
        assert float(year['mediana_cop']) > 0
    assert total(years, 'pagados') == 17673841
    assert round(100 * total(years, 'pagados') / total(years, 'conocidos'), 2) == 55.51
    assert [float(years[i]['mediana_cop']) for i in (0, -1)] == [414060, 604043]
    assert abs(float(sensitivity[-1]['correlacion']) + 0.080) < 0.001
    assert int(sensitivity[-1]['pares']) == total(years, 'valores_validos')
    assert (ROOT / 'img' / 'pago-registrado.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    print('SIMIT: 31.839.717 filas conciliadas; tasas, montos, sensibilidad y esquemas agregados verificados.')


if __name__ == '__main__':
    main()
