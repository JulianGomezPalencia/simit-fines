"""Comprueba las cohortes de la figura con las dependencias de visualización."""
import unittest
from unittest.mock import patch

from matplotlib.figure import Figure

import plot


class PaymentPlotTest(unittest.TestCase):
    def test_amount_bands_compare_rates_within_year(self):
        with patch.object(Figure, 'savefig', autospec=True) as save:
            plot.main()
            figure = save.call_args.args[0]
        self.addCleanup(plot.plt.close, figure)
        panel = figure.axes[1]
        years = [row['anio'] for row in plot.read('anual')]
        rows = plot.read('rangos')
        series = {line.get_label(): line for line in panel.lines}
        for band in {row['tramo'] for row in rows}:
            with self.subTest(band=band):
                values = {row['anio']: int(row['pagados']) / int(row['conocidos'])
                          for row in rows if row['tramo'] == band}
                label = band.split(': ', 1)[1]
                self.assertIn(label, series)
                line = series[label]
                self.assertEqual(list(line.get_xdata()), years)
                self.assertEqual(list(line.get_ydata()), [values[year] for year in years])

    def test_readme_uses_same_cohort_and_method_describes_shift(self):
        readme = (plot.ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertRegex(readme, r'(?m)^- .*cohorte de \*\*2025\*\*.*51,62%.*29,37%')
        annual = [int(row['pagados']) / int(row['conocidos']) for row in plot.read('anual')]
        endpoints = [f'{rate:.1%}'.replace('.', ',') for rate in (annual[0], annual[-1])]
        alt = next(line for line in readme.splitlines() if line.startswith('!['))
        for endpoint in endpoints:
            self.assertIn(endpoint, alt)
        method = (plot.ROOT / 'docs/metodo.md').read_text(encoding='utf-8')
        for count in ('3.208.531', '140.963', '990.081', '3.789.470'):
            self.assertIn(count, method)


if __name__ == '__main__':
    unittest.main()
