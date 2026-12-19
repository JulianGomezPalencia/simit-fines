# Multas SIMIT 2019–2025 | Pago registrado en Colombia

**Pregunta.** ¿En qué grupos conviene revisar primero la cobertura y comparabilidad del estado de pago? Para un equipo de seguimiento, priorizaría los segmentos de mayor volumen y compararía primero cohortes con antigüedad semejante.

![Pago registrado por año de imposición y rango del valor. Baja de 66,3% en 2019 a 46,1% en 2025; en 2025 se registra 51,62% en el tramo de 250 a menos de 500 mil COP y 29,37% en el de un millón o más.](img/pago-registrado.png)

- **55,51%** con pago registrado (17.673.841 de 31.839.717 filas con estado conocido). Al acotar a multas de 2019–2023, la proporción sube a **59,31%** (20.256.663 filas).
- **414.060 → 604.043 COP** de mediana nominal positiva entre 2019 y 2025. Dentro de la cohorte de **2025**, el tramo de 250 a menos de 500 mil registra **51,62%** (109.849 de 212.809), y el de un millón o más, **29,37%** (430.184 de 1.464.465).
- **Antioquia y Bogotá D. C.** concentran 14,38 millones de filas. El pago registrado es 45,12% y 71,40%, respectivamente. Revisaría primero la mezcla de vigencias y rangos de valor de estas jurisdicciones antes de interpretar la brecha.

La exportación captura un estado en un solo corte. La fecha de pago, el dinero efectivamente recaudado y la exposición poblacional o vehicular quedan fuera de los datos. Las diferencias pueden reflejar tiempo de seguimiento, mezcla y calidad del reporte. Los montos son nominales.

[¿Qué cambia si se filtran placas y duplicados?](docs/metodo.md) La tasa pasa de 55,51% a 56,16%. El análisis principal conserva todas las filas porque la fuente carece de un identificador único de multa.

## Reproducir

```bash
bash verify.sh                        # Python 3 estándar; usa solo los agregados
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build.py /ruta/al/archivo.csv    # descarga CSV oficial por separado (~2,2 GB)
bash verify.sh
pip install -r requirements-viz.txt
python -m unittest test_plot          # verifica las series por cohorte
python plot.py
```

[Fuente oficial de la Federación Colombiana de Municipios](https://www.datos.gov.co/Funci-n-p-blica/Historial-de-Multas-reportados-en-el-SIMIT-FCM/72nf-y4v3) · [Método, conciliación y lectura](docs/metodo.md) · [Agregados](data/aggregates/)

## English summary

Colombia's SIMIT export records payment for 55.51% of 31.84 million traffic fine records issued in 2019–2025. Rates vary by issue year, nominal fine amount and department. Compare equal-follow-up cohorts before interpreting these gaps. The repository contains a DuckDB build, aggregate-only outputs and offline checks.
