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


def weighted_rate(rows, national, key):
    weights = {r[key]: int(r['conocidos']) for r in national}
    strata = {r[key]: r for r in rows}
    assert weights.keys() == strata.keys() and len(strata) == len(rows)
    assert all(weight > 0 for weight in weights.values())
    assert all(int(row['conocidos']) > 0 for row in rows)
    return sum(weights[k] * int(r['pagados']) / int(r['conocidos'])
               for k, r in strata.items()) / sum(weights.values())


def verify_crosses(years, bands, zones, quality):
    annual = load('territorio_anual', 'zona anio n conocidos pagados')
    amounts = load('territorio_tramos', 'zona anio tramo n conocidos pagados')
    by_zone = {r['zona']: r for r in zones}
    assert {r['zona'] for r in annual} == {
        'AMAZONAS', 'ANTIOQUIA', 'BOGOTA D.C.', 'GUAINIA', 'LA GUAJIRA', 'VALLE DEL CAUCA'
    }
    assert {r['zona'] for r in amounts} == {'ANTIOQUIA', 'BOGOTA D.C.', 'NACIONAL'}
    assert len({(r['zona'], r['anio']) for r in annual}) == len(annual)
    assert len({(r['zona'], r['anio'], r['tramo']) for r in amounts}) == len(amounts)
    assert all(r['anio'] == '2025' for r in amounts)
    assert all(r['anio'] in {y['anio'] for y in years} for r in annual)
    fields = ('n', 'conocidos', 'pagados')
    for zone in {r['zona'] for r in annual}:
        rows = [r for r in annual if r['zona'] == zone]
        for field in fields:
            assert total(rows, field) == int(by_zone[zone][field])
    national = [r for r in amounts if r['zona'] == 'NACIONAL']
    bands_2025 = {r['tramo']: r for r in bands if r['anio'] == '2025'}
    zero, = [r for r in national if r['tramo'].startswith('0:')]
    assert int(zero['n']) == 37947
    assert int(quality['valor_invalido']) == 0
    for row in national:
        if row is not zero:
            assert all(row[k] == bands_2025[row['tramo']][k] for k in fields)
    ranked = sorted(zones, key=lambda r: int(r['conocidos']) - int(r['pagados']), reverse=True)
    assert [r['zona'] for r in ranked[:2]] == ['ANTIOQUIA', 'VALLE DEL CAUCA']
    priority = total(ranked[:2], 'conocidos') - total(ranked[:2], 'pagados')
    assert priority == 7384045
    assert round(100 * priority / (total(years, 'conocidos') - total(years, 'pagados')), 2) == 52.13
    for zone, annual_rate, amount_rate in (
        ('ANTIOQUIA', 45.45, 39.18), ('BOGOTA D.C.', 71.10, 61.95)
    ):
        by_year = [r for r in annual if r['zona'] == zone]
        by_band = [r for r in amounts if r['zona'] == zone]
        year_2025, = [r for r in by_year if r['anio'] == '2025']
        for field in fields:
            assert total(by_band, field) == int(year_2025[field])
        positive = [r for r in by_band if not r['tramo'].startswith('0:')]
        assert round(100 * weighted_rate(by_year, years, 'anio'), 2) == annual_rate
        assert round(100 * weighted_rate(positive, list(bands_2025.values()), 'tramo'), 2) == amount_rate
    for field in fields:
        assert total(national, field) == int(years[-1][field])
    assert {r['anio'] for r in annual if r['zona'] == 'AMAZONAS'} == {'2023', '2024', '2025'}
    assert {r['anio'] for r in annual if r['zona'] == 'GUAINIA'} == {'2019', '2020', '2022', '2023', '2024', '2025'}


def main():
    quality, = load('calidad', 'filas periodo fecha_invalida fuera_periodo vigencia_discrepa valor_invalido '
                               'valor_no_positivo pago_desconocido departamento_faltante ciudad_faltante '
                               'primera_fecha ultima_fecha')
    years = load('anual', 'anio n conocidos pagados valores_validos mediana_cop')
    bands = load('rangos', 'anio tramo n conocidos pagados')
    zones = load('territorio', 'zona n conocidos pagados')
    sensitivity = load('sensibilidad', 'umbral n conocidos pagados pares correlacion')
    assert {file.stem for file in DATA.glob('*.csv')} == {'calidad', 'anual', 'rangos', 'territorio', 'sensibilidad',
                                                          'territorio_anual', 'territorio_tramos'}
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
    verify_crosses(years, bands, zones, quality)
    assert (ROOT / 'img' / 'pago-registrado.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    print('SIMIT: 31.839.717 filas conciliadas; tasas, montos, sensibilidad y esquemas agregados verificados.')


if __name__ == '__main__':
    main()
