"""Datos, colores, textos y estilo compartidos por las dos páginas de la app."""
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"

# ---------------------------------------------------------------------------
# Colores (paleta validada para mapas: distinguible también con daltonismo)
# ---------------------------------------------------------------------------
INK = "#191919"          # texto principal
INK_2 = "#5c5c5c"        # texto secundario, ejes
GRID = "#e7e7e7"         # líneas de cuadrícula
SIN_DATO = "#d9d9d9"     # municipios sin dato de renta
ALERTA = "#c62f30"       # municipios a vigilar (siempre con su etiqueta en la leyenda)
NEUTRO = "#6b7785"       # una sola serie sin relación con los perfiles

COLORES = {0: "#1757ac", 1: "#008a17", 2: "#9887ef", 3: "#f2a600"}
NOMBRES = {
    0: "Menos envejecido, con menos mayores con ingresos bajos",
    1: "Pueblos pequeños con los mayores de más edad",
    2: "Muy envejecido, con muchos jubilados extranjeros",
    3: "Más mayores con ingresos bajos, envejecimiento medio",
}
NOMBRES_CORTOS = {0: "Menos envejecido", 1: "Pueblos longevos", 2: "Jubilados extranjeros", 3: "Ingresos bajos"}
NOMBRE_SIN_DATO = "Sin dato de renta (fuera del modelo)"

# Escala de un solo tono (claro → oscuro) para variables continuas
SECUENCIAL = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]

DESCRIPCIONES = {
    0: ("La mitad de los mayores del universo vive en estos 123 municipios, casi todos de las provincias de València "
        "y Castelló: València, Castelló, Torrent, Paterna, Sagunt y buena parte de l'Horta, la Ribera Alta y la "
        "Plana Baixa. 8 de cada 10 de sus mayores viven en ciudades de más de 20.000 habitantes. Es el grupo "
        "menos envejecido y con menos mayores con ingresos bajos, y casi no tiene mayores extranjeros. Tiene los centros "
        "que corresponden a su tamaño; su cobertura comarcal la rebaja València capital (1,86 plazas por "
        "100 mayores): sin ella sería de 4,16."),
    1: ("91 municipios, casi todos pueblos de menos de 5.000 habitantes de las provincias de València y Castelló "
        "(la Safor, la Ribera, las Planas, el Camp de Morvedre); los más grandes son Alcoi y Sueca. Es el perfil más longevo, con más mayores de 80 y más mayores de 75 sin "
        "pareja, sobre todo por viudedad, y con pocos mayores con ingresos bajos. Tiene más centros de los "
        "esperados por su tamaño, pero un tercio de sus mayores vive en un municipio sin ninguno: "
        "es lo habitual en pueblos pequeños."),
    2: ("18 municipios, casi todos pueblos de Alicante cercanos a la costa, en la Marina Alta y la Vega Baja "
        "(Rojales, San Fulgencio, Teulada, Xaló). Uno de cada tres habitantes tiene 65 años o más y, en 14 de ellos, "
        "más de la mitad de los mayores son extranjeros. Son mayores más jóvenes, más a menudo en pareja y con muchos "
        "ingresos bajos. Es el perfil más nítido y el de la mayor anomalía de oferta: solo 1 de los 18 municipios tiene "
        "residencia o centro de día, cuando por su tamaño se esperarían unos 8."),
    3: ("104 municipios con el 40% de los mayores, entre ellos Alacant, Elx, Torrevieja, Orihuela y "
        "Gandia; 6 de cada 10 están en la provincia de Alicante. Envejecimiento medio y muchos mayores con ingresos bajos: "
        "reúne a la mitad de los mayores con ingresos bajos de la Comunitat. Tiene los centros que corresponden a su "
        "tamaño, pero pocas plazas para tanta población: 2,93 por cada 100 mayores, y el 78% de sus "
        "mayores vive en comarcas por debajo de la media."),
}


# ---------------------------------------------------------------------------
# Carga de datos (en caché: se leen una sola vez)
# ---------------------------------------------------------------------------
@st.cache_data
def cargar_geojson():
    with open(DATA / "municipios_mapa.geojson", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def cargar_csv(nombre, **kwargs):
    return pd.read_csv(DATA / nombre, encoding="utf-8-sig", **kwargs)


@st.cache_data
def municipios():
    """Atributos del GeoJSON como tabla (una fila por municipio)."""
    geo = cargar_geojson()
    return pd.DataFrame([f["properties"] for f in geo["features"]])


# ---------------------------------------------------------------------------
# Formato de números en castellano
# ---------------------------------------------------------------------------
def num(x, dec=0):
    """1234567.8 → '1.234.568'; con dec=1 → '1.234.567,8'."""
    texto = f"{x:,.{dec}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------------------
# Estilo general (tipografía y detalles que el tema de Streamlit no cubre)
# ---------------------------------------------------------------------------
def estilo():
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Public+Sans:ital,wght@0,300..800;1,400&display=swap');

html, body, [class*="st-"], .stMarkdown, .stDataFrame, button, input, textarea, select {
  font-family: 'Public Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
[data-testid="stIconMaterial"], [data-testid="stExpanderIcon"], .material-symbols-rounded {
  font-family: 'Material Symbols Rounded' !important;
}
.block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1240px; }

h1, h2, h3, h4 { color: #191919 !important; letter-spacing: -0.015em; font-family: 'Public Sans', system-ui, sans-serif !important; }
h1 { font-weight: 750 !important; font-size: 2.9rem !important; line-height: 1.08 !important; }
h2 { font-weight: 700 !important; font-size: 1.6rem !important; margin-top: 2.4rem !important;
     padding-top: 1.3rem !important; border-top: 1px solid #e7e7e7; }
h3 { font-weight: 650 !important; font-size: 1.12rem !important; }
p, li { line-height: 1.6; }

.subtitulo-portada { font-size: 1.65rem !important; font-weight: 500 !important; color: #3a3a3a !important;
                     line-height: 1.25 !important; letter-spacing: -0.01em; margin: -.1rem 0 1.1rem !important; }
.entradilla { font-size: 1.15rem !important; line-height: 1.5 !important; color: #3a3a3a; max-width: 62ch; margin: .4rem 0 .6rem; }
.firma { color: #5c5c5c; font-size: .93rem; margin-bottom: 1.6rem; }
.texto { max-width: 72ch; }
.nota { color: #5c5c5c; font-size: .88rem; line-height: 1.5; max-width: 80ch; }

/* Cifras clave: separadas por filetes, sin tarjetas */
.cifras { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0;
          border-top: 2px solid #191919; border-bottom: 1px solid #e7e7e7; margin: 1.2rem 0 .4rem; }
.cifra { padding: 1rem 1.2rem 1.1rem 0; }
.cifra + .cifra { padding-left: 1.2rem; border-left: 1px solid #e7e7e7; }
.cifra .valor { font-size: 2.05rem; font-weight: 700; color: #191919; line-height: 1.1; }
.cifra .etiqueta { font-size: .9rem; color: #5c5c5c; line-height: 1.4; margin-top: .35rem; }

/* Pasos del método (sí son una secuencia) */
.paso { display: grid; grid-template-columns: 2.2rem 1fr; gap: .2rem 1rem; padding: .9rem 0;
        border-bottom: 1px solid #e7e7e7; max-width: 80ch; }
.paso .n { font-weight: 700; font-size: 1.05rem; color: #191919; }
.paso .t { font-weight: 650; }
.paso .d { grid-column: 2; color: #3a3a3a; }

/* Perfiles: barra de color a la izquierda, sin sombras */
.perfil { border-left: 6px solid var(--c); padding: .2rem 0 .3rem 1.1rem; margin: .4rem 0 1.4rem; }
.perfil h3 { margin: 0 0 .25rem; padding: 0; }
.perfil .datos { color: #5c5c5c; font-size: .9rem; margin-bottom: .45rem; }
.perfil p { margin: 0; font-size: .97rem; }
.subtitulo { font-weight: 650; color: #191919; font-size: 1rem; line-height: 1.35; margin: .6rem 0 0; min-height: 2.7em; }

/* Leyenda del mapa */
.leyenda { font-size: .9rem; line-height: 1.5; }
.leyenda .fila { display: flex; align-items: flex-start; gap: .6rem; margin: .32rem 0; }
.leyenda .muestra { flex: 0 0 16px; height: 16px; border-radius: 3px; margin-top: .18rem; }
.leyenda .linea { flex: 0 0 16px; height: 0; margin-top: .6rem; }
.leyenda .titulo { font-weight: 650; margin: .2rem 0 .4rem; }

.tabla { border-collapse: collapse !important; width: 100%; font-size: .93rem; margin: .4rem 0 .6rem; border: none !important; }
.tabla th, .tabla td { border-left: none !important; border-right: none !important; border-top: none !important; background: white !important; }
.tabla th { text-align: left; font-weight: 650; color: #5c5c5c; border-bottom: 1.5px solid #191919;
            padding: .5rem .9rem .5rem 0; vertical-align: bottom; }
.tabla td { border-bottom: 1px solid #e7e7e7; padding: .55rem .9rem .55rem 0; vertical-align: top; }
.tabla.sin-cortes td { white-space: nowrap; }
.tabla td.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }

.lectura { color: #3a3a3a; font-size: .93rem; line-height: 1.45; margin: -.4rem 0 1.4rem; max-width: 52ch; }
.lectura-grande p { font-size: .97rem; line-height: 1.55; margin: 0 0 .8rem; }

.conclusion { padding: .75rem 0; border-bottom: 1px solid #e7e7e7; max-width: 80ch; }
.conclusion b { display: block; margin-bottom: .15rem; }

@media (max-width: 800px) {
  h1 { font-size: 2.1rem; }
  .cifras { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cifra:nth-child(3) { border-left: none; padding-left: 0; }
}
</style>
""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Plantilla común de los gráficos (fondo blanco, cuadrícula discreta, sin adornos)
# ---------------------------------------------------------------------------
def plantilla(fig, alto=320, titulo=None):
    fig.update_layout(
        template="none",
        height=alto,
        margin=dict(l=10, r=20, t=50 if titulo else 20, b=40),
        title=dict(text=titulo, x=0, xanchor="left", font=dict(size=15, color=INK)) if titulo else None,
        font=dict(family="Public Sans, system-ui, sans-serif", size=13, color=INK_2),
        paper_bgcolor="white",
        plot_bgcolor="white",
        hoverlabel=dict(bgcolor="white", bordercolor=GRID, font=dict(color=INK, size=13)),
        showlegend=False,
        separators=",.",
    )
    fig.update_xaxes(showgrid=False, linecolor="#c2c2c2", ticks="", zeroline=False)
    fig.update_yaxes(gridcolor=GRID, gridwidth=1, zeroline=False, linecolor="#c2c2c2")
    return fig


def tabla_html(df, numericas=(), sin_cortes=False):
    """Tabla estática con el estilo de la app (para tablas pequeñas de lectura)."""
    cab = "".join(f'<th style="text-align:{"right" if c in numericas else "left"}">{c}</th>' for c in df.columns)
    filas = "".join(
        "<tr>" + "".join(f'<td class="{"n" if c in numericas else ""}">{v}</td>' for c, v in zip(df.columns, fila)) + "</tr>"
        for fila in df.itertuples(index=False)
    )
    clase = "tabla sin-cortes" if sin_cortes else "tabla"
    st.markdown(f'<table class="{clase}"><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table>',
                unsafe_allow_html=True)


def config_grafico():
    return {"displayModeBar": False, "locale": "es"}
