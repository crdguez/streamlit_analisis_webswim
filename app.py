import streamlit as st
import pandas as pd
import altair as alt
import re

# =====================================================
# CONFIGURACIÓN
# =====================================================

st.set_page_config(
    page_title="Evolución de nadadores",
    page_icon="🏊",
    layout="wide"
)

st.title("🏊 Resumen de los resutados en natación")

st.markdown(
    "Consulta la evolución histórica de tiempos por nadador, "
    "estilo y prueba. ⚠️ **Filtra los datos que quieras en el menú**⚠️"
)


# =====================================================
# CONVERSIÓN DE TIEMPOS A SEGUNDOS
# =====================================================

def convertir_tiempo(tiempo):

    if pd.isna(tiempo):
        return None

    tiempo = str(tiempo).strip().replace(",", ".")

    try:

        partes = tiempo.split(":")

        # Formato horas:minutos:segundos
        if len(partes) == 3:

            horas = float(partes[0])
            minutos = float(partes[1])
            segundos = float(partes[2])

            return horas * 3600 + minutos * 60 + segundos

        # Formato minutos:segundos
        elif len(partes) == 2:

            minutos = float(partes[0])
            segundos = float(partes[1])

            return minutos * 60 + segundos

        # Formato segundos
        else:

            return float(tiempo)

    except (ValueError, TypeError):

        return None


# =====================================================
# FORMATO DE TIEMPO PARA ETIQUETAS (mm:ss:cc)
# =====================================================

def formatear_tiempo(segundos):

    if pd.isna(segundos):

        return ""

    try:

        total = float(segundos)

        minutos = int(total // 60)

        resto = total % 60

        seg_enteros = int(resto)

        centesimas = int(round((resto - seg_enteros) * 100))

        # Ajustar centésimas que se redondean a 100
        if centesimas == 100:

            seg_enteros += 1

            centesimas = 0

        # Ajustar segundos que se redondean a 60
        if seg_enteros == 60:

            minutos += 1

            seg_enteros = 0

        return f"{minutos:02d}:{seg_enteros:02d}:{centesimas:02d}"

    except (ValueError, TypeError):

        return ""


# =====================================================
# FUNCIÓN PARA GENERAR ENLACES DE YOUTUBE
# =====================================================

def crear_enlace_youtube(valor):

    if pd.isna(valor):
        return None

    valor = str(valor).strip()

    if not valor or valor.lower() in ["nan", "none"]:
        return None

    # Si contiene una URL de YouTube
    if "youtube.com" in valor or "youtu.be" in valor:

        coincidencia = re.search(
            r"(?:v=|youtu\.be/|embed/|shorts/)([a-zA-Z0-9_-]{11})",
            valor
        )

        if coincidencia:

            video_id = coincidencia.group(1)

        else:

            return None

    else:

        # Si únicamente contiene el identificador
        video_id = valor

        if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", video_id):

            return None

    return f"https://www.youtube.com/watch?v={video_id}"


# =====================================================
# CARGA DE DATOS
# =====================================================

@st.cache_data
def cargar_datos():

    url = "https://gitlab.com/crdguez/webswim/-/raw/main/content/media/base_datos.csv?ref_type=heads"

    df = pd.read_csv(url)

    # Eliminar columnas innecesarias
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

    # Filtrar únicamente registros de Natación
    df = df[
        df["Tipo"].astype(str).str.strip() == "Natación"
    ].copy()

    # Crear columna Estilo
    df["Estilo"] = (
        df["Prueba"]
        .astype(str)
        .str.strip()
        .str.split()
        .str[-1]
    )

    # Colocar Estilo después de Prueba
    columnas = df.columns.tolist()

    columnas.remove("Estilo")

    posicion = columnas.index("Prueba") + 1

    columnas.insert(posicion, "Estilo")

    df = df[columnas]

    # Convertir fechas
    df["Fecha"] = pd.to_datetime(
        df["Fecha"],
        errors="coerce",
        dayfirst=True
    )

    # Convertir tiempos a segundos
    df["Tiempo_num"] = df["Tiempo"].apply(
        convertir_tiempo
    )

    return df


# =====================================================
# EJECUTAR CARGA
# =====================================================

try:

    df = cargar_datos()

except Exception as e:

    st.error(f"Error cargando los datos: {e}")
    st.stop()


if df.empty:

    st.warning("No hay registros de Natación disponibles.")
    st.stop()


# =====================================================
# FILTROS LATERALES
# =====================================================

st.sidebar.header("Filtros")


# -----------------------------------------------------
# 1. SELECCIONAR NADADOR
# -----------------------------------------------------

nadadores = ["Todos"] + sorted(
    df["Nombre"].dropna().unique()
)

nadador = st.sidebar.selectbox(
    "Selecciona un nadador",
    nadadores
)


if nadador == "Todos":

    df_nivel1 = df.copy()

else:

    df_nivel1 = df[
        df["Nombre"] == nadador
    ].copy()


# -----------------------------------------------------
# 2. SELECCIONAR ESTILO
# -----------------------------------------------------

estilos_disponibles = sorted(
    df_nivel1["Estilo"].dropna().unique()
)

if len(estilos_disponibles) == 0:

    st.warning("No hay estilos disponibles.")
    st.stop()


estilos = ["Todos"] + estilos_disponibles

estilo = st.sidebar.selectbox(
    "Selecciona un estilo",
    estilos
)


if estilo == "Todos":

    df_nivel2 = df_nivel1.copy()

else:

    df_nivel2 = df_nivel1[
        df_nivel1["Estilo"] == estilo
    ].copy()


# -----------------------------------------------------
# 3. SELECCIONAR PRUEBA
# -----------------------------------------------------

pruebas_disponibles = sorted(
    df_nivel2["Prueba"].dropna().unique()
)

if len(pruebas_disponibles) == 0:

    st.warning("No hay pruebas disponibles.")
    st.stop()


pruebas = ["Todos"] + pruebas_disponibles

prueba = st.sidebar.selectbox(
    "Selecciona una prueba",
    pruebas
)


if prueba == "Todos":

    df_filtrado = df_nivel2.copy()

else:

    df_filtrado = df_nivel2[
        df_nivel2["Prueba"] == prueba
    ].copy()


# -----------------------------------------------------
# 4. SELECCIONAR TEMPORADA
# -----------------------------------------------------

temporadas_disponibles = sorted(
    df_filtrado["Temporada"].dropna().unique()
)

if len(temporadas_disponibles) == 0:

    st.warning("No hay temporadas disponibles.")
    st.stop()


temporadas = ["Todos"] + temporadas_disponibles

temporada = st.sidebar.selectbox(
    "Selecciona una temporada",
    temporadas
)


if temporada == "Todos":

    pass

else:

    df_filtrado = df_filtrado[
        df_filtrado["Temporada"] == temporada
    ].copy()


df_filtrado = df_filtrado.sort_values("Fecha")


# =====================================================
# INFORMACIÓN GENERAL
# =====================================================

st.divider()

st.subheader(
    f"🏊 {nadador} | {estilo} | {prueba} | {temporada}"
)


col1, col2, col3 = st.columns(3)


# Número de registros
col1.metric(
    "Número de registros",
    len(df_filtrado)
)


# Número de competiciones
col2.metric(
    "Número de competiciones",
    df_filtrado["Competicion"].nunique()
    if "Competicion" in df_filtrado.columns
    else 0
)


# Primera competición
primera_fecha = df_filtrado["Fecha"].min()

col3.metric(
    "Primera competición",
    primera_fecha.strftime("%d/%m/%Y")
    if pd.notna(primera_fecha)
    else "Sin datos"
)


# =====================================================
# GRÁFICA DE EVOLUCIÓN
# =====================================================

st.divider()

st.subheader("📈 Evolución de tiempos")


df_grafica = df_filtrado[
    df_filtrado["Fecha"].notna()
    & df_filtrado["Tiempo_num"].notna()
].copy()


if df_grafica.empty:

    st.warning(
        "No hay datos suficientes para generar la gráfica."
    )

else:

    df_grafica = df_grafica.sort_values("Fecha")

    # Crear etiqueta que distingue nadador y prueba (una línea por combinación)
    df_grafica["Etiqueta"] = (
        df_grafica["Nombre"].astype(str)
        + " - "
        + df_grafica["Prueba"].astype(str)
    )

    # Texto formateado (mm:ss:cc) para mostrar en cada punto
    df_grafica["Tiempo_texto"] = df_grafica["Tiempo_num"].apply(
        formatear_tiempo
    )

    # Tiempo en mm:ss para el eje Y (sin centésimas para no saturar el eje)
    df_grafica["Tiempo_mmss"] = df_grafica["Tiempo_texto"].str[:5]

    # Líneas con puntos y valor sobre cada punto
    lineas = (
        alt.Chart(df_grafica)
        .mark_line(point=True)
        .encode(
            x="Fecha:T",
            y=alt.Y(
                "Tiempo_mmss:O",
                sort=alt.EncodingSortField(
                    field="Tiempo_num", op="min", order="descending"
                ),
                title="Tiempo (mm:ss)"
            ),
            color="Etiqueta:N",
            tooltip=["Fecha:T", "Etiqueta:N", "Tiempo_texto:N"]
        )
    )

    etiquetas = (
        alt.Chart(df_grafica)
        .mark_text(align="center", dy=-10, fontSize=10)
        .encode(
            x="Fecha:T",
            y=alt.Y("Tiempo_mmss:O", sort=alt.EncodingSortField(
                field="Tiempo_num", op="min", order="descending"
            )),
            text="Tiempo_texto:N",
            color="Etiqueta:N"
        )
    )

    st.altair_chart(
        lineas + etiquetas,
        width="stretch",
        height=400
    )


# =====================================================
# TABLA HISTÓRICA
# =====================================================

st.divider()

st.subheader("📋 Histórico de resultados")


columnas_mostrar = [
    "Fecha",
    "Prueba",
    "Estilo",
    "Tiempo",
    "Puesto",
    "Lugar",
    "Competicion",
    "Temporada",
    "Video_tube"
]


# Seleccionar únicamente las columnas existentes
columnas_mostrar = [
    columna
    for columna in columnas_mostrar
    if columna in df_filtrado.columns
]


df_tabla = df_filtrado[columnas_mostrar].copy()


# =====================================================
# GENERAR ENLACES DE YOUTUBE
# =====================================================

if "Video_tube" in df_tabla.columns:

    df_tabla["Ver vídeo"] = (
        df_tabla["Video_tube"].apply(
            crear_enlace_youtube
        )
    )

    # Eliminar identificador
    df_tabla.drop(
        columns=["Video_tube"],
        inplace=True
    )


# =====================================================
# MOSTRAR TABLA
# =====================================================

st.dataframe(

    df_tabla.sort_values(
        "Fecha",
        ascending=False,
        na_position="last"
    ),

    width="stretch",

    hide_index=True,

    column_config={

        "Ver vídeo": st.column_config.LinkColumn(
            "🎬 Vídeo",
            display_text="▶ Ver en YouTube"
        )

    }
)


# =====================================================
# MOSAICO DE VIDEOS
# =====================================================

st.divider()
st.subheader("🎬 Videos")


st.markdown(
    "Activa el interruptor para ver los videos incrustados "
    "directamente en la misma pantalla, en lugar de abrirlos en YouTube."
)

mostrar_mosaico = st.toggle(
    "Mostrar videos en mosaico",
    value=False,
    help="Si está activado, los videos se incrustan en la misma pantalla"
)

if mostrar_mosaico and "Video_tube" in df_filtrado.columns:

    # st.subheader("🎬 Videos")

    # Extraer enlaces de YouTube válidos con su video_id
    videos_validos = []

    for _, fila in df_filtrado.iterrows():

        enlace = crear_enlace_youtube(fila["Video_tube"])

        if enlace:

            coincidencia = re.search(
                r"[?&]v=([a-zA-Z0-9_-]{11})",
                enlace
            )

            if coincidencia:

                videos_validos.append({

                    "url": enlace,

                    "video_id": coincidencia.group(1),

                    "fecha": fila.get("Fecha", None),

                    "prueba": fila.get("Prueba", ""),

                    "nadador": fila.get("Nombre", "")

                })

    # Ordenar videos por fecha descendente (más recientes primero)
    videos_validos.sort(
        key=lambda v: v["fecha"] if pd.notna(v["fecha"]) else pd.Timestamp.min,
        reverse=True
    )

    if videos_validos:

        cols = st.columns(3)

        for i, video in enumerate(videos_validos):

            with cols[i % 3]:

                st.video(video["url"])

                st.caption(

                    f"{video['nadador']} - {video['prueba']} "

                    f"({video['fecha'].strftime('%d/%m/%Y') if pd.notna(video['fecha']) else 'Sin fecha'})"

                )

    else:

        st.info("No hay videos disponibles para los filtros seleccionados.")
