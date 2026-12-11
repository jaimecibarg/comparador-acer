import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Asistente Ventas Retail Chile", page_icon="💻", layout="centered")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

st.title("💻 Asistente Neutro de Ventas Retail")
st.write("Consulta fichas técnicas por modelo o código SKU y compara equipos con criterio objetivo.")

tab_ficha, tab_comparador = st.tabs(["📋 Ficha Técnica (Modelo o SKU)", "⚔️ Comparador Neutro"])

# ==============================================================================
# PESTAÑA 1: FICHA TÉCNICA COMPLETA (POR MODELO O CÓDIGO SKU DE TIENDA)
# ==============================================================================
with tab_ficha:
    st.subheader("🔍 Buscar Equipo por Modelo o Código (SKU)")
    st.caption("Ejemplo: 2000408299608 o Acer Nitro V 15 ANV15-51")
    
    consulta_equipo = st.text_input("Ingresa código de producto Ripley o modelo exacto:")
    precio_tienda = st.number_input("Precio en sala ($ CLP - Opcional):", min_value=0, step=10000, value=0)

    if st.button("📋 Buscar Ficha Completa", type="primary", use_container_width=True):
        if not consulta_equipo:
            st.warning("Ingresa un código SKU o nombre de modelo.")
        else:
            with st.spinner("Consultando especificaciones en web y catálogos..."):
                prompt_ficha = f"""
                Eres un especialista técnico neutro de retail tecnológico en Chile (Ripley).
                Busca información real en la web (incluyendo catálogos de Ripley Chile y fichas oficiales del fabricante) sobre este producto: "{consulta_equipo}".
                {f"Precio referencia en tienda: ${precio_tienda:,} CLP." if precio_tienda > 0 else ""}

                Si el usuario ingresó un código numérico (SKU como 2000408299608), primero identifica exactamente qué marca, modelo y configuración corresponde a ese código en Chile.

                Luego entrega la ficha técnica completa y ordenada usando EXACTAMENTE estas secciones con viñetas claras:
                ### 💻 Identificación del Equipo
                - **Marca y Modelo exacto:**
                - **Año del modelo / Lanzamiento:**
                - **Peso aproximado:**

                ### 🧠 Procesador y Gráficos
                - **Procesador (CPU):** (Modelo, generación, año de lanzamiento, núcleos y velocidad máxima GHz)
                - **Tarjeta Gráfica (GPU):** (Integrada o dedicada RTX/Radeon, VRAM y TGP en Watts si aplica)

                ### 🛠️ Memoria RAM y Almacenamiento (Upgrade)
                - **RAM instalada:** (Cantidad y tipo DDR4 / DDR5 / LPDDR5)
                - **¿RAM soldada o ranuras?:** (Aclarar si viene soldada o tiene slots SO-DIMM)
                - **Capacidad máxima de RAM:** (Hasta cuánto se puede ampliar)
                - **Almacenamiento SSD:** (Capacidad y tipo NVMe)
                - **Ranuras adicionales:** (¿Permite agregar un segundo disco SSD M.2?)

                ### 🖥️ Pantalla y Diseño
                - **Tipo y Resolución:** (Tamaño, FHD/WUXGA, panel IPS/TN/OLED)
                - **Tasa de refresco:** (60Hz, 120Hz, 144Hz o 165Hz - verifica el dato exacto del modelo)
                - **Brillo y Color:** (Nits aproximados y cobertura sRGB)
                - **Ángulo de apertura (bisagra):** (Ej. 135°, 140°, 180°)

                ### 🔋 Batería y Carga
                - **Capacidad:** (En Wh y equivalente aproximado en mAh, composición Ion-Litio/Polímero)
                - **Duración real estimada:** (Horas en uso oficina/estudio vs uso exigente)
                - **Cargador / Carga máxima:** (Potencia en Watts del cargador incluido)

                ### 🗣️ Resumen Neutro para el Vendedor
                - Explica en 3 líneas para qué perfil de cliente es ideal este equipo y cuál es su punto más fuerte.
                """
                try:
                    respuesta = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt_ficha,
                    )
                    st.divider()
                    st.markdown(respuesta.text)
                except Exception as e:
                    st.error(f"Error al consultar el equipo: {e}")

# ==============================================================================
# PESTAÑA 2: COMPARADOR NEUTRO ENTRE DOS EQUIPOS (MODELO O SKU)
# ==============================================================================
with tab_comparador:
    st.subheader("⚔️ Comparador Objetivo de Notebooks")
    st.write("Compara dos modelos o códigos SKU de tienda y descubre cuál conviene más según el cliente.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🔵 Opción A**")
        equipo_a = st.text_area(
            "Modelo o SKU Opción A:",
            placeholder="Ej: 2000408299608 o HP Victus 15 i5-13420H RTX 3050",
            height=100
        )
        precio_a = st.number_input("Precio Opción A ($ CLP):", min_value=0, step=10000, value=749990)

    with col2:
        st.markdown("**🟣 Opción B**")
        equipo_b = st.text_area(
            "Modelo o SKU Opción B:",
            placeholder="Ej: Acer Nitro V 15 i5-13420H RTX 4050 16GB 165Hz",
            height=100
        )
        precio_b = st.number_input("Precio Opción B ($ CLP):", min_value=0, step=10000, value=799990)

    perfil_cliente = st.selectbox(
        "¿Qué perfil tiene el cliente?",
        ("Estudiantes / Uso diario / Oficina", "Gaming / Competitivo", "Diseño Gráfico / Arquitectura / Edición", "Portabilidad / Viajes / Batería")
    )
    if st.button("⚖️ Comparar con Criterio Neutro", type="primary", use_container_width=True):
        if not equipo_a or not equipo_b:
            st.warning("Por favor ingresa ambos equipos o códigos SKU para comparar.")
        else:
            with st.spinner("Analizando hardware, precios y perfil del cliente..."):
                prompt_comp = f"""
                Eres un asesor experto y 100% neutro de retail tecnológico en Chile (Ripley).
                Un vendedor necesita comparar dos equipos para recomendar honestamente la mejor opción a un cliente cuyo perfil es: {perfil_cliente}.

                - Opción A: {equipo_a} (Precio: ${precio_a:,} CLP)
                - Opción B: {equipo_b} (Precio: ${precio_b:,} CLP)

                Si alguno de los datos es un código SKU de Ripley Chile (ej. 2000408299608), identifícalo primero con su modelo y hardware real.

                Responde de forma clara, estructurada y objetiva usando estas secciones:
                ### 🏆 Veredicto: ¿Cuál conviene más para {perfil_cliente}?
                (Elige claramente la Opción A o la Opción B como ganadora para este perfil y explica por qué en 3 líneas, considerando rendimiento y precio en CLP).

                ### ⚙️ Duelo Técnico (CPU, GPU y Pantalla)
                (Compara procesadores, tarjetas gráficas/TGP, tipo de panel, nits y tasa de refresco Hz. Respeta datos reales como 165Hz en líneas gamer Acer actuales o 144Hz en HP Victus).

                ### 🛠️ Ampliación (RAM y SSD) y 🔋 Batería
                (Compara memoria soldada vs ranuras libres, máximo de RAM, slots M.2 extra y autonomía real en horas).

                ### ⚖️ ¿Cuándo elegir la otra opción?
                (Explica brevemente en qué caso tendría sentido llevarse el equipo que quedó en segundo lugar).

                ### 📲 Resumen corto para WhatsApp
                (Redacta un mensaje breve, cordial y neutro con los puntos clave de ambos equipos para enviárselo al cliente).
                """

                try:
                    resp_comp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt_comp,
                    )
                    st.divider()
                    st.markdown(resp_comp.text)
                except Exception as e:
                    st.error(f"Ocurrió un error al comparar: {e}")

