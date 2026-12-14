"""Página 2: mapa, perfiles, oferta de recursos, municipios a vigilar y conclusiones."""
import copy

import folium
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from utils import (ALERTA, COLORES, DESCRIPCIONES, GRID, INK, INK_2, NEUTRO, NOMBRE_SIN_DATO, NOMBRES,
                   NOMBRES_CORTOS, SECUENCIAL, SIN_DATO, cargar_csv, cargar_geojson, config_grafico,
                   municipios, num, plantilla, tabla_html)

geo = cargar_geojson()
muni = municipios()
perfiles = cargar_csv("perfiles_resumen.csv", index_col=0)
centros = cargar_csv("centros_mapa.csv", dtype={"cod_ine_mun": str})
vigilar = cargar_csv("municipios_a_vigilar.csv", dtype={"cod_ine": str})
vigilar = vigilar[vigilar["prioridad"] == 1]          # solo prioridad 1 (13 municipios)
por_tamano = cargar_csv("presencia_por_tamano.csv")
titularidad = cargar_csv("plazas_titularidad.csv", index_col=0)
feat = cargar_csv("v_features.csv", dtype={"cod_ine": str})

cv_cobertura = 100 * (feat["plazas_residenciales"].sum() + feat["plazas_dia"].sum()) / feat["pob_65_2025"].sum()
pct_renta_baja_c3 = perfiles.loc[3, "pct_renta_baja_total"]

# ---------------------------------------------------------------------------
# Cabecera
# ---------------------------------------------------------------------------
st.markdown("# Resultados")
st.markdown(
    '<p class="entradilla">Los municipios se ordenan en cuatro perfiles. Donde más mayores tienen ingresos bajos, '
    f"sobre todo en la provincia de Alicante, vive la mitad de los mayores con ingresos bajos ({num(pct_renta_baja_c3, 0)}%) y "
    "hay menos plazas por cada mayor.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Mapa
# ---------------------------------------------------------------------------
st.markdown("## Mapa")

OPCIONES = {
    "Perfil": None,
    "% de mayores de 65": "pct_65_mas",
    "% de mayores con ingresos bajos": "pct_65_renta_baja",
    "Plazas por 100 mayores": "cobertura_comarca",
}
TITULOS = {
    "% de mayores de 65": "Mayores de 65 (% de la población)",
    "% de mayores con ingresos bajos": "Mayores con ingresos bajos (% de los mayores de 65)",
    "Plazas por 100 mayores": "Plazas en residencias y centros de día por cada 100 mayores de la comarca",
}
c_sel, c_cap = st.columns([11, 6], vertical_alignment="bottom")
opcion = c_sel.segmented_control("Colorear municipios por", list(OPCIONES), default="Perfil")
opcion = opcion or "Perfil"
with c_cap:
    t1, t2 = st.columns(2)
    ver_vigilar = t1.toggle("Municipios a vigilar", value=True)
    ver_centros = t2.toggle("Centros", value=False)

# Color de relleno de cada municipio según la opción elegida
variable = OPCIONES[opcion]
if variable is None:
    color_de = {r.cod_ine: COLORES.get(r.cluster4, SIN_DATO) for r in muni.itertuples()}
    clases = None
else:
    valores = muni[["cod_ine", variable]].dropna()
    cortes = valores[variable].quantile([0, .2, .4, .6, .8, 1]).round(1).tolist()
    cortes = sorted(set(cortes))
    etiquetas = pd.cut(valores[variable], bins=cortes, include_lowest=True, labels=False, duplicates="drop")
    color_de = {c: SECUENCIAL[int(e)] for c, e in zip(valores["cod_ine"], etiquetas)}
    clases = [(SECUENCIAL[i], f"{num(cortes[i], 1)} a {num(cortes[i + 1], 1)}") for i in range(len(cortes) - 1)]


def ficha(p):
    """Texto que aparece al pasar el ratón por un municipio."""
    if p["cluster4"] >= 0:
        perfil = f'<span style="color:{INK_2}">Perfil</span> {NOMBRES[p["cluster4"]]}'
    else:
        perfil = f'<span style="color:{INK_2}">{NOMBRE_SIN_DATO}</span>'
    def v(x, suf="%"):
        return "sin dato" if x is None else f"{num(x, 1)}{suf}"
    filas = [
        ("Mayores de 65 (2025)", num(p["pob_65_2025"])),
        ("% de la población con 65 o más", v(p["pct_65_mas"])),
        ("Mayores de 80 por cada 100 de 65", v(p["ratio_80_65"], "")),
        ("Mayores con ingresos bajos", v(p["pct_65_renta_baja"])),
        ("Mayores de 75 sin pareja", v(p["pct_75_sin_pareja"])),
        ("Mayores extranjeros", v(p["pct_65_extranjeros"])),
        ("Residencias", f'{p["n_residencias"]} ({num(p["plazas_residenciales"])} plazas)'),
        ("Centros de día", f'{p["n_centros_dia"]} ({num(p["plazas_dia"])} plazas)'),
        ("Plazas por 100 mayores en la comarca", v(p["cobertura_comarca"], "")),
    ]
    tabla = "".join(
        f'<tr><td style="color:{INK_2};padding:1px 10px 1px 0">{a}</td><td style="padding:1px 0">{b}</td></tr>'
        for a, b in filas
    )
    extra = ""
    if p["vigilar"] == 1:
        extra += (f'<div style="margin-top:6px;color:{ALERTA};font-weight:600">A vigilar: muchos ingresos bajos, 1.000 o más '
                  "mayores, ningún centro y comarca con pocas plazas</div>")
    return (f'<div style="font-family:Public Sans,system-ui,sans-serif;font-size:13px;color:{INK};min-width:300px">'
            f'<div style="font-weight:700;font-size:15px">{p["nombre"]}</div>'
            f'<div style="color:{INK_2};margin-bottom:4px">{p["comarca"]}</div>'
            f'<div style="margin-bottom:6px">{perfil}</div><table>{tabla}</table>{extra}</div>')


capa = copy.deepcopy(geo)
for f in capa["features"]:
    f["properties"]["ficha"] = ficha(f["properties"])

mapa = folium.Map(location=[39.35, -0.45], zoom_start=8, tiles=None, control_scale=True,
                  zoom_control=True, scrollWheelZoom=False, zoomSnap=0.25, zoomDelta=0.5)
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    attr="Esri, HERE, Garmin, OpenStreetMap",
    name="Base",
).add_to(mapa)
mapa.fit_bounds([[37.84, -1.53], [40.79, 0.69]], padding=(8, 8))

folium.GeoJson(
    capa,
    name="Municipios",
    style_function=lambda f: {
        "fillColor": color_de.get(f["properties"]["cod_ine"], SIN_DATO),
        "fillOpacity": 0.88,
        "color": "white",
        "weight": 0.6,
    },
    highlight_function=lambda f: {"weight": 2.5, "color": INK, "fillOpacity": 0.95},
    tooltip=folium.GeoJsonTooltip(fields=["ficha"], labels=False, sticky=True,
                                  style="background:white;border:1px solid #e7e7e7;border-radius:6px;"
                                        "box-shadow:0 2px 8px rgba(0,0,0,.08);padding:10px 12px;"),
).add_to(mapa)

if ver_vigilar:
    alerta = {"type": "FeatureCollection",
              "features": [f for f in capa["features"] if f["properties"]["vigilar"] == 1]}
    folium.GeoJson(
        alerta, name="A vigilar",
        style_function=lambda f: {
            "fill": True, "fillOpacity": 0, "color": ALERTA,
            "weight": 3.2,
        },
        highlight_function=lambda f: {"weight": 4.5},
        tooltip=folium.GeoJsonTooltip(fields=["ficha"], labels=False, sticky=True,
                                      style="background:white;border:1px solid #e7e7e7;border-radius:6px;"
                                            "box-shadow:0 2px 8px rgba(0,0,0,.08);padding:10px 12px;"),
    ).add_to(mapa)

if ver_centros:
    for c in centros.itertuples():
        folium.CircleMarker(
            location=[c.lat, c.lon], radius=3.2 if c.tipo == "Residencia" else 2.6,
            color="white", weight=1, fill=True, fill_opacity=1,
            fill_color=INK if c.tipo == "Residencia" else INK_2,
            tooltip=f"<b>{c.nombre.title()}</b><br>{c.municipio}<br>{c.tipo}, {c.plazas} plazas<br>{c.titularidad}",
        ).add_to(mapa)

col_mapa, col_leyenda = st.columns([4, 1], gap="medium")
with col_mapa:
    components.html(mapa.get_root().render(), height=700)

with col_leyenda:
    filas = []
    if clases is None:
        filas.append('<div class="titulo">Perfil</div>')
        for k in (0, 1, 3, 2):
            filas.append(f'<div class="fila"><span class="muestra" style="background:{COLORES[k]}"></span>'
                         f"<span>{NOMBRES[k]} ({int(perfiles.loc[k, 'municipios'])})</span></div>")
    else:
        filas.append(f'<div class="titulo">{TITULOS[opcion]}</div>')
        for color, rango in clases:
            filas.append(f'<div class="fila"><span class="muestra" style="background:{color}"></span><span>{rango}</span></div>')
        filas.append('<div class="nota" style="margin:.2rem 0 .4rem">Cinco grupos con el mismo número de municipios.</div>')
    filas.append(f'<div class="fila"><span class="muestra" style="background:{SIN_DATO}"></span>'
                 f"<span>{NOMBRE_SIN_DATO if clases is None else 'Sin dato'}</span></div>")
    if ver_vigilar:
        filas.append(f'<div class="fila" style="margin-top:1rem"><span class="linea" style="border-top:3px solid {ALERTA}"></span>'
                     "<span>Municipio a vigilar (13)</span></div>")
    if ver_centros:
        filas.append('<div class="titulo" style="margin-top:1rem">Centros</div>')
        filas.append(f'<div class="fila"><span class="muestra" style="background:{INK};border-radius:50%;flex-basis:10px;height:10px;margin-top:.35rem"></span><span>Residencia (331)</span></div>')
        filas.append(f'<div class="fila"><span class="muestra" style="background:{INK_2};border-radius:50%;flex-basis:8px;height:8px;margin-top:.4rem"></span><span>Centro de día (149)</span></div>')
    filas.append('<p class="nota" style="margin-top:1rem">Pasa el ratón por un municipio para ver su ficha.</p>')
    st.markdown(f'<div class="leyenda">{"".join(filas)}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Perfiles
# ---------------------------------------------------------------------------
st.markdown("## Los cuatro perfiles")
columnas = st.columns(2, gap="large")
for i, k in enumerate((0, 1, 3, 2)):
    p = perfiles.loc[k]
    datos = (f"{int(p['municipios'])} municipios, con el {num(p['pct_mayores'], 1)}% de los mayores "
             f"y el {num(p['pct_renta_baja_total'], 1)}% de los mayores con ingresos bajos")
    columnas[i % 2].markdown(
        f'<div class="perfil" style="--c:{COLORES[k]}"><h3>{NOMBRES[k]}</h3>'
        f'<div class="datos">{datos}</div><p>{DESCRIPCIONES[k]}</p></div>',
        unsafe_allow_html=True,
    )

st.markdown("### Cómo se diferencian")
st.markdown(
    '<div class="texto">Cada fila es un perfil. <b>El punto</b> es su valor medio; <b>la barra</b>, el tramo donde caen '
    "8 de cada 10 de sus municipios; <b>la línea gris</b>, la media de todos. Cuanto más separadas están las barras, "
    "mejor distingue esa variable a los perfiles.</div>",
    unsafe_allow_html=True,
)

universo = feat[feat["en_universo"] == 1]
VARIABLES = [
    ("pct_65_mas", "Mayores de 65 (% de la población)",
     "El perfil violeta se separa de todos: uno de cada tres habitantes tiene 65 años o más."),
    ("ratio_80_65", "Mayores de 80 por cada 100 de 65",
     "El verde tiene los mayores de más edad; el violeta, los más jóvenes."),
    ("pct_65_renta_baja", "Mayores con ingresos bajos (%)",
     "Divide los perfiles en dos: azul y verde por debajo de la media; violeta y amarillo por encima."),
    ("pct_75_sin_pareja", "Mayores de 75 sin pareja (%)",
     "El violeta es el más emparejado; el verde, el que más mayores sin pareja tiene, sobre todo por viudedad."),
]


def grafico_variable(col, titulo):
    fig = go.Figure()
    orden = [2, 3, 1, 0]            # de arriba abajo: azul, verde, amarillo, violeta
    for k in orden:
        y = NOMBRES_CORTOS[k]
        fig.add_trace(go.Scatter(
            x=[perfiles.loc[k, f"{col}_p10"], perfiles.loc[k, f"{col}_p90"]], y=[y, y], mode="lines",
            line=dict(color=COLORES[k], width=7), opacity=0.35, hoverinfo="skip",
        ))
        fig.add_trace(go.Scatter(
            x=[perfiles.loc[k, col]], y=[y], mode="markers",
            marker=dict(size=13, color=COLORES[k], line=dict(color="white", width=2)),
            hovertemplate=(f"<b>{NOMBRES[k]}</b><br>Media: %{{x:.1f}}<br>"
                           f"P10 a P90: {num(perfiles.loc[k, f'{col}_p10'], 1)} a {num(perfiles.loc[k, f'{col}_p90'], 1)}"
                           "<extra></extra>"),
        ))
    media = universo[col].mean()
    fig.add_vline(x=media, line=dict(color="#9a9a9a", width=1))
    plantilla(fig, alto=250, titulo=titulo)
    fig.update_yaxes(showgrid=False, linecolor="white")
    fig.update_xaxes(showgrid=True, gridcolor=GRID)
    fig.update_layout(margin=dict(l=10, r=20, t=45, b=30))
    return fig


g1, g2 = st.columns(2, gap="large")
for i, (col, titulo, lectura) in enumerate(VARIABLES):
    destino = g1 if i % 2 == 0 else g2
    destino.plotly_chart(grafico_variable(col, titulo), config=config_grafico(), width="stretch")
    destino.markdown(f'<p class="lectura">{lectura}</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Oferta de recursos
# ---------------------------------------------------------------------------
st.markdown("## La oferta de residencias y centros de día")
st.markdown(
    '<div class="texto">Tener o no un centro depende sobre todo del tamaño del municipio, así que cada perfil se compara '
    "con lo esperable para municipios de su tamaño. Las plazas se miran por comarca, porque los mayores usan centros "
    "de municipios vecinos.</div>",
    unsafe_allow_html=True,
)

orden = [0, 1, 3, 2]
fig = go.Figure()
fig.add_hline(y=cv_cobertura, line=dict(color="#9a9a9a", width=1))
fig.add_vline(x=1, line=dict(color="#9a9a9a", width=1))
fig.add_trace(go.Scatter(
    x=[perfiles.loc[k, "obs_esperado"] for k in orden],
    y=[perfiles.loc[k, "cobertura_ponderada"] for k in orden],
    mode="markers+text",
    marker=dict(size=22, color=[COLORES[k] for k in orden], line=dict(color="white", width=2)),
    text=[f"<b>{NOMBRES_CORTOS[k]}</b>" for k in orden],
    textposition=["middle right", "middle right", "middle right", "middle right"],
    textfont=dict(color=INK, size=13),
    customdata=[[perfiles.loc[k, "obs_esperado"], perfiles.loc[k, "cobertura_ponderada"]] for k in orden],
    hovertemplate="%{text}<br>Centros frente a lo esperable: %{customdata[0]:.2f}"
                  "<br>Plazas por 100 mayores: %{customdata[1]:.2f}<extra></extra>",
))
fig.add_annotation(x=1, y=1.62, text="  Lo esperable por tamaño", showarrow=False, xanchor="left",
                   font=dict(size=11, color=INK_2))
fig.add_annotation(x=2.0, y=cv_cobertura, text=f"Media de la Comunitat ({num(cv_cobertura, 2)})", showarrow=False,
                   xanchor="right", yanchor="bottom", font=dict(size=11, color=INK_2))
fig.add_annotation(x=0.02, y=1.62, text="Menos centros y menos plazas", showarrow=False, xanchor="left",
                   font=dict(size=12, color=INK_2))
fig.add_annotation(x=1.98, y=4.6, text="Más centros y más plazas", showarrow=False, xanchor="right",
                   font=dict(size=12, color=INK_2))
plantilla(fig, alto=430)
fig.update_xaxes(range=[0, 2.0], showgrid=True, gridcolor=GRID, dtick=0.25,
                 title=dict(text="Municipios con algún centro, frente a lo esperable por su tamaño (1 = lo esperable)",
                            font=dict(size=12)))
fig.update_yaxes(range=[1.5, 4.75], title=dict(text="Plazas por cada 100 mayores en su comarca", font=dict(size=12)))
fig.update_layout(margin=dict(l=10, r=20, t=20, b=60))

c_graf, c_texto = st.columns([3, 2], gap="large")
c_graf.plotly_chart(fig, config=config_grafico(), width="stretch")
c_texto.markdown(
    '<div class="lectura-grande"><p><b>Cómo leerlo.</b> Hacia la derecha, más municipios con residencia o centro de día '
    "de los que corresponden a su tamaño; hacia arriba, más plazas por cada mayor en su comarca.</p>"
    "<p><b>Violeta:</b> abajo a la izquierda. Solo 1 de sus 18 municipios tiene centro, cuando se esperarían "
    "unos 8, y pocas plazas por mayor.</p>"
    "<p><b>Amarillo:</b> tiene los centros que le tocan por tamaño, pero pocas plazas para tanta población.</p>"
    "<p><b>Verde:</b> arriba a la derecha, con más centros de los esperables y más plazas (en parte porque "
    "algunas de sus comarcas tienen muy pocos mayores).</p>"
    "<p><b>Azul:</b> en la media; sin València capital, que tiene muy pocas plazas por mayor (1,86), estaría por encima.</p></div>",
    unsafe_allow_html=True,
)

privadas = 100 * titularidad.loc["Privada", "Total"] / titularidad["Total"].sum()
st.markdown(
    f'<p class="nota">Lo esperable por tamaño se calcula con el % de municipios que tienen algún centro en cada tramo de '
    "población mayor (del 14% en los de menos de 300 mayores al 100% en los de 10.000 o más). El "
    f"{num(privadas, 0)}% de las plazas está en centros de titularidad privada; el registro no indica cuántas son concertadas.</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Municipios a vigilar
# ---------------------------------------------------------------------------
st.markdown("## Municipios a vigilar")
st.markdown(
    '<div class="texto">Municipios que cumplen cuatro condiciones a la vez: <b>muchos mayores con ingresos bajos</b> '
    "(perfiles violeta y amarillo), <b>1.000 o más mayores</b>, <b>ninguna residencia ni centro de día</b> y una <b>comarca con al menos "
    "un 10% menos plazas por mayor</b> que la media. Se exigen 1.000 mayores porque, a partir de ese tamaño, casi 8 de "
    "cada 10 municipios tienen alguna residencia o centro de día: que estos no tengan ninguno es una excepción.</div>",
    unsafe_allow_html=True,
)
tabla = pd.DataFrame({
    "Municipio": vigilar["nombre"],
    "Comarca": vigilar["comarca"].str.split("/").str[0],
    "Perfil": vigilar["cluster4"].map(NOMBRES_CORTOS),
    "Mayores de 65": vigilar["pob_65_2025"],
    "% de 65+": vigilar["pct_65_mas"],
    "% con ingresos bajos": vigilar["pct_65_renta_baja"],
    "% extranjeros": vigilar["pct_65_extranjeros"],
    "Plazas por 100 mayores (comarca)": vigilar["plazas_total_x100"],
})
vista = tabla.copy()
vista["Mayores de 65"] = vista["Mayores de 65"].map(num)
for c in ["% de 65+", "% con ingresos bajos", "% extranjeros", "Plazas por 100 mayores (comarca)"]:
    vista[c] = vista[c].map(lambda x: num(x, 1))
tabla_html(vista, sin_cortes=True, numericas=("Mayores de 65", "% de 65+", "% con ingresos bajos", "% extranjeros",
                             "Plazas por 100 mayores (comarca)"))
st.download_button("Descargar la lista (CSV)", tabla.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                   file_name="municipios_a_vigilar.csv", mime="text/csv")
st.markdown(
    f'<p class="nota">{len(tabla)} municipios con {num(tabla["Mayores de 65"].sum())} mayores, todos en la provincia de Alicante. '
    "«A vigilar» significa que merece una revisión, no que esté desatendido: el registro solo incluye centros autorizados "
    "y los mayores pueden usar centros cercanos. Otros dos municipios cumplen las demás condiciones pero tienen menos mayores "
    "con ingresos bajos (Bigastro y Monforte del Cid).</p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Conclusiones
# ---------------------------------------------------------------------------
st.markdown("## Conclusiones")
sin_recurso = 100 * (perfiles["mayores_sin_recurso"].sum()) / perfiles["mayores_2025"].sum()
conclusiones = [
    ("No hay grupos naturales, sino un continuo.",
     "Los cuatro perfiles son una segmentación útil y estable, no grupos con límites nítidos."),
    ("Los ingresos bajos de los mayores tienen geografía.",
     "Abundan en la provincia de Alicante y son menos frecuentes en las de València y Castelló."),
    ("Intensidad y volumen no coinciden.",
     f"El perfil violeta tiene el mayor porcentaje de mayores con ingresos bajos, pero el amarillo reúne "
     f"al {num(pct_renta_baja_c3, 0)}% de todos ellos."),
    ("Los municipios más envejecidos son destinos de jubilados extranjeros.",
     "Ese dato no entró en el modelo, pero explica el perfil violeta."),
    ("Los centros llegan a casi todos los municipios grandes; los huecos están concentrados.",
     "Casi todos los municipios con más de 3.000 mayores tienen al menos una residencia o centro de día. Descontado el tamaño, "
     "solo el perfil violeta tiene claramente menos de lo esperable (1 de 18 municipios), y son mayores "
     "relativamente jóvenes que en unos años necesitarán más estos servicios."),
    ("Hay menos plazas por mayor en la provincia de Alicante.",
     "Entre comarcas, tener más mayores con ingresos bajos va unido a menos plazas por mayor (correlación de Spearman de −0,40): una asociación "
     "moderada y territorial, no una relación de causa. Además, que haya centros no quiere decir que haya plazas suficientes: "
     "los informes del sector (Asociación Estatal de Directoras y Gerentes en Servicios Sociales) sitúan a la Comunitat entre "
     "las comunidades con menos plazas residenciales por mayor de España."),
    ("Uno de cada ocho mayores vive en un municipio sin residencia ni centro de día.",
     f"Son el {num(sin_recurso, 0)}% de los mayores del universo. Trece municipios de la provincia de Alicante, "
     "con muchos mayores con ingresos bajos, sin ningún centro y en comarcas con pocas plazas, quedan señalados para revisión."),
]
st.markdown(
    "".join(f'<div class="conclusion"><b>{t}</b>{d}</div>' for t, d in conclusiones),
    unsafe_allow_html=True,
)
