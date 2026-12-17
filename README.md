# Envejecer en la Comunitat Valenciana

**Análisis exploratorio con machine learning de la vulnerabilidad de las personas mayores y de la oferta de residencias y centros de día en los 542 municipios de la Comunitat Valenciana.**

Proyecto final del bootcamp de Data Analyst de Neoland (diciembre de 2026).

🏆 **Proyecto seleccionado para presentarse en el Showtime de Neoland (18 de diciembre de 2026).**

**App interactiva:** [envejecimiento-cv.streamlit.app](https://envejecimiento-cv.streamlit.app/)

_Si la app lleva tiempo sin visitas, aparecerá dormida: pulsa el botón para despertarla y espera unos segundos._

![Portada de la aplicación](docs/img/portada.png)

> **In English:** exploratory analysis of ageing in the 542 municipalities of the Valencian Community (Spain). Public data from INE and the regional government are cleaned and validated in SQL Server, municipalities are segmented with K-Means into four ageing and vulnerability profiles, and the profiles are compared with the supply of care homes and day centres. Results are presented in an interactive Streamlit app with a Folium map.

---

## Preguntas

1. ¿Qué perfiles territoriales de envejecimiento y vulnerabilidad de las personas mayores hay en la Comunitat Valenciana?
2. ¿Cómo se reparte entre esos perfiles la oferta de residencias y centros de día?

## Resultados principales

![Mapa de perfiles](docs/img/mapa.png)

Los municipios se agrupan en **cuatro perfiles**:

| Perfil | Municipios | % de los mayores | Rasgos |
|---|---|---|---|
| 🔵 Azul: poco envejecido · poca pobreza | 123 | 50% | València, Castelló y su entorno; el grupo menos envejecido y con menos mayores con ingresos bajos |
| 🟢 Verde: envejecido · poca pobreza · más soledad | 91 | 7% | Pueblos pequeños con los mayores de más edad y más viudedad |
| 🟡 Amarillo: envejecimiento medio · más pobreza | 104 | 40% | Alacant, Elx, Torrevieja, Orihuela, Gandia; reúne a la mitad de los mayores con ingresos bajos de la Comunitat |
| 🟣 Violeta: muy envejecido · poca soledad · extranjeros | 18 | 3% | Uno de cada tres habitantes tiene 65 años o más; en 14 de ellos, la mayoría de los mayores son extranjeros |

- **Los mayores con ingresos bajos se concentran en la provincia de Alicante**, que es también la que tiene menos plazas por cada 100 mayores (2,55, frente a 3,57 en Castelló y 3,73 en València).
- **El tamaño del municipio explica casi toda la presencia de centros.** Descontado el tamaño, solo el perfil violeta tiene claramente menos: 1 de 18 municipios con residencia o centro de día, cuando se esperarían unos 8.
- **13 municipios quedan señalados para revisión**: muchos mayores con ingresos bajos, 1.000 o más mayores, ningún centro y una comarca con pocas plazas por mayor.

## Datos

| Fuente | Qué aporta | Año |
|---|---|---|
| INE, Censo Anual de Población (tabla 68535) | Población por municipio, edad, sexo y nacionalidad | 2024 y 2025 |
| INE, Atlas de Distribución de Renta de los Hogares | % de mayores de 65 con ingresos por debajo del 60% de la mediana | 2024 |
| INE, población por estado civil (tabla 76306) | Mayores de 75 por estado civil | 2024 |
| Generalitat Valenciana, registro de centros de servicios sociales | Residencias y centros de día con sus plazas autorizadas | 2026 |
| Institut Cartogràfic Valencià | Límites municipales | Vigente |

El análisis de perfiles cubre los **336 municipios con dato de ingresos de los mayores**, donde vive el 97,9% de los mayores de la Comunitat.

## Metodología

1. **Carga y control de calidad en SQL Server.** Cinco tablas con los datos originales (más de 1,1 millones de filas), ocho vistas que limpian, convierten y calculan las variables de cada municipio, y 27 controles automáticos que comparan cada resultado con su valor esperado.
2. **Análisis exploratorio en Python.** Distribuciones, valores extremos y correlaciones (ninguna pareja de variables supera 0,45).
3. **Segmentación con K-Means** sobre cuatro variables estandarizadas: % de población de 65 o más, mayores de 80 por cada 100 de 65, % de mayores con ingresos bajos y % de mayores de 75 sin pareja. Se compararon de 2 a 8 grupos con el método del codo y la silueta; se eligieron 4 porque separan la dimensión económica. Pruebas de estabilidad (otro escalado, sin municipios pequeños, 20 semillas): al menos 9 de cada 10 municipios mantienen su perfil.
4. **Oferta de recursos.** Presencia de centros comparada con la esperable por el tamaño del municipio, y plazas por cada 100 mayores a nivel de comarca.
5. **Visualización** en una app de Streamlit con mapa de Folium y gráficos de Plotly.

**Tecnologías:** SQL Server (T-SQL), Python (pandas, scikit-learn, GeoPandas), Folium, Plotly, Streamlit.

## Estructura del repositorio

```
├── app.py                    # Punto de entrada de la app de Streamlit
├── utils.py                  # Colores, textos, carga de datos y estilo
├── paginas/                  # Las dos páginas de la app
├── .streamlit/config.toml    # Tema visual
├── requirements.txt
├── sql/
│   ├── 01_crear_base_y_tablas.sql
│   ├── 02_vistas.sql
│   └── 03_control_calidad.sql
├── Notebooks/
│   ├── 01_creacion_tablas.ipynb   # Carga de los CSV en SQL Server
│   ├── 02_analisis_kmeans.ipynb   # EDA, K-Means, robustez y oferta
│   └── 03_mapa.ipynb              # Preparación de los ficheros de la app
├── data/                     # Datos procesados que usa la app
└── docs/img/                 # Capturas para este README
```

## Cómo ejecutarlo

**En línea:** [envejecimiento-cv.streamlit.app](https://envejecimiento-cv.streamlit.app/)

**Solo la app, en local** (los datos procesados están incluidos):

```
pip install -r requirements.txt
streamlit run app.py
```

**Todo el proceso desde los datos originales:**

1. Descargar en `data/` los ficheros del INE que no se incluyen por tamaño: Censo Anual de Población de la Comunitat Valenciana (`Censo_CV_filtrado.csv`), estado civil (`Estado_civil_76306_CV.csv`) y renta de los mayores por provincia (`renta_mayores_ALICANTE.csv`, `renta_mayores_CASTELLON.csv`, `renta_mayores_VALENCIA.csv`).
2. Ejecutar `sql/01_crear_base_y_tablas.sql` en SQL Server.
3. Ejecutar `Notebooks/01_creacion_tablas.ipynb` para cargar los datos.
4. Ejecutar `sql/02_vistas.sql` y `sql/03_control_calidad.sql` (los 27 controles deben salir `OK`).
5. Ejecutar `Notebooks/02_analisis_kmeans.ipynb` y `Notebooks/03_mapa.ipynb`.
6. `streamlit run app.py`

## Límites

- **Datos agregados por municipio:** se conoce qué porcentaje de los mayores de cada municipio tiene ingresos bajos, pero no quiénes son.
- **Ingresos relativos y de origen fiscal:** no es la tasa oficial de pobreza.
- **Solo residencias y centros de día:** no incluye la atención a domicilio; las plazas son las autorizadas, no las libres ni las públicas.
- **206 municipios pequeños** quedan fuera del modelo por falta de dato de ingresos de sus mayores (el 2% de los mayores).

## Autor

**Paulo Balocchi**, geógrafo y Data Analyst.
