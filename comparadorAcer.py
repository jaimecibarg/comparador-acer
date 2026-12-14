import os
import streamlit as st
from google import genai
from PIL import Image

st.set_page_config(page_title="Asistente Ventas Retail Chile", page_icon="💻", layout="centered")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)
ADMIN_PASS = st.secrets.get("ADMIN_PASS", "1234")


# Memoria temporal (solo por si subes algo urgente desde el celular)
@st.cache_resource
def obtener_memoria_temporal():
    return {"imagen": None}

memoria = obtener_memoria_temporal()

# Función que busca primero la foto fija en GitHub, y si no hay, revisa la temporal
def obtener_stock_activo():
    for nombre in ["stock.jpg", "stock.jpeg", "stock.png", "stock.webp"]:
        if os.path.exists(nombre):
            return Image.open(nombre), f"Archivo fijo en repositorio ({nombre})"
    if memoria["imagen"] is not None:
        return memoria["imagen"], "Foto temporal en memoria"
    return None, None

imagen_stock, origen_stock = obtener_stock_activo()

# ==============================================================================
# BARRA LATERAL: SOLO PARA EL ADMINISTRADOR (TÚ)
# ==============================================================================
with st.sidebar:
    st.header("🔐 Administración de Stock")
    clave = st.text_input("Contraseña de encargado:", type="password")
    
    if clave == ADMIN_PASS:
        st.success("Acceso autorizado")
        st.caption("Nota: Si subiste 'stock.jpg' a GitHub, ese archivo tiene prioridad permanente.")
        archivo_foto = st.file_uploader(
            "Subir foto temporal del día (opcional):",
            type=["jpg", "jpeg", "png", "webp"]
        )
        if archivo_foto is not None:
            memoria["imagen"] = Image.open(archivo_foto)
            st.rerun()
            
        if imagen_stock is not None:
            st.image(imagen_stock, caption=f"Activo: {origen_stock}", use_container_width=True)
            if memoria["imagen"] is not None and st.button("🗑️ Borrar foto temporal"):
                memoria["imagen"] = None
                st.rerun()
    elif clave != "":
        st.error("Contraseña incorrecta")

# ==============================================================================
# VISTA PÚBLICA PARA TODOS LOS VENDEDORES DE LA TIENDA
# ==============================================================================
st.title("💻 Asistente de Ventas Retail")

if imagen_stock is not None:
    st.success("🟢 Stock de tienda activo (puedes buscar por código SKU).")
else:
    st.info("⚪ Modo catálogo general (aún no se ha subido el archivo 'stock.jpg' a GitHub).")

tab_ficha, tab_comparador = st.tabs(["📋 Ficha Técnica (Modelo o SKU)", "⚔️ Comparador Neutro"])

# ==============================================================================
# PESTAÑA 1: FICHA TÉCNICA COMPLETA (CON ESCÁNER DE CÁMARA + SKU)
# ==============================================================================
with tab_ficha:
    st.subheader("🔍 Buscar Equipo por Cámara, SKU o Modelo")
    
    # Nuevo: Escáner con cámara del celular
    with st.expander("📷 Escanear etiqueta o código SKU con la cámara", expanded=False):
        foto_etiqueta = st.camera_input("Apunta al código SKU o a la etiqueta de precio del mesón:")
    
    consulta_equipo = st.text_input("O escribe el código SKU / modelo manualmente:")
    precio_tienda = st.number_input("Precio en sala ($ CLP - Opcional):", min_value=0, step=10000, value=0)

    if st.button("📋 Obtener Ficha Completa", type="primary", use_container_width=True):
        if not consulta_equipo and foto_etiqueta is None:
            st.warning("Escanea una etiqueta con la cámara o escribe un código/modelo.")
        else:
            with st.spinner("Leyendo etiqueta, cruzando con el stock y armando ficha..."):
                imagen_camara = Image.open(foto_etiqueta) if foto_etiqueta is not None else None
                
                prompt_ficha = f"""
                Eres un especialista técnico neutro de retail tecnológico en Chile (Ripley).
                El vendedor solicita la ficha técnica completa de un notebook.
                Texto ingresado manualmente (si hay): "{consulta_equipo}".
                {f"Precio referencia en tienda: ${precio_tienda:,} CLP." if precio_tienda > 0 else ""}

                INSTRUCCIÓN CRÍTICA DE IDENTIFICACIÓN:
                1. Si se adjuntó una FOTO DE ETIQUETA / CÓDIGO DE BARRAS tomada con la cámara, lee primero el código SKU (ej. 2000...) o el modelo que aparece impreso en esa etiqueta.
                2. Luego, si también está adjunta la IMAGEN DEL LISTADO DE STOCK de la tienda, busca ese código SKU o modelo dentro del listado de stock para confirmar su configuración exacta.
                3. Si no hay imagen de stock o el código no aparece, usa el modelo leído de la etiqueta o escrito por el vendedor. NO inventes un equipo si solo ves números sin coincidencia; pide al vendedor enfocar mejor la etiqueta o escribir el modelo.

                Entrega la ficha técnica ordenada con estas secciones:
                ### 💻 Identificación del Equipo
                - **Código SKU / Modelo exacto:**
                - **Año del modelo / Lanzamiento:**
                - **Peso aproximado:**

                ### 🧠 Procesador y Gráficos
                - **Procesador (CPU):** (Modelo, generación, año de lanzamiento, núcleos y velocidad máxima GHz)
                - **Tarjeta Gráfica (GPU):** (Integrada o dedicada RTX/Radeon, VRAM y TGP en Watts)

                ### 🛠️ Memoria RAM y Almacenamiento (Upgrade)
                - **RAM instalada:** (Cantidad y tipo DDR4 / DDR5 / LPDDR5)
                - **¿RAM soldada o ranuras?:** (Aclarar si viene soldada o tiene slots SO-DIMM)
                - **Capacidad máxima de RAM:** (Hasta cuánto se puede ampliar)
                - **Almacenamiento SSD:** (Capacidad y tipo NVMe)
                - **Ranuras adicionales:** (¿Permite agregar un segundo disco SSD M.2?)

                ### 🖥️ Pantalla y Diseño
                - **Tipo y Resolución:** (Tamaño, FHD/WUXGA, panel IPS/TN/OLED)
                - **Tasa de refresco:** (60Hz, 120Hz, 144Hz o 165Hz)
                - **Brillo y Color:** (Nits aproximados y cobertura sRGB)
                - **Ángulo de apertura (bisagra):** (Ej. 135°, 140°, 180°)

                ### 🔋 Batería y Carga
                - **Capacidad:** (En Wh y equivalente aproximado en mAh, composición Ion-Litio/Polímero)
                - **Duración real estimada:** (Horas en uso oficina/estudio vs uso exigente)
                - **Cargador / Carga máxima:** (Potencia en Watts del cargador incluido)

                ### 🗣️ Resumen Neutro para el Vendedor
                - Explica en 3 líneas para qué perfil de cliente es ideal este equipo.
                """

                contenido_ficha = [prompt_ficha]
                if imagen_camara is not None:
                    contenido_ficha.append(imagen_camara)
                if imagen_stock is not None:
                    contenido_ficha.append(imagen_stock)

                contenido_ficha = [prompt_ficha]
                if imagen_stock is not None:
                    contenido_ficha.append(imagen_stock)

                try:
                    respuesta = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=contenido_ficha,
                    )
                    st.divider()
                    st.markdown(respuesta.text)
                except Exception as e:
                    st.error(f"Error al consultar el equipo: {e}")
# ==============================================================================
# PESTAÑA 2: COMPARADOR NEUTRO (LEE EL STOCK FIJO DE GITHUB)
# ==============================================================================
with tab_comparador:
    st.subheader("⚔️ Comparador Objetivo de Notebooks")
    st.write("Ingresa dos modelos o dos códigos SKU del stock de tienda para compararlos.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🔵 Opción A**")
        equipo_a = st.text_area(
            "Modelo o SKU Opción A:",
            placeholder="Ej: 2000408299608 o HP Victus 15 i5-13420H RTX 3050",
            height=100
        )
        precio_a = st.number_input("Precio Opción A ($ CLP - Opcional):", min_value=0, step=10000, value=0)


    with col2:
        st.markdown("**🟣 Opción B**")
        equipo_b = st.text_area(
            "Modelo o SKU Opción B:",
            placeholder="Ej: Acer Nitro V 15 i5-13420H RTX 4050 16GB 165Hz",
            height=100
        )
        precio_b = st.number_input("Precio Opción B ($ CLP - Opcional):", min_value=0, step=10000, value=0)


    perfil_cliente = st.selectbox(
        "¿Qué perfil tiene el cliente?",
        ("Estudiantes / Uso diario / Oficina", "Gaming / Competitivo", "Diseño Gráfico / Arquitectura / Edición", "Portabilidad / Viajes / Batería")
    )

    if st.button("⚖️ Comparar con Criterio Neutro", type="primary", use_container_width=True):
        if not equipo_a or not equipo_b:
            st.warning("Por favor ingresa ambos equipos o códigos SKU para comparar.")
        else:
            with st.spinner("Leyendo códigos, hardware y precios..."):
                prompt_comp = f"""
                Eres un asesor experto y 100% neutro de retail tecnológico en Chile (Ripley).
                Un vendedor necesita comparar dos equipos para recomendar honestamente la mejor opción a un cliente cuyo perfil es: {perfil_cliente}.

                - Opción A: {equipo_a} {f"(Precio: ${precio_a:,} CLP)" if precio_a > 0 else "(Precio no especificado)"}
                - Opción B: {equipo_b} {f"(Precio: ${precio_b:,} CLP)" if precio_b > 0 else "(Precio no especificado)"}


                INSTRUCCIÓN CRÍTICA DE IDENTIFICACIÓN:
                - Si se adjuntó una imagen de stock/inventario, busca los códigos de Opción A y Opción B DENTRO DE LA IMAGEN y lee exactamente qué marca, modelo y hardware corresponden a cada fila.
                - Si no hay imagen y alguno es solo un código numérico que no conoces con certeza, NO inventes un modelo; pide al vendedor que suba la foto del stock o escriba el nombre del equipo.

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

                contenido_comp = [prompt_comp]
                if imagen_stock is not None:
                    contenido_comp.append(imagen_stock)

                try:
                    resp_comp = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=contenido_comp,
                    )
                    st.divider()
                    st.markdown(resp_comp.text)
                except Exception as e:
                    st.error(f"Ocurrió un error al comparar: {e}")





