# Multas SIMIT 2019–2025 | Pago registrado en Colombia

Si el equipo puede revisar dos jurisdicciones, empezaría por **Antioquia y Valle del Cauca**. Juntas reúnen **7.384.045 de las 14.165.876 filas sin pago registrado (52,13%)**. Frente a revisar Antioquia y Bogotá D. C., esa selección cubre 1.011.543 filas adicionales. Si el objetivo es detectar vacíos de reporte, empezaría por Amazonas y Guainía y confirmaría cuándo reportó cada organismo.

![Antioquia y Valle del Cauca encabezan las jurisdicciones por volumen de registros sin pago.](img/prioridad-territorial.png)

De 31.839.717 filas de 2019–2025, 17.673.841 registran pago (55,51%). La brecha Bogotá–Antioquia pasa de **26,28 a 25,65 puntos** al aplicar la misma distribución nacional por vigencia. En otro ejercicio, solo para montos positivos de 2025, pasa de **26,21 a 22,76 puntos** al ponderar por tramo nominal. Revisaría con los responsables del reporte los 28.529 montos no positivos de Bogotá en 2025 y las reglas de actualización.

El corte captura estados registrados, con distinto seguimiento según la cohorte. Los conteos dimensionan la revisión. La fuente carece de fecha de pago, identificador único de multa y monto efectivamente recaudado.

## ¿Dónde se concentra el volumen en 2025?

El tramo de 500.000 a menos de un millón de pesos concentra más filas sin pago. El de un millón o más tiene la menor proporción pagada. Priorizar por volumen y priorizar por tasa llevan a decisiones distintas.

![SIMIT 2025. El tramo de 500 mil a menos de un millón COP concentra 2.073.383 filas sin pago registrado. El tramo de un millón o más tiene la menor tasa, 29,37%.](img/pago-registrado.png)

## Reproducir

```bash
bash verify.sh                        # Python 3 estándar; usa solo los agregados
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build.py /ruta/al/archivo.csv    # descarga CSV oficial por separado (~2,2 GB)
bash verify.sh
pip install -r requirements-viz.txt
python -m unittest discover          # prueba el parser, denominadores y gráficos
python plot.py
```

[Fuente oficial de la Federación Colombiana de Municipios](https://www.datos.gov.co/Funci-n-p-blica/Historial-de-Multas-reportados-en-el-SIMIT-FCM/72nf-y4v3) · [Método, conciliación y lectura](docs/metodo.md) · [Agregados](data/aggregates/)

## English summary

I analyzed 31.84 million Colombian traffic fine records in DuckDB. If a review team can cover two departments, Antioquia and Valle del Cauca account for 52.13% of records without a recorded payment. Applying common national weights by year or by 2025 fine band narrows the gap between Bogotá and Antioquia. The repository includes the aggregate tables, a reproducible build and offline checks.
