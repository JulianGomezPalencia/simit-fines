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


def plot_cohorts():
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
    axes[0].set_title('Año de imposición · distinto tiempo de seguimiento', loc='left', weight='bold', pad=12)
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
    fig.savefig(ROOT / 'img/pago-por-cohorte.png', dpi=165)


def plot_review():
    rows = [r for r in read('rangos') if r['anio'] == '2025']
    rows.sort(key=lambda r: int(r['conocidos']) - int(r['pagados']), reverse=True)
    background, ink, teal = '#f7f7ef', '#142b2a', '#00685b'
    fig, ax = plt.subplots(figsize=(10, 4.5), facecolor=background)
    fig.subplots_adjust(left=.23, right=.66, top=.69, bottom=.22)
    ax.set_facecolor(background)
    ax.spines[:].set_visible(False)
    fmt = lambda n: f'{n:,}'.replace(',', '.')
    labels = [r['tramo'].split(': ', 1)[1] for r in rows]
    unpaid = [int(r['conocidos']) - int(r['pagados']) for r in rows]
    ax.barh(labels, unpaid, height=.54, color=teal)
    ax.invert_yaxis()
    ax.set_xlim(0, 2_700_000)
    ax.set_xticks([])
    ax.tick_params(axis='y', length=0, pad=12, labelsize=11, colors=ink)
    for y, (row, n) in enumerate(zip(rows, unpaid)):
        known, paid = int(row['conocidos']), int(row['pagados'])
        rate = f'{paid / known:.2%}'.replace('.', ',') if known else 'Sin datos'
        ax.text(n + 45_000, y, fmt(n), va='center', color=ink, fontsize=11)
        ax.text(1.16, y, f'{rate}  ({fmt(paid)} / {fmt(known)})',
                transform=ax.get_yaxis_transform(), va='center', color=ink, fontsize=10)
    fig.text(.06, .92, 'La mayor carga de revisión está entre 500 mil y 1 millón',
             fontsize=17, weight='bold', color=ink)
    fig.text(.06, .835, 'SIMIT · Colombia · Comparendos de 2025 · Montos nominales positivos',
             fontsize=11, color=ink)
    fig.text(.23, .73, 'Filas sin pago registrado', fontsize=10, weight='bold', color=ink)
    fig.text(.73, .73, 'Pago registrado', fontsize=10, weight='bold', color=ink)
    fig.text(.06, .095, 'Tasa = pagados / estados conocidos. Fuente: FCM · Exportación del 28 oct 2026.',
             fontsize=10, color=ink)
    fig.savefig(ROOT / 'img/pago-registrado.png', dpi=165)


def plot_territories():
    volumes = sorted(((int(r['conocidos']) - int(r['pagados']), r['zona'])
                      for r in read('territorio')), reverse=True)
    total = sum(n for n, _ in volumes)
    share = sum(n for n, _ in volumes[:2]) / total
    names = {'BOGOTA D.C.': 'Bogotá D. C.', 'VALLE DEL CAUCA': 'Valle del Cauca',
             'ATLANTICO': 'Atlántico', 'BOLIVAR': 'Bolívar'}
    ink, bg = '#142b2a', '#f7f7ef'
    fig, ax = plt.subplots(figsize=(10, 4.5), facecolor=bg)
    fig.subplots_adjust(left=.25, right=.84, top=.74, bottom=.16)
    ax.set_axis_off()
    for y, (count, zone) in enumerate(volumes[:5]):
        ax.barh(y, count, height=.58, color='#00766b' if y < 2 else '#96aaa6')
        ax.text(-.025, y, names.get(zone, zone.title()), ha='right', va='center',
                transform=ax.get_yaxis_transform(), fontsize=12, color=ink)
        ax.annotate(f'{count:,}'.replace(',', '.'), (count, y), xytext=(8, 0),
                    textcoords='offset points', va='center', fontsize=12, color=ink)
    ax.invert_yaxis()
    pct = f'{share:.2%}'.replace('.', ',')
    fig.text(.055, .88, f'Dos jurisdicciones reúnen el {pct} de las filas sin pago registrado',
             color=ink, weight='bold', fontsize=16)
    fig.text(.055, .79, 'Cinco mayores volúmenes por jurisdicción · Colombia · 2019–2025',
             color=ink, fontsize=11)
    fig.text(.055, .06, 'Fuente: FCM · SIMIT · Exportación del 28 oct 2026. Cada fila representa un registro reportado.',
             color=ink, fontsize=10)
    fig.savefig(ROOT / 'img/prioridad-territorial.png', dpi=165)


def main():
    plot_territories()
    plot_review()
    plot_cohorts()


if __name__ == '__main__':
    main()
