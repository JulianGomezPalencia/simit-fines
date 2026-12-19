"""Ejercita el parser y los denominadores sin modificar las tablas publicadas."""
import csv
from pathlib import Path
import tempfile
import unittest

from build import build
from verify import weighted_rate


class BuildTest(unittest.TestCase):
    def test_parse_and_count(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            source = output / 'sample.csv'
            rows = [
                ('2025-01-01', '1,000,000', ' Sí '),
                ('2025-01-01', '1,000,000', ' Sí '),
                ('02/01/2025', '250,000', 'no'),
                ('2025-01-03', '500000', 'pendiente'),
                ('2025-01-04', '249999', 'SI'),
                ('2025-01-04', '0', 'no'),
                ('2025-01-05', '1,00', 'NO'),
            ]
            with source.open('w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow('VIGENCIA PLACA FECHA_MULTA VALOR_MULTA DEPARTAMENTO CIUDAD PAGADO_SI_NO'.split())
                writer.writerows((2025, 'FICTICIA', date, amount, 'Antioquia', 'Ciudad', paid)
                                 for date, amount, paid in rows)
            build(source, output)
            def read(name):
                with (output / f'{name}.csv').open(encoding='utf-8') as file:
                    return list(csv.DictReader(file))
            year, = read('anual')
            self.assertEqual([year[k] for k in ('n', 'conocidos', 'pagados', 'valores_validos')],
                             ['7', '6', '3', '5'])
            quality, = read('calidad')
            self.assertEqual([quality[k] for k in ('fecha_invalida', 'valor_no_positivo', 'valor_invalido')],
                             ['0', '1', '1'])
            self.assertEqual([(r['n'], r['conocidos'], r['pagados']) for r in read('rangos')],
                             [('1', '1', '1'), ('1', '1', '0'), ('1', '0', '0'), ('2', '2', '2')])
            for name in ('territorio', 'territorio_anual', 'territorio_tramos'):
                self.assertEqual(read(name), [])

    def test_territorial_threshold_and_national_denominator(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            source = output / 'sample.csv'
            with source.open('w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow('VIGENCIA PLACA FECHA_MULTA VALOR_MULTA DEPARTAMENTO CIUDAD PAGADO_SI_NO'.split())
                for zone, n, paid in [('Antioquia', 100, 'SI'), ('Bogota D.C.', 99, 'NO'),
                                      ('Valle del Cauca', 101, 'pendiente')]:
                    writer.writerows((2025, '', '2025-01-01', 300000, zone, 'Ciudad', paid)
                                     for _ in range(n))
            build(source, output)
            def counts(name):
                with (output / f'{name}.csv').open(encoding='utf-8') as file:
                    rows = list(csv.DictReader(file))
                self.assertEqual(len(rows), 2)
                return {r['zona']: (int(r['n']), int(r['conocidos']), int(r['pagados'])) for r in rows}
            self.assertEqual(counts('territorio_anual'),
                             {'ANTIOQUIA': (100, 100, 100), 'VALLE DEL CAUCA': (101, 0, 0)})
            self.assertEqual(counts('territorio_tramos'),
                             {'ANTIOQUIA': (100, 100, 100), 'NACIONAL': (300, 199, 100)})

    def test_weighting_requires_known_states_in_each_stratum(self):
        reference = [{'anio': '2025', 'conocidos': '10'}]
        with self.assertRaises(AssertionError):
            weighted_rate([], reference, 'anio')
        with self.assertRaises(AssertionError):
            weighted_rate([{'anio': '2025', 'conocidos': '0', 'pagados': '0'}], reference, 'anio')
        self.assertEqual(weighted_rate([{'anio': '2025', 'conocidos': '5', 'pagados': '3'}],
                                       reference, 'anio'), .6)
