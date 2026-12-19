# Fuente, población y conciliación

La Federación Colombiana de Municipios publica *Historial de Multas reportados en el SIMIT - FCM*, conjunto 72nf-y4v3. La ficha indica cobertura de imposición del 1 de enero de 2019 al 31 de diciembre de 2025. Los metadatos oficiales listan actualización de filas el 23 de septiembre de 2026 UTC. El nombre del archivo local analizado identifica la exportación del 28 de octubre de 2026. Esa fecha de exportación no establece una fecha exacta de corte del estado de pago. El portal puede ofrecer una revisión distinta y los controles de cifras están anclados a la copia analizada. [Ficha](https://www.datos.gov.co/Funci-n-p-blica/Historial-de-Multas-reportados-en-el-SIMIT-FCM/72nf-y4v3), [metadatos](https://www.datos.gov.co/api/views/72nf-y4v3.json).

**Unidad.** Fila de comparendo reportado. El esquema disponible carece de una clave única de comparendo. No se deduplica por coincidencia de los campos conservados, pues dos comparendos pueden compartir fecha, lugar y valor. La placa se omite en la proyección de lectura a DuckDB y queda fuera de la tabla de trabajo y de los resultados. No se exportan filas individuales.

## Reglas

- **Lectura.** CSV UTF-8, coma, comillas dobles, campos como texto. La vista de lectura se consulta con 768 MB de memoria configurada para DuckDB y dos hilos. El directorio temporal de trabajo se elimina al terminar.
- **Periodo.** Fecha de multa válida, ISO o día/mes/año; año de imposición de 2019 a 2025. VIGENCIA se usa como control. Ninguna fecha inválida, fila fuera del periodo ni discrepancia de vigencia en esta copia.
- **Pago.** Recorte de espacios, normalización Unicode y mayúsculas. SI/SÍ → 1, NO → 0. El resto se cuenta como desconocido. El denominador de la tasa son estados conocidos. En este corte los 31.839.717 estados son conocidos.
- **Valor.** Pesos enteros con comas como separadores de miles cuando el patrón es válido. De 31.839.717 montos, 202.152 valores no positivos se conservan en la tasa general y se excluyen de medianas, tramos y correlación. Quedan 31.637.565 valores positivos y ningún formato inválido.
- **Lugar.** Se recortan espacios y normalizan mayúsculas del departamento. Ciudad solo aporta un conteo de faltantes. Se publican departamentos con volumen suficiente y se agrupan las categorías menores a 100. Si el grupo combinado queda por debajo de 100 filas, se omite. Su diferencia con el total nacional permite detectar que hay un remanente. Ningún departamento ni ciudad faltante en esta copia. Los departamentos publicados suman el universo analizado.

## Lectura para seguimiento

### Sensibilidad histórica al filtrado de filas

| Población | Filas | Con pago | Proporción |
|---|---:|---:|---:|
| Todas las filas de 2019–2025 | 31.839.717 | 17.673.841 | 55,51% |
| Con placa válida y sin duplicados exactos | 30.952.671 | 17.383.255 | 56,16% |

La primera fila es el indicador que reproduce este repositorio. Mide el estado de pago de los registros publicados. La segunda proviene de una tabulación previa del mismo archivo. El filtro de validez de placa retiró 129.821 filas y dejó 31.709.896. Al conservar una sola copia por grupo de filas idénticas se retiraron otras 757.225. De las 887.046 filas excluidas en conjunto, 290.586 tenían pago registrado (32,76%). Su menor proporción de pago explica el aumento de 0,65 puntos porcentuales al retirarlas.

El proceso público prescinde de la placa y no reconstruye el segundo filtro. Sin un identificador único de multa, dos filas idénticas pueden representar hechos distintos. Por eso se informa la sensibilidad a esa decisión y se evita interpretar el total como un conteo de infracciones únicas.

### Valor y composición

Al restringir a valores positivos, la proporción con pago es 55,50%. La mediana nominal pasa de 414.060 COP en 2019 a 604.043 COP en 2025. La correlación de Pearson entre valor y pago es −0,080129, una asociación lineal débil entre los registros con monto positivo y estado conocido.

Entre 2022 y 2023, el tramo de 250 a menos de 500 mil COP baja de 3.208.531 a 140.963 filas y el de 500 mil a menos de un millón sube de 990.081 a 3.789.470. El tramo de un millón o más aumenta de 17.200 a 1.307.069. Los agregados muestran el cambio de composición y no permiten atribuirle una causa.

El tramo de un millón o más pasa de 19.894 de 3.558.712 valores positivos en 2019 a 1.464.465 de 6.002.100 en 2025. El cambio de composición motiva comparar tasas dentro de rangos y vigencias, además de considerar inflación para comparaciones de valor real. La tabla de rangos permite esa comparación nacional sin divulgar registros.

| Cohortes incluidas | Filas con estado conocido | Pago registrado | Correlación valor–pago |
|---|---:|---:|---:|
| 2019–2023 | 20.256.663 | 59,31% | −0,076 |
| 2019–2024 | 25.799.670 | 57,71% | −0,078 |
| 2019–2025 | 31.839.717 | 55,51% | −0,080 |

Quitar cohortes recientes modifica antigüedad y composición simultáneamente. Esta sensibilidad no identifica el efecto del tiempo. Para evaluar pagos a 90 o 180 días, harían falta fecha de pago, fecha de observación y cohortes con el mismo seguimiento.

### Prioridad territorial y cobertura

Se ordenan las jurisdicciones por estados conocidos menos pagados. Antioquia aporta 4.721.071 filas, Valle del Cauca 2.662.974 y Bogotá D. C. 1.651.431. Las dos primeras cubren 7.384.045 de 14.165.876 (52,13%). Este objetivo mide alcance de revisión. Para detectar vacíos, las primeras consultas serían por Amazonas (solo 2023–2025) y Guainía (sin filas en 2021). Una vigencia ausente puede reflejar falta de reporte. La Guajira queda por debajo del 16% en las siete vigencias, lo que justifica revisar cómo y cuándo se actualizan sus estados.

| Universo y pesos | Antioquia | Bogotá D. C. | Brecha (puntos) |
|---|---:|---:|---:|
| 2019–2025, tasas brutas | 45,12% | 71,40% | 26,28 |
| 2019–2025, pesos nacionales por vigencia | 45,45% | 71,10% | 25,65 |
| 2025, montos positivos, tasas brutas | 39,15% | 65,35% | 26,21 |
| 2025, montos positivos, pesos nacionales por tramo | 39,18% | 61,95% | 22,76 |

Para cada ejercicio, se multiplica la tasa local de cada estrato por su peso nacional (estados conocidos del estrato sobre el total conocido elegible) y se suman los productos. Se requiere cobertura de todos los estratos con peso positivo. Las brechas se calculan antes de redondear. En el tramo de 500 mil a menos de un millón, Antioquia registra 41,66% y Bogotá 69,34%. Los ajustes describen diferencias de composición. Siguen pendientes la antigüedad dentro del año, el tipo de infracción y las prácticas de reporte.

Bogotá reúne 28.529 de 37.947 montos no positivos nacionales de 2025 (75,18%). Son 3,26% de sus filas frente a 0,06% en Antioquia. El corte tiene cero importes inválidos. Se conservan en el indicador general y se separan en el cruce. Conviene comprobar el diccionario de estados y el significado de esos valores con los organismos antes de cambiar el denominador. Las tasas miden estados registrados y el volumen dimensiona una revisión de calidad.

[Gráfico secundario por cohorte de imposición](../img/pago-por-cohorte.png). Las cohortes tienen distinto tiempo de seguimiento. Las bandas usan valores nominales, por lo que un reajuste puede mover una misma infracción entre bandas.

## Salidas

| Archivo | Grano y uso |
|---|---|
| `calidad.csv` | Una fila. Entrada = periodo + fuera de periodo + fecha inválida. |
| `anual.csv` | Año de multa. Conocidos y pagados para cada cohorte; mediana solo con valor positivo. |
| `rangos.csv` | Año × banda de valor nominal positivo. Las bandas suman los valores válidos de cada año. |
| `territorio.csv` | Departamento reportado. Suma nacional y tasas con denominador conocido. |
| `territorio_anual.csv` | Seis jurisdicciones seleccionadas × vigencia. |
| `territorio_tramos.csv` | Antioquia, Bogotá D. C. y total nacional × banda de 2025. Incluye banda 0. |
| `sensibilidad.csv` | Última cohorte anual incluida. Pearson usa los pares válidos y la tasa usa estados conocidos. |

La ejecución completa sobre el CSV de 2.217.035.820 bytes reconstruyó las siete tablas. `bash verify.sh` comprueba sumas, esquemas y cifras sin abrir el CSV. `python plot.py` solo lee resultados agregados. Los cruces se limitan a grupos amplios con al menos 100 filas y publican totales de filas, estados conocidos y pagos. Las filas conocidas sin pago y las desconocidas se obtienen por diferencia.
