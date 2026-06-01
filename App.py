import streamlit as st
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim
import requests
import pandas as pd
from datetime import datetime

# -----------------------------
# CONFIGURACIÓN GENERAL
# -----------------------------

st.set_page_config(
    page_title="Logistics Pro",
    page_icon="🌸",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# ESTILO VISUAL RESPONSIVO
# -----------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #fff1f7 0%, #f6efff 45%, #eef7ff 100%);
        color: #3f3448;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8c8dc 0%, #d8b4f8 100%);
    }

    [data-testid="stSidebar"] * {
        color: #3f2a4d !important;
    }

    h1 {
        color: #9b3f73;
        font-weight: 800;
    }

    h2, h3 {
        color: #4a3f55;
        font-weight: 700;
    }

    p, label, span {
        color: #3f3448;
    }

    .main-card {
        background-color: rgba(255, 255, 255, 0.97);
        padding: 24px;
        border-radius: 24px;
        box-shadow: 0px 8px 24px rgba(155, 63, 115, 0.15);
        margin-bottom: 20px;
        border: 1px solid #f3d1e3;
        color: #3f3448;
    }

    .soft-card {
        background-color: rgba(255, 255, 255, 0.97);
        padding: 20px;
        border-radius: 20px;
        box-shadow: 0px 6px 18px rgba(126, 87, 194, 0.12);
        border: 1px solid #ead7ff;
        margin-bottom: 15px;
        color: #3f3448;
    }

    .title-box {
        background: linear-gradient(90deg, #f8c8dc, #d8b4f8);
        padding: 26px;
        border-radius: 25px;
        text-align: center;
        box-shadow: 0px 8px 24px rgba(155, 63, 115, 0.18);
        margin-bottom: 25px;
    }

    .title-box h1 {
        color: #ffffff !important;
        font-size: 44px;
        margin-bottom: 5px;
    }

    .title-box p {
        color: #ffffff !important;
        font-size: 18px;
        margin-top: 0px;
    }

    .stButton > button {
        background: linear-gradient(90deg, #e879b9, #b279f2);
        color: white !important;
        border: none;
        border-radius: 16px;
        padding: 12px 28px;
        font-weight: 700;
        box-shadow: 0px 6px 16px rgba(155, 63, 115, 0.22);
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #d95fa6, #9d63df);
        color: white !important;
        border: none;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(255,255,255,0.98);
        padding: 18px;
        border-radius: 18px;
        border: 1px solid #f3d1e3;
        box-shadow: 0px 5px 15px rgba(155, 63, 115, 0.12);
    }

    div[data-testid="stMetricLabel"] p {
        color: #6b5875 !important;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #9b3f73 !important;
        font-weight: 800;
    }

    div[data-testid="stMetricValue"] * {
        color: #9b3f73 !important;
    }

    .stTable * {
        color: #3f3448 !important;
    }

    .stDataFrame * {
        color: #3f3448 !important;
    }

    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        border-radius: 12px;
        border: 1px solid #e7b6d0;
        color: #3f3448 !important;
        background-color: #ffffff !important;
    }

    div[data-baseweb="select"] > div {
        border-radius: 12px;
        border-color: #e7b6d0;
        background-color: #ffffff !important;
        color: #3f3448 !important;
    }

    div[data-baseweb="select"] span {
        color: #3f3448 !important;
    }

    .footer {
        text-align: center;
        color: #7d4c98;
        font-size: 14px;
        margin-top: 30px;
    }

    iframe {
        border-radius: 18px;
    }

    /* Ajustes especiales para celular */
    @media only screen and (max-width: 768px) {
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            padding-top: 1rem !important;
            max-width: 100% !important;
        }

        .title-box {
            padding: 18px;
            border-radius: 18px;
        }

        .title-box h1 {
            font-size: 30px !important;
        }

        .title-box p {
            font-size: 14px !important;
        }

        .main-card {
            padding: 18px;
            border-radius: 18px;
        }

        .soft-card {
            padding: 16px;
            border-radius: 16px;
        }

        div[data-testid="stMetric"] {
            margin-bottom: 12px;
        }

        div[data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }

        h1 {
            font-size: 32px !important;
        }

        h2 {
            font-size: 26px !important;
        }

        h3 {
            font-size: 22px !important;
        }

        iframe {
            width: 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# CONFIGURACIÓN INICIAL
# -----------------------------

geolocator = Nominatim(user_agent="logistics_pro_app")

if "resultado_ruta" not in st.session_state:
    st.session_state.resultado_ruta = None

if "datos_ruta" not in st.session_state:
    st.session_state.datos_ruta = None

if "envios" not in st.session_state:
    st.session_state.envios = []


# -----------------------------
# FUNCIONES
# -----------------------------

def obtener_coordenadas(lugar):
    try:
        ubicacion = geolocator.geocode(lugar)
        if ubicacion:
            return ubicacion.latitude, ubicacion.longitude
        return None
    except Exception:
        return None


def obtener_ruta(origen_coord, destino_coord):
    try:
        lat1, lon1 = origen_coord
        lat2, lon2 = destino_coord

        url = (
            f"https://router.project-osrm.org/route/v1/driving/"
            f"{lon1},{lat1};{lon2},{lat2}"
            f"?overview=full&geometries=geojson"
        )

        respuesta = requests.get(url, timeout=15)

        if respuesta.status_code == 200:
            datos = respuesta.json()

            if datos["routes"]:
                ruta = datos["routes"][0]
                distancia_km = ruta["distance"] / 1000
                duracion_min = ruta["duration"] / 60
                coordenadas = ruta["geometry"]["coordinates"]
                return distancia_km, duracion_min, coordenadas

        return None
    except Exception:
        return None


def costo_base_por_unidad(tipo_unidad):
    if tipo_unidad == "Auto":
        return 8
    elif tipo_unidad == "Van":
        return 12
    elif tipo_unidad == "Camioneta":
        return 16
    elif tipo_unidad == "Tráiler":
        return 28
    return 10


def costo_extra_por_carga(tipo_carga):
    if tipo_carga == "Documentos":
        return 0
    elif tipo_carga == "Paquete pequeño":
        return 50
    elif tipo_carga == "Paquete mediano":
        return 100
    elif tipo_carga == "Mercancía":
        return 180
    elif tipo_carga == "Carga pesada":
        return 350
    return 0


def calcular_costo(distancia_km, tipo_unidad, tipo_carga, peso_kg, prioridad):
    costo_km = costo_base_por_unidad(tipo_unidad)
    costo_carga = costo_extra_por_carga(tipo_carga)
    costo_peso = peso_kg * 4

    subtotal = (distancia_km * costo_km) + costo_carga + costo_peso

    if prioridad == "Normal":
        incremento = 0
    elif prioridad == "Urgente":
        incremento = subtotal * 0.20
    elif prioridad == "Express":
        incremento = subtotal * 0.35
    else:
        incremento = 0

    total = subtotal + incremento
    return costo_km, costo_carga, costo_peso, incremento, total


def convertir_envios_csv(df):
    return df.to_csv(index=False).encode("utf-8")


# -----------------------------
# MENÚ LATERAL
# -----------------------------

st.sidebar.markdown("## 🌸 Logistics Pro")
st.sidebar.write("Sistema web de apoyo logístico")
st.sidebar.markdown("---")

pagina = st.sidebar.radio(
    "Menú principal",
    [
        "Inicio",
        "Calcular ruta y costo",
        "Registro de envíos",
        "Historial logístico",
        "Acerca del proyecto"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("Proyecto de Integradora")
st.sidebar.write("Carrera: Logística")


# -----------------------------
# PÁGINA DE INICIO
# -----------------------------

if pagina == "Inicio":
    st.markdown(
        """
        <div class="title-box">
            <h1>Logistics Pro</h1>
            <p>Aplicación web para la planeación de rutas logísticas</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="main-card">
            <h3>Bienvenida</h3>
            <p>
            Logistics Pro es una aplicación web diseñada para apoyar la planeación de entregas
            mediante el cálculo de rutas, tiempos aproximados, distancias y costos estimados de envío.
            </p>
            <p>
            Su objetivo es brindar una herramienta visual, sencilla y práctica para empresas o clientes
            que desean conocer información básica antes de realizar un traslado logístico.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="soft-card">
                <h3>🗺️ Rutas</h3>
                <p>Permite ingresar un punto de origen y destino para visualizar una ruta sugerida.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="soft-card">
                <h3>💗 Costos</h3>
                <p>Calcula un costo aproximado de envío según distancia, unidad, carga y prioridad.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="soft-card">
                <h3>📦 Envíos</h3>
                <p>Permite simular el registro de clientes, paquetes y estado de entrega.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### Objetivo del proyecto")

    st.info(
        "Desarrollar una aplicación web sencilla que permita calcular rutas logísticas "
        "entre un punto de origen y un punto de destino, mostrando distancia, tiempo estimado "
        "y costo aproximado del envío."
    )

    st.markdown("### Problema que atiende")

    st.write(
        "En muchos negocios o empresas pequeñas, la planeación de entregas se realiza de forma manual, "
        "lo que puede provocar retrasos, aumento en costos y poca claridad para el cliente. "
        "Esta aplicación busca apoyar la toma de decisiones en el proceso de distribución."
    )


# -----------------------------
# PÁGINA CALCULAR RUTA Y COSTO
# -----------------------------

elif pagina == "Calcular ruta y costo":
    st.markdown(
        """
        <div class="title-box">
            <h1>Ruta y costo</h1>
            <p>Calcula distancia, tiempo estimado y precio aproximado del envío</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="main-card">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        origen = st.text_input("Punto de origen", "Saltillo, Coahuila, México")

    with col2:
        destino = st.text_input("Punto de destino", "Monterrey, Nuevo León, México")

    col3, col4, col5 = st.columns(3)

    with col3:
        tipo_unidad = st.selectbox(
            "Tipo de unidad de transporte",
            ["Auto", "Van", "Camioneta", "Tráiler"]
        )

    with col4:
        tipo_carga = st.selectbox(
            "Tipo de carga",
            ["Documentos", "Paquete pequeño", "Paquete mediano", "Mercancía", "Carga pesada"]
        )

    with col5:
        prioridad = st.selectbox(
            "Prioridad del envío",
            ["Normal", "Urgente", "Express"]
        )

    peso_kg = st.number_input(
        "Peso aproximado del paquete o carga en kg",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

    calcular = st.button("Calcular ruta y costo")

    st.markdown('</div>', unsafe_allow_html=True)

    if calcular:
        if origen and destino:
            with st.spinner("Calculando ruta, distancia y costo..."):
                coord_origen = obtener_coordenadas(origen)
                coord_destino = obtener_coordenadas(destino)

                if coord_origen and coord_destino:
                    resultado = obtener_ruta(coord_origen, coord_destino)

                    if resultado:
                        distancia_km, duracion_min, coordenadas_ruta = resultado

                        costo_km, costo_carga, costo_peso, incremento, costo_total = calcular_costo(
                            distancia_km,
                            tipo_unidad,
                            tipo_carga,
                            peso_kg,
                            prioridad
                        )

                        st.session_state.resultado_ruta = resultado
                        st.session_state.datos_ruta = {
                            "origen": origen,
                            "destino": destino,
                            "coord_origen": coord_origen,
                            "coord_destino": coord_destino,
                            "tipo_unidad": tipo_unidad,
                            "tipo_carga": tipo_carga,
                            "peso_kg": peso_kg,
                            "prioridad": prioridad,
                            "costo_km": costo_km,
                            "costo_carga": costo_carga,
                            "costo_peso": costo_peso,
                            "incremento": incremento,
                            "costo_total": costo_total
                        }
                    else:
                        st.error("No se pudo calcular la ruta.")
                else:
                    st.error("No se encontraron coordenadas para el origen o destino.")
        else:
            st.warning("Por favor ingresa el origen y el destino.")

    if st.session_state.resultado_ruta and st.session_state.datos_ruta:
        distancia_km, duracion_min, coordenadas_ruta = st.session_state.resultado_ruta
        datos = st.session_state.datos_ruta

        st.success("Ruta y costo calculados correctamente")

        col_a, col_b, col_c, col_d = st.columns(4)

        with col_a:
            st.metric("Distancia aproximada", f"{distancia_km:.2f} km")

        with col_b:
            st.metric("Tiempo estimado", f"{duracion_min:.1f} min")

        with col_c:
            st.metric("Unidad", datos["tipo_unidad"])

        with col_d:
            st.metric("Costo estimado", f"${datos['costo_total']:,.2f} MXN")

        st.markdown("### Desglose del costo")

        tabla_costos = pd.DataFrame({
            "Concepto": [
                "Costo por kilómetro",
                "Costo extra por tipo de carga",
                "Costo por peso",
                "Incremento por prioridad",
                "Costo total estimado"
            ],
            "Cantidad": [
                f"${datos['costo_km']:.2f} MXN por km",
                f"${datos['costo_carga']:.2f} MXN",
                f"${datos['costo_peso']:.2f} MXN",
                f"${datos['incremento']:.2f} MXN",
                f"${datos['costo_total']:,.2f} MXN"
            ]
        })

        st.table(tabla_costos)

        coord_origen = datos["coord_origen"]
        coord_destino = datos["coord_destino"]

        mapa = folium.Map(
            location=[
                (coord_origen[0] + coord_destino[0]) / 2,
                (coord_origen[1] + coord_destino[1]) / 2
            ],
            zoom_start=8,
            tiles="CartoDB positron"
        )

        folium.Marker(
            location=coord_origen,
            popup="Origen",
            tooltip="Punto de origen",
            icon=folium.Icon(color="pink", icon="home")
        ).add_to(mapa)

        folium.Marker(
            location=coord_destino,
            popup="Destino",
            tooltip="Punto de destino",
            icon=folium.Icon(color="purple", icon="flag")
        ).add_to(mapa)

        ruta_mapa = [(lat, lon) for lon, lat in coordenadas_ruta]

        folium.PolyLine(
            ruta_mapa,
            weight=6,
            opacity=0.85,
            color="#d95fa6",
            tooltip="Ruta sugerida"
        ).add_to(mapa)

        st.markdown("### Mapa de la ruta sugerida")

        st_folium(mapa, height=450, use_container_width=True)

        st.info(
            "Nota: El costo mostrado es una estimación académica. En una empresa real "
            "se podrían considerar casetas, combustible, tráfico, rendimiento del vehículo, "
            "seguro de carga, maniobras y restricciones para unidades pesadas."
        )


# -----------------------------
# PÁGINA REGISTRO DE ENVÍOS
# -----------------------------

elif pagina == "Registro de envíos":
    st.markdown(
        """
        <div class="title-box">
            <h1>Registro de envíos</h1>
            <p>Captura información del cliente y del paquete</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Los envíos registrados se guardan durante la sesión actual. "
        "Puedes descargarlos en CSV para conservar el historial."
    )

    with st.form("formulario_envio"):
        col1, col2 = st.columns(2)

        with col1:
            cliente = st.text_input("Nombre del cliente")
            telefono = st.text_input("Teléfono del cliente")
            guia = st.text_input("Número de guía", "LP-001")
            origen_registro = st.text_input("Origen del envío", "Saltillo, Coahuila")

        with col2:
            destino_registro = st.text_input("Destino del envío", "Monterrey, Nuevo León")
            tipo_paquete = st.selectbox(
                "Tipo de paquete",
                ["Documentos", "Caja pequeña", "Caja mediana", "Caja grande", "Mercancía"]
            )
            peso_registro = st.number_input(
                "Peso aproximado en kg",
                min_value=0.0,
                value=5.0,
                step=1.0
            )
            estado = st.selectbox(
                "Estado del envío",
                ["Pendiente", "En ruta", "Entregado", "Cancelado"]
            )

        observaciones = st.text_area("Observaciones")

        guardar = st.form_submit_button("Guardar envío")

        if guardar:
            nuevo_envio = {
                "Fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "Guía": guia,
                "Cliente": cliente,
                "Teléfono": telefono,
                "Origen": origen_registro,
                "Destino": destino_registro,
                "Paquete": tipo_paquete,
                "Peso kg": peso_registro,
                "Estado": estado,
                "Observaciones": observaciones
            }

            st.session_state.envios.append(nuevo_envio)
            st.success("Envío registrado correctamente")

    if st.session_state.envios:
        st.markdown("### Últimos envíos registrados")
        df_envios = pd.DataFrame(st.session_state.envios)
        st.dataframe(df_envios, use_container_width=True)

        csv = convertir_envios_csv(df_envios)

        st.download_button(
            label="Descargar historial en CSV",
            data=csv,
            file_name="historial_envios_logistics_pro.csv",
            mime="text/csv"
        )
    else:
        st.info("Aún no hay envíos registrados.")


# -----------------------------
# PÁGINA HISTORIAL LOGÍSTICO
# -----------------------------

elif pagina == "Historial logístico":
    st.markdown(
        """
        <div class="title-box">
            <h1>Historial logístico</h1>
            <p>Resumen de envíos registrados durante la sesión</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.session_state.envios:
        df_envios = pd.DataFrame(st.session_state.envios)

        total_envios = len(df_envios)
        pendientes = len(df_envios[df_envios["Estado"] == "Pendiente"])
        en_ruta = len(df_envios[df_envios["Estado"] == "En ruta"])
        entregados = len(df_envios[df_envios["Estado"] == "Entregado"])
        cancelados = len(df_envios[df_envios["Estado"] == "Cancelado"])

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.metric("Total", total_envios)

        with col2:
            st.metric("Pendientes", pendientes)

        with col3:
            st.metric("En ruta", en_ruta)

        with col4:
            st.metric("Entregados", entregados)

        with col5:
            st.metric("Cancelados", cancelados)

        st.markdown("### Tabla de envíos")
        st.dataframe(df_envios, use_container_width=True)

        st.markdown("### Resumen por estado")

        resumen_estado = df_envios["Estado"].value_counts().reset_index()
        resumen_estado.columns = ["Estado", "Cantidad"]

        st.table(resumen_estado)

        csv = convertir_envios_csv(df_envios)

        st.download_button(
            label="Descargar historial en CSV",
            data=csv,
            file_name="historial_envios_logistics_pro.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "No hay envíos registrados todavía. Para agregar uno, entra a la página "
            "'Registro de envíos'."
        )


# -----------------------------
# PÁGINA ACERCA DEL PROYECTO
# -----------------------------

elif pagina == "Acerca del proyecto":
    st.markdown(
        """
        <div class="title-box">
            <h1>Acerca del proyecto</h1>
            <p>Información general del prototipo académico</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="main-card">
            <h3>Nombre del proyecto</h3>
            <p><b>Logistics Pro: Sistema web para la planeación de rutas logísticas</b></p>

            <h3>Descripción</h3>
            <p>
            Logistics Pro es un prototipo de aplicación web desarrollado con Python para apoyar
            la planeación de entregas logísticas. La aplicación permite calcular una ruta entre
            dos ubicaciones, visualizarla en un mapa y estimar el costo del envío.
            </p>

            <h3>Alcance del prototipo</h3>
            <p>
            El sistema permite realizar estimaciones básicas de distancia, tiempo y costo.
            También permite registrar envíos de manera simulada durante la sesión de uso.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Tecnologías utilizadas")

    st.write(
        "- Python\n"
        "- Streamlit\n"
        "- Folium\n"
        "- OpenStreetMap\n"
        "- OSRM\n"
        "- Pandas"
    )

    st.markdown("### Funcionamiento del registro de envíos")

    st.write(
        "La sección de registro de envíos almacena la información durante la sesión activa "
        "de la aplicación. Para conservar el historial, el usuario puede descargar los datos "
        "en formato CSV."
    )

    st.markdown("### Limitaciones")

    st.write(
        "- No considera tráfico en tiempo real.\n"
        "- No calcula casetas de cobro.\n"
        "- No guarda la información en una base de datos permanente.\n"
        "- No valida restricciones reales para tráileres o carga pesada.\n"
        "- El costo es únicamente una estimación académica."
    )

    st.markdown("### Mejoras futuras")

    st.write(
        "- Agregar inicio de sesión para usuarios.\n"
        "- Guardar envíos en una base de datos.\n"
        "- Generar reportes en PDF.\n"
        "- Calcular rutas con múltiples paradas.\n"
        "- Agregar cálculo de combustible y casetas.\n"
        "- Agregar dashboard administrativo."
    )


# -----------------------------
# PIE DE PÁGINA
# -----------------------------

st.markdown(
    """
    <div class="footer">
        Logistics Pro | Proyecto académico de logística
    </div>
    """,
    unsafe_allow_html=True
)


# ruta cd "C:\Users\OnePiece\Documents\Freddy\UTC\Programas Python\Proyecto Logistica"
# python -m streamlit run App.py
# https://logistics-pro-gfm3txkb6l4vdkcgxhs.streamlit.app