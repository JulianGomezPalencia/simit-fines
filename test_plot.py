"""Comprueba las cohortes de la figura con las dependencias de visualización."""
import unittest
from unittest.mock import patch

from matplotlib.figure import Figure

import plot


class PaymentPlotTest(unittest.TestCase):
    def test_amount_bands_compare_rates_within_year(self):
        with patch.object(Figure, 'savefig', autospec=True) as save:
            plot.plot_cohorts()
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

    def test_review_orders_bands_by_unpaid_count(self):
        with patch.object(Figure, 'savefig', autospec=True) as save:
            plot.plot_review()
            figure = save.call_args.args[0]
        self.addCleanup(plot.plt.close, figure)
        panel, = figure.axes
        self.assertEqual([bar.get_width() for bar in panel.patches],
                         [2073383, 1034281, 102960, 32806])
        labels = [text.get_text() for text in panel.texts]
        self.assertIn('50,87%  (2.146.925 / 4.220.308)', labels)
        self.assertIn('29,37%  (430.184 / 1.464.465)', labels)

    def test_territorial_priority(self):
        with patch.object(Figure, 'savefig', autospec=True) as save:
            plot.plot_territories()
            figure = save.call_args.args[0]
        self.addCleanup(plot.plt.close, figure)
        self.assertEqual([b.get_width() for b in figure.axes[0].patches[:3]],
                         [4721071, 2662974, 1651431])
        self.assertIn('52,13%', figure.texts[0].get_text())

    def test_method_describes_shift(self):
        method = (plot.ROOT / 'docs/metodo.md').read_text(encoding='utf-8')
        for count in ('3.208.531', '140.963', '990.081', '3.789.470'):
            self.assertIn(count, method)


if __name__ == '__main__':
    unittest.main()
