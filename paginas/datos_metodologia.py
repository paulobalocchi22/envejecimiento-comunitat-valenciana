"""Página 1: el proyecto, sus datos y su metodología."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import INK, NEUTRO, cargar_csv, config_grafico, num, plantilla, tabla_html

feat = cargar_csv("v_features.csv", dtype={"cod_ine": str})
metricas = cargar_csv("metricas_k.csv")

poblacion = feat["pob_total"].sum()
mayores = feat["pob_65"].sum()
mayores_universo = feat.loc[feat["en_universo"] == 1, "pob_65"].sum()
plazas = feat["plazas_residenciales"].sum() + feat["plazas_dia"].sum()
cobertura = 100 * plazas / feat["pob_65_2025"].sum()

# ---------------------------------------------------------------------------
# Portada
# ---------------------------------------------------------------------------
st.markdown("# Envejecer en la Comunitat Valenciana")
st.markdown(
    '<p class="subtitulo-portada">Dónde viven los mayores más vulnerables y si las residencias están donde se necesitan. '
    "Un análisis exploratorio con machine learning.</p>"
    '<p class="entradilla">Uno de cada cinco habitantes tiene 65 años o más. Este proyecto agrupa los municipios '
    "según la vulnerabilidad de sus mayores (edad muy avanzada, ingresos bajos y vivir sin pareja) y compara esos "
    "perfiles con la oferta de residencias y centros de día.</p>",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="cifras">
  <div class="cifra"><div class="valor">{num(mayores)}</div>
    <div class="etiqueta">personas de 65 años o más en 2024, el {num(100 * mayores / poblacion, 1)}% de la población</div></div>
  <div class="cifra"><div class="valor">336</div>
    <div class="etiqueta">municipios analizados, donde vive el {num(100 * mayores_universo / mayores, 1)}% de los mayores</div></div>
  <div class="cifra"><div class="valor">{num(plazas)}</div>
    <div class="etiqueta">plazas en residencias y centros de día registrados</div></div>
  <div class="cifra"><div class="valor">{num(cobertura, 2)}</div>
    <div class="etiqueta">plazas por cada 100 personas mayores (2025)</div></div>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Preguntas
# ---------------------------------------------------------------------------
st.markdown("## Qué pregunta responde")
st.markdown(
    """
<div class="texto">

1. **¿Dónde se concentran las personas mayores más vulnerables en la Comunitat Valenciana, y qué perfiles de municipio hay?**
2. **¿Cómo se reparte entre esos perfiles la oferta de residencias y centros de día?**
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
st.markdown("## Datos")
fuentes = pd.DataFrame(
    [
        ["INE, Censo Anual de Población", "Población por edad, sexo y nacionalidad", "2024 (2025 para la oferta)", "542 municipios"],
        ["INE, Atlas de Distribución de Renta de los Hogares", "% de mayores de 65 con ingresos por debajo del 60% de la mediana", "2024", "336 municipios"],
        ["INE, población por estado civil", "Mayores de 75 por estado civil", "2024", "399 municipios (500 habitantes o más)"],
        ["Generalitat Valenciana, registro de centros de servicios sociales", "Residencias y centros de día con sus plazas autorizadas", "2026", "480 centros"],
        ["Institut Cartogràfic Valencià", "Límites municipales", "Vigente", "542 municipios"],
    ],
    columns=["Fuente", "Qué aporta", "Año", "Cobertura"],
)
tabla_html(fuentes)
st.markdown(
    '<p class="nota">El análisis de perfiles se limita a los 336 municipios con dato de renta de los mayores. '
    "Los 206 restantes son pueblos pequeños (unos 90 mayores de mediana) y aparecen en gris en el mapa.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Cómo se hizo
# ---------------------------------------------------------------------------
st.markdown("## Cómo se hizo")
pasos = [
    ("Carga y control de calidad en SQL Server",
     "Cinco tablas con los datos originales (más de 1,1 millones de filas), ocho vistas que limpian, convierten y "
     "calculan las variables de cada municipio, y 27 controles automáticos que comparan cada resultado con su valor esperado."),
    ("Análisis exploratorio en Python",
     "Distribuciones, valores extremos y correlaciones de las cuatro variables. Ninguna pareja supera una correlación de 0,45, "
     "así que las cuatro aportan información distinta."),
    ("Segmentación con K-Means",
     "Variables estandarizadas para que pesen lo mismo, comparación de 2 a 8 grupos y pruebas de estabilidad."),
    ("Oferta de recursos",
     "Presencia de residencias y centros de día por municipio, comparada con la esperable por su tamaño, y plazas por cada 100 mayores en cada comarca."),
    ("Visualización",
     "Esta aplicación, construida con Streamlit, Folium y Plotly a partir de los resultados exportados."),
]
st.markdown(
    "".join(
        f'<div class="paso"><span class="n">{i}</span><span class="t">{t}</span><span class="d">{d}</span></div>'
        for i, (t, d) in enumerate(pasos, start=1)
    ),
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Variables
# ---------------------------------------------------------------------------
st.markdown("## Detalles técnicos")
st.markdown('<p class="nota">Para quien quiera profundizar: cómo se eligieron las variables, el número de perfiles y cómo se comprobó que el resultado es estable.</p>', unsafe_allow_html=True)
with st.expander("Las cuatro variables del modelo"):
    variables = pd.DataFrame(
        [
            ["Envejecimiento", "% de la población con 65 años o más", "Peso de los mayores en el municipio"],
            ["Longevidad", "Mayores de 80 por cada 100 mayores de 65", "Edades con más necesidad de apoyo y dependencia"],
            ["Ingresos bajos", "% de mayores de 65 con ingresos por debajo del 60% de la mediana", "Vulnerabilidad económica (ingresos relativos, no pobreza oficial)"],
            ["Sin pareja", "% de mayores de 75 viudos, solteros, divorciados o separados", "Riesgo de vivir solo (no mide convivencia real)"],
        ],
        columns=["Dimensión", "Cómo se mide", "Qué aporta"],
    )
    tabla_html(variables)
    st.markdown(
        '<p class="nota">Quedan fuera del modelo, y se usan solo para describir los perfiles, el % de mayores extranjeros, '
        "el sexo y el tamaño del municipio. La oferta de recursos tampoco entra: si entrara, después no se podría comparar "
        "la oferta con los perfiles sin caer en un razonamiento circular.</p>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Elección de K
# ---------------------------------------------------------------------------
with st.expander("Cuántos perfiles y por qué 4"):
    st.markdown(
        '<div class="texto">Se compararon de 2 a 8 grupos. La silueta favorece ligeramente 3 grupos (0,273 frente a 0,246) '
        "y la curva del codo se suaviza a partir de 4. Se eligieron <b>4 perfiles</b> porque separan "
        "la dimensión económica: con 3, el grupo mayoritario mezclaba municipios con pocos y con muchos mayores con ingresos "
        "bajos, y en él estaba el 70% de los mayores con ingresos bajos. El perfil más pequeño tiene 18 municipios, por encima del mínimo "
        "fijado (5%).</div>",
        unsafe_allow_html=True,
    )


    def grafico_k(columna, titulo, formato):
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=metricas["K"], y=metricas[columna], mode="lines+markers",
            line=dict(color=NEUTRO, width=2), marker=dict(size=8, color=NEUTRO, line=dict(color="white", width=2)),
            hovertemplate="K = %{x}<br>" + titulo + ": %{y:" + formato + "}<extra></extra>",
        ))
        elegido = metricas[metricas["K"] == 4]
        fig.add_trace(go.Scatter(
            x=elegido["K"], y=elegido[columna], mode="markers+text",
            marker=dict(size=13, color=INK, line=dict(color="white", width=2)),
            text=["K = 4"], textposition="top right", textfont=dict(color=INK, size=13),
            hoverinfo="skip",
        ))
        plantilla(fig, alto=300, titulo=titulo)
        fig.update_xaxes(dtick=1, title=dict(text="Número de grupos (K)", font=dict(size=12)))
        return fig


    c1, c2 = st.columns(2, gap="large")
    c1.plotly_chart(grafico_k("inercia", "Inercia (método del codo)", ".1f"), config=config_grafico(), width="stretch")
    c2.plotly_chart(grafico_k("silueta", "Silueta media", ".3f"), config=config_grafico(), width="stretch")
    st.markdown(
        '<p class="nota">Una silueta de 0,25 indica una estructura débil: los municipios forman un continuo y los perfiles '
        "son una segmentación útil, no grupos naturales nítidos.</p>",
        unsafe_allow_html=True,
    )

with st.expander("Estabilidad del modelo"):
    st.markdown(
        '<div class="texto">Se repitió el K-Means cambiando las condiciones, para comprobar que los perfiles no dependen '
        "de una decisión concreta. En todas las pruebas, al menos 9 de cada 10 municipios mantienen su perfil.</div>",
        unsafe_allow_html=True,
    )
    robustez = pd.DataFrame(
        [
            ["RobustScaler en lugar de StandardScaler (escala con la mediana y el rango intercuartílico)", "90%"],
            ["Sin los 37 municipios con menos de 300 mayores", "93%"],
            ["20 repeticiones cambiando la semilla aleatoria (random_state de 0 a 19)", "97% de media (mínimo 94%)"],
            ["Estado civil sin los casos «no consta»", "93%"],
        ],
        columns=["Prueba", "Municipios que mantienen su perfil"],
    )
    tabla_html(robustez)

# ---------------------------------------------------------------------------
# Límites
# ---------------------------------------------------------------------------
st.markdown("## Límites")
st.markdown(
    """
<div class="texto">

- **Datos agregados por municipio.** Sabemos qué porcentaje de los mayores de cada municipio tiene ingresos bajos, pero no quiénes son. Por eso no se pueden cruzar rasgos de personas: por ejemplo, no sabemos si en los pueblos de jubilados extranjeros los mayores con ingresos bajos son los extranjeros o los españoles.
- **Ingresos relativos y de origen fiscal.** Mide ingresos, no patrimonio, y no es la tasa oficial de pobreza. No se sabe si recoge bien los ingresos de los residentes extranjeros.
- **Estado civil no es convivencia.** Una viuda puede vivir con su familia; una pareja de hecho figura como soltera.
- **Solo residencias y centros de día.** La oferta no incluye la atención a domicilio (ayuda a domicilio, teleasistencia), y las plazas son las autorizadas, no las libres ni las públicas.
- **El municipio no es el área real de uso** de los centros: los mayores pueden usar centros de municipios vecinos. 
- **Los 206 municipios más pequeños**, que también son los más envejecidos, quedan fuera del modelo por falta de dato de renta.
</div>
""",
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="nota">Código, consultas SQL y cuadernos de análisis: repositorio del proyecto en GitHub.</p>',
    unsafe_allow_html=True,
)
