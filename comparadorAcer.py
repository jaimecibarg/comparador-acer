import os
import streamlit as st
from google import genai
from PIL import Image
from datetime import datetime, timedelta
from fpdf import FPDF


st.set_page_config(page_title="Asistente Ventas Retail Chile", page_icon="💻", layout="centered")

API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)
ADMIN_PASS = st.secrets.get("ADMIN_PASS", "1234")


@st.cache_resource
def obtener_memoria_temporal():
    return {"imagen": None}

memoria = obtener_memoria_temporal()

def obtener_stock_activo():
    for nombre in ["stock.jpg", "stock.jpeg", "stock.png", "stock.webp"]:
        if os.path.exists(nombre):
            return Image.open(nombre), f"Archivo fijo en repositorio ({nombre})"
    if memoria["imagen"] is not None:
        return memoria["imagen"], "Foto temporal en memoria"
    return None, None

imagen_stock, origen_stock = obtener_stock_activo()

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

st.title("💻 Asistente de Ventas Retail")

if imagen_stock is not None:
    st.success("🟢 Stock de tienda activo (puedes buscar por código SKU).")
else:
    st.info("⚪ Modo catálogo general (aún no se ha subido el archivo 'stock.jpg' a GitHub).")

tab_ficha, tab_comparador, tab_cotizacion = st.tabs([
    "📋 Ficha Técnica", 
    "⚔️ Comparador", 
    "📄 Cotización PDF"
])

with tab_ficha:
    st.subheader("🔍 Buscar Equipo por Cámara, SKU o Modelo")
    
    with st.expander("📷 Escanear etiqueta o código SKU con la cámara", expanded=False):
        foto_etiqueta = st.camera_input("Apunta al código SKU o a la etiqueta de precio del mesón:", key="cam_ficha")
    
    consulta_equipo = st.text_input("O escribe el código SKU / modelo manualmente:")
    precio_tienda = st.number_input("Precio en sala ($ CLP - Opcional):", min_value=0, step=10000, value=0)
    uso_especifico = st.text_input(
        "🎮 Juegos o programas que busca correr el cliente (Opcional):",
        placeholder="Ej: Fortnite, Valorant, GTA V, AutoCAD, Revit, Adobe Premiere..."
    )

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

                ### 🎮 Simulador de Juegos y Programas (Rendimiento Real)
                - Si el vendedor escribió juegos o programas en "{uso_especifico}", evalúa cada uno indicando:
                  * **En Juegos:** FPS aproximados en resolución 1080p y qué calidad gráfica usar (Baja, Media, Alta o Ultra), aclarando si aprovecha los Hz de la pantalla del equipo.
                  * **En Programas Profesionales (Diseño/Ingeniería/Edición):** Nivel de fluidez real (Básico, Fluido, Profesional) y si requiere ampliar RAM para proyectos pesados.
                - Si no se escribieron juegos/programas específicos, estima el rendimiento general del equipo en los 3 títulos/programas más populares acordes a su gama (ej. Valorant/Fortnite en gamers, o paquete Office/Canva/AutoCAD ligero en oficina).

                ### 🗣️ Resumen Neutro para el Vendedor
                - Explica en 3 líneas para qué perfil de cliente es ideal este equipo.
                """

                contenido_ficha = [prompt_ficha]
                if imagen_camara is not None:
                    contenido_ficha.append(imagen_camara)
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
with tab_comparador:
    st.subheader("⚔️ Comparador Objetivo de Notebooks")
    st.write("Escanea las etiquetas con la cámara o escribe los modelos / códigos SKU.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🔵 Opción A**")
        with st.expander("📷 Escanear etiqueta Opción A"):
            foto_a = st.camera_input("Apunta a la etiqueta A:", key="cam_a")
        equipo_a = st.text_area(
            "O escribe Modelo / SKU A:",
            placeholder="Ej: 2000408299608 o HP Victus 15",
            height=90
        )
        precio_a = st.number_input("Precio Opción A ($ CLP - Opcional):", min_value=0, step=10000, value=0)

    with col2:
        st.markdown("**🟣 Opción B**")
        with st.expander("📷 Escanear etiqueta Opción B"):
            foto_b = st.camera_input("Apunta a la etiqueta B:", key="cam_b")
        equipo_b = st.text_area(
            "O escribe Modelo / SKU B:",
            placeholder="Ej: Acer Nitro V 15 RTX 4050",
            height=90
        )
        precio_b = st.number_input("Precio Opción B ($ CLP - Opcional):", min_value=0, step=10000, value=0)

    perfil_cliente = st.selectbox(
        "¿Qué perfil tiene el cliente?",
        ("Estudiantes / Uso diario / Oficina", "Gaming / Competitivo", "Diseño Gráfico / Arquitectura / Edición", "Portabilidad / Viajes / Batería")
    )

    if st.button("⚖️ Comparar con Criterio Neutro", type="primary", use_container_width=True):
        if (not equipo_a and foto_a is None) or (not equipo_b and foto_b is None):
            st.warning("Por favor escanea o escribe ambos equipos (Opción A y Opción B) para comparar.")
        else:
            with st.spinner("Leyendo etiquetas, cruzando con el stock y comparando..."):
                img_cam_a = Image.open(foto_a) if foto_a is not None else None
                img_cam_b = Image.open(foto_b) if foto_b is not None else None

                prompt_comp = f"""
                Eres un asesor experto y 100% neutro de retail tecnológico en Chile (Ripley).
                Un vendedor necesita comparar dos equipos para recomendar honestamente la mejor opción a un cliente cuyo perfil es: {perfil_cliente}.

                - Texto Opción A (si se escribió): {equipo_a if equipo_a else "Ver foto etiqueta Opción A"} {f"(Precio: ${precio_a:,} CLP)" if precio_a > 0 else "(Precio no especificado)"}
                - Texto Opción B (si se escribió): {equipo_b if equipo_b else "Ver foto etiqueta Opción B"} {f"(Precio: ${precio_b:,} CLP)" if precio_b > 0 else "(Precio no especificado)"}

                INSTRUCCIÓN CRÍTICA DE IDENTIFICACIÓN:
                1. Revisa si se adjuntaron fotos de etiquetas para la Opción A y/o la Opción B, y lee el código SKU (ej. 2000...) o modelo impreso en cada una.
                2. Si también está adjunta la IMAGEN DEL LISTADO DE STOCK de la tienda, busca los códigos SKU o modelos de ambas opciones dentro de ese listado para confirmar su configuración exacta.
                3. Si no hay imagen de stock y alguno es solo un código numérico que no conoces con certeza, NO inventes un modelo; pide al vendedor que enfoque mejor la etiqueta o escriba el nombre del equipo.

                Responde de forma clara, estructurada y objetiva usando estas secciones:
                ### 🏆 Veredicto: ¿Cuál conviene más para {perfil_cliente}?
                (Elige claramente la Opción A o la Opción B como ganadora para este perfil y explica por qué en 3 líneas, considerando rendimiento y precio en CLP si fue ingresado).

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
                if img_cam_a is not None:
                    contenido_comp.append("FOTO DE ETIQUETA OPCIÓN A:")
                    contenido_comp.append(img_cam_a)
                if img_cam_b is not None:
                    contenido_comp.append("FOTO DE ETIQUETA OPCIÓN B:")
                    contenido_comp.append(img_cam_b)
                if imagen_stock is not None:
                    contenido_comp.append("IMAGEN DEL LISTADO DE STOCK DE LA TIENDA:")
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
def formatear_rut_chileno(rut_raw):
    limpio = "".join(c for c in str(rut_raw).upper() if c.isdigit() or c == "K")
    if len(limpio) < 2:
        return limpio
    cuerpo, dv = limpio[:-1], limpio[-1]
    cuerpo_puntos = f"{int(cuerpo):,}".replace(",", ".") if cuerpo.isdigit() else cuerpo
    return f"{cuerpo_puntos}-{dv}"

def limpiar_txt(texto):
    return str(texto).encode("latin-1", "replace").decode("latin-1")

def crear_pdf_cotizacion(cliente, fecha_str, valida_str, items, vendedor):
    pdf = FPDF(orientation="P", unit="mm", format="Letter")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    
    pdf.set_font("Helvetica", "", 15)
    pdf.set_xy(15, 15)
    pdf.cell(100, 7, "Comercial Eccsa S.A.", ln=1)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_x(15)
    pdf.cell(100, 4.8, limpiar_txt("Arauco #561, Valdivia, Región de Los Ríos"), ln=1)
    pdf.set_x(15)
    pdf.cell(100, 4.8, "RUT: 83.382.700-6", ln=1)
    pdf.set_x(15)
    pdf.cell(100, 4.8, "Fono: 63-2-362300", ln=1)

    if os.path.exists("logo_top.png"):
        pdf.image("logo_top.png", x=142, y=14, w=58)
    else:
        pdf.set_fill_color(45, 45, 45)
        pdf.rect(142, 15, 58, 14, style="F")
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_xy(142, 18)
        pdf.cell(58, 8, "R I P L E Y . c o m", align="C")
        pdf.set_text_color(0, 0, 0)

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(15, 45)
    pdf.cell(115, 5, "Cliente", border="B", ln=1)
    
    pdf.set_font("Helvetica", "", 9.5)
    datos_cliente = [
        ("Nombre:", cliente["nombre"]),
        ("RUT:", cliente["rut"]),
        ("Email:", cliente["email"]),
        ("Dirección:", cliente["direccion"]),
        ("Ciudad:", cliente["ciudad"]),
        ("Fono:", cliente["fono"]),
    ]
    y_cli = 51
    for etiqueta, valor in datos_cliente:
        pdf.set_xy(15, y_cli)
        pdf.cell(22, 4.8, limpiar_txt(etiqueta))
        pdf.cell(93, 4.8, limpiar_txt(valor))
        y_cli += 4.8

    pdf.line(135, 38, 135, 81)
    pdf.set_font("Helvetica", "", 17)
    pdf.set_xy(138, 38)
    pdf.cell(62, 8, limpiar_txt("Cotización"), border="B", ln=1)
    
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(138, 48)
    pdf.cell(21, 5, "Fecha:")
    pdf.cell(43, 5, limpiar_txt(fecha_str), ln=1)
    pdf.set_xy(138, 53.5)
    pdf.cell(21, 5, limpiar_txt("Válida hasta:"))
    pdf.cell(43, 5, limpiar_txt(valida_str), ln=1)

    y_tabla = 86
    anchos = [28, 92, 13, 26, 26]
    headers = ["Código", "Descripción", "Cant.", "Precio", "Total"]
    
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_xy(15, y_tabla)
    for w, h in zip(anchos, headers):
        pdf.cell(w, 6.5, limpiar_txt(h), border=1, align="C")
    
    pdf.set_font("Helvetica", "", 8.5)
    total_general = 0
    for i in range(15):
        y_fila = y_tabla + 6.5 + (i * 6.2)
        pdf.set_xy(15, y_fila)
        if i < len(items):
            it = items[i]
            subtotal = int(it["cant"]) * int(it["precio"])
            total_general += subtotal
            pdf.cell(anchos[0], 6.2, limpiar_txt(it["codigo"]), border=1, align="C")
            pdf.cell(anchos[1], 6.2, limpiar_txt(it["desc"])[:54], border=1, align="L")
            pdf.cell(anchos[2], 6.2, str(it["cant"]), border=1, align="C")
            pdf.cell(anchos[3], 6.2, f"${int(it['precio']):,}".replace(",", "."), border=1, align="R")
            pdf.cell(anchos[4], 6.2, f"${subtotal:,}".replace(",", "."), border=1, align="R")
        else:
            for w in anchos:
                pdf.cell(w, 6.2, "", border=1)

    y_total = y_tabla + 6.5 + (15 * 6.2)
    pdf.set_xy(15 + anchos[0] + anchos[1] + anchos[2], y_total)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(anchos[3], 6.5, "TOTAL:", border=1, align="C")
    pdf.cell(anchos[4], 6.5, f"${total_general:,}".replace(",", "."), border=1, align="R")
    
    pdf.set_xy(15, y_total + 7.5)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(185, 5, "Precios incluyen IVA.", align="R")

    y_nota = y_total + 16
    pdf.set_xy(15, y_nota)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(18, 6, "NOTA:")
    pdf.rect(35, y_nota, 165, 13)
    pdf.set_xy(37, y_nota + 1.5)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(161, 4.5, limpiar_txt("Precios normales sin descuento con tarjeta ripley, débito ripley o chek. Productos sujetos a stock."))

    y_pie = y_nota + 24
    pdf.set_xy(15, y_pie)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(23, 5, "Atendido por:")
    pdf.cell(75, 5, limpiar_txt(vendedor), border="B")

    if os.path.exists("logo_bottom.png"):
        pdf.image("logo_bottom.png", x=145, y=y_pie - 4, w=55)
    else:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_xy(135, y_pie - 1)
        pdf.cell(42, 5, "lo tenemos todo +", align="R")
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_xy(178, y_pie - 3)
        pdf.cell(20, 8, "R", align="C")
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_xy(178, y_pie + 4)
        pdf.cell(20, 4, ".com", align="C")

    return bytes(pdf.output())
with tab_cotizacion:
    st.subheader("📄 Generador de Cotización Ripley Valdivia")
    st.write("Completa los datos del cliente y agrega los productos para descargar el PDF.")

    if "items_cotizacion" not in st.session_state:
        st.session_state["items_cotizacion"] = []
    if "datos_guardados" not in st.session_state:
        st.session_state["datos_guardados"] = {
            "nombre": "", "rut": "", "email": "", "direccion": "", "ciudad": "Valdivia", "fono": "", "vendedor": ""
        }

    from zoneinfo import ZoneInfo
    hoy_str = datetime.now(ZoneInfo("America/Santiago")).strftime("%d/%m/%Y")

    with st.form("form_datos_cliente"):
        st.markdown("#### 👤 Datos del Cliente y Vendedor")
        c_cli1, c_cli2 = st.columns(2)
        with c_cli1:
            cli_nombre = st.text_input("Nombre completo:", value=st.session_state["datos_guardados"]["nombre"], placeholder="Ej: Juan Pérez González")
            cli_rut_raw = st.text_input("RUT del cliente (sin puntos ni guion):", value=st.session_state["datos_guardados"]["rut"], placeholder="Ej: 16123456k")
            cli_email = st.text_input("Email:", value=st.session_state["datos_guardados"]["email"], placeholder="cliente@correo.cl")
        with c_cli2:
            cli_direccion = st.text_input("Dirección:", value=st.session_state["datos_guardados"]["direccion"], placeholder="Ej: Picarte 1234")
            cli_ciudad = st.text_input("Ciudad:", value=st.session_state["datos_guardados"]["ciudad"])
            cli_fono = st.text_input("Teléfono:", value=st.session_state["datos_guardados"]["fono"], placeholder="Ej: +56 9 8765 4321")

        c_fec1, c_fec2, c_vend = st.columns(3)
        with c_fec1:
            fecha_hoy = st.text_input("Fecha:", value=hoy_str)
        with c_fec2:
            fecha_valida = st.text_input("Válida hasta:", value="Cotización válida por 1 día")
        with c_vend:
            nombre_vendedor = st.text_input("Atendido por:", value=st.session_state["datos_guardados"]["vendedor"], placeholder="Tu nombre")

        if st.form_submit_button("💾 Guardar Datos del Cliente y Vendedor", use_container_width=True):
            rut_formateado = formatear_rut_chileno(cli_rut_raw)
            st.session_state["datos_guardados"] = {
                "nombre": cli_nombre,
                "rut": rut_formateado,
                "email": cli_email,
                "direccion": cli_direccion,
                "ciudad": cli_ciudad,
                "fono": cli_fono,
                "vendedor": nombre_vendedor
            }
            st.success(f"✅ Datos guardados (RUT: {rut_formateado} | Atendido por: {nombre_vendedor})")

    st.divider()

    st.markdown("#### 🛒 Agregar Productos a la Tabla")
    
    if "temp_sku" in st.session_state:
        st.session_state["cot_sku"] = st.session_state.pop("temp_sku")
    if "temp_desc" in st.session_state:
        st.session_state["cot_desc"] = st.session_state.pop("temp_desc")

    if "cot_sku" not in st.session_state:
        st.session_state["cot_sku"] = ""
    if "cot_desc" not in st.session_state:
        st.session_state["cot_desc"] = ""

    c_p1, c_p2 = st.columns([1, 2])
    with c_p1:
        prod_codigo = st.text_input("Código SKU:", key="cot_sku", placeholder="Ej: 2000408299608")
    with c_p2:
        prod_desc = st.text_input("Descripción del equipo / accesorio:", key="cot_desc", placeholder="Ej: Notebook Acer Nitro V 15")

    if st.button("🔍 Autocompletar SKU o Descripción desde el Stock", use_container_width=True):
        if imagen_stock is None:
            st.warning("⚠️ No hay ninguna foto de stock cargada en el sistema para buscar.")
        elif not prod_codigo and not prod_desc:
            st.warning("Escribe primero el Código SKU o el nombre del modelo para buscar su par.")
        else:
            with st.spinner("Buscando coincidencia exacta en el listado de stock..."):
                prompt_auto = f"""
                Analiza la imagen del listado de stock de la tienda Ripley.
                El vendedor ingresó:
                - Código SKU: "{prod_codigo}"
                - Descripción/Modelo: "{prod_desc}"

                Busca la fila que coincida con el dato ingresado y extrae ambos valores exactos tal como figuran en la hoja de stock (o el nombre comercial limpio).
                Responde ÚNICAMENTE con una sola línea usando este formato exacto separado por una barra vertical (|):
                CODIGO_SKU | DESCRIPCION_DEL_EQUIPO

                Ejemplo de respuesta:
                2000408299608 | NB HP VICTUS 15-FA2014LA CI5 16GB 512GB RTX3050

                Si no encuentras el producto en la imagen, responde exactamente: NO_ENCONTRADO
                """
                try:
                    resp_auto = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[prompt_auto, imagen_stock],
                    )
                    texto_auto = resp_auto.text.strip()
                    if "NO_ENCONTRADO" in texto_auto or "|" not in texto_auto:
                        st.warning("No se encontró ese código o modelo en la foto de stock actual.")
                    else:
                        sku_hallado, desc_hallada = texto_auto.split("|", 1)
                        st.session_state["temp_sku"] = sku_hallado.strip()
                        st.session_state["temp_desc"] = desc_hallada.strip()
                        st.rerun()
                except Exception as e:
                    st.error(f"Error al buscar en el stock: {e}")

    c_p3, c_p4, c_p5 = st.columns([1, 1, 1])
    with c_p3:
        prod_cant = st.number_input("Cantidad:", min_value=1, step=1, value=1)
    with c_p4:
        prod_precio = st.number_input("Precio Unitario ($ CLP):", min_value=0, step=10000, value=0)
    with c_p5:
        st.write("")
        st.write("")
        if st.button("➕ Agregar Fila", use_container_width=True):
            if prod_desc:
                st.session_state["items_cotizacion"].append({
                    "codigo": prod_codigo,
                    "desc": prod_desc,
                    "cant": prod_cant,
                    "precio": prod_precio
                })
                st.session_state["temp_sku"] = ""
                st.session_state["temp_desc"] = ""
                st.rerun()
            else:
                st.warning("Escribe o autocompleta al menos la descripción del producto.")

    if st.session_state.get("items_cotizacion"):
        st.success(f"✅ {len(st.session_state['items_cotizacion'])} producto(s) agregado(s) a la cotización:")
        total_previo = 0
        for idx, item in enumerate(st.session_state["items_cotizacion"]):
            sub = item["cant"] * item["precio"]
            total_previo += sub
            st.write(f"**{idx+1}.** `[{item['codigo']}]` {item['desc']} — **{item['cant']} x ${item['precio']:,}** = **${sub:,}**")
        st.info(f"**TOTAL COTIZACIÓN: ${total_previo:,} CLP**")

        if st.button("🗑️ Limpiar lista de productos"):
            st.session_state["items_cotizacion"] = []
            st.rerun()
    else:
        st.caption("ℹ️ Aún no hay productos agregados en la tabla.")

    st.divider()

    datos_guardados = st.session_state["datos_guardados"]
    datos_cli_dict = {
        "nombre": datos_guardados["nombre"] or cli_nombre,
        "rut": datos_guardados["rut"] or formatear_rut_chileno(cli_rut_raw),
        "email": datos_guardados["email"] or cli_email,
        "direccion": datos_guardados["direccion"] or cli_direccion,
        "ciudad": datos_guardados["ciudad"] or cli_ciudad,
        "fono": datos_guardados["fono"] or cli_fono
    }
    vendedor_final = datos_guardados["vendedor"] or nombre_vendedor

    items_para_pdf = list(st.session_state["items_cotizacion"])
    if not items_para_pdf and prod_desc:
        items_para_pdf.append({
            "codigo": prod_codigo,
            "desc": prod_desc,
            "cant": prod_cant,
            "precio": prod_precio
        })

    pdf_bytes = crear_pdf_cotizacion(
        datos_cli_dict,
        fecha_hoy,
        fecha_valida,
        items_para_pdf,
        vendedor_final
    )

    nombre_archivo_pdf = f"Cotizacion_Ripley_{datos_cli_dict['nombre'].replace(' ', '_') or 'Cliente'}.pdf"
    st.download_button(
        label="⬇️ Descargar Cotización en PDF",
        data=pdf_bytes,
        file_name=nombre_archivo_pdf,
        mime="application/pdf",
        type="primary",
        use_container_width=True
    )





