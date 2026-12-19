"""Regenera la figura del README a partir de tablas agregadas."""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / 'data/aggregates' / f'{name}.csv').open(encoding='utf-8', newline='') as source:
        return list(csv.DictReader(source))


def main():
    years = read('anual')
    rates_by_band = defaultdict(dict)
    for row in read('rangos'):
        known = int(row['conocidos'])
        rates_by_band[row['tramo']][row['anio']] = int(row['pagados']) / known if known else float('nan')
    year_labels = [row['anio'] for row in years]
    background, ink = '#f7f7ef', '#142b2a'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': ink, 'axes.labelcolor': ink,
                         'xtick.color': ink, 'ytick.color': ink})
    fig, axes = plt.subplots(2, 1, figsize=(9, 8), facecolor=background)
    fig.subplots_adjust(top=.80, bottom=.24, left=.13, right=.94, hspace=.68)
    fig.text(.13, .94, 'El pago registrado varía por vigencia y monto', size=19, weight='bold')
    fig.text(.13, .895, 'SIMIT · Colombia · Comparendos de 2019–2025', size=12)
    rates = [int(row['pagados']) / int(row['conocidos']) for row in years]
    for ax in axes:
        ax.set_facecolor(background)
        ax.spines[['left', 'right', 'top', 'bottom']].set_visible(False)
        ax.set_ylim(0, .80)
        ax.set_yticks([0, .2, .4, .6, .8], labels=['0%', '20%', '40%', '60%', '80%'])
        ax.grid(axis='y', color='#d6dfd9', zorder=0)
        ax.tick_params(length=0, pad=7)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0].set_title('Año de imposición', loc='left', weight='bold', pad=12)
    axes[0].plot(year_labels, rates, color='#00685b', marker='o', lw=2.5)
    for i, value in enumerate(rates):
        axes[0].text(i, value + .045, f'{value:.1%}'.replace('.', ','), ha='center', fontsize=9)
    axes[1].set_title('Rangos de valor nominal por año de imposición (COP)',
                      loc='left', weight='bold', pad=12)
    axes[1].set_ylim(0, 1)
    axes[1].set_yticks([0, .25, .5, .75, 1])
    colors = ('#00685b', '#355789', '#84527c', '#99521f')
    markers = ('o', 's', '^', 'D')
    for (band, rates), color, marker in zip(sorted(rates_by_band.items()), colors, markers):
        label = band.split(': ', 1)[1]
        axes[1].plot(year_labels, [rates.get(year, float('nan')) for year in year_labels],
                     label=label, color=color, marker=marker, lw=2)
    axes[1].legend(loc='upper center', bbox_to_anchor=(.5, -.21), ncols=2, frameon=False)
    fig.text(.13, .067, 'Denominador: estado de pago conocido. Rangos: solo montos positivos.\n'
                        'Fuente: Federación Colombiana de Municipios · Exportación del 28 oct 2026.', size=10)
    fig.savefig(ROOT / 'img/pago-registrado.png', dpi=165)


if __name__ == '__main__':
    main()
