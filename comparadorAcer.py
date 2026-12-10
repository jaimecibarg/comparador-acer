import streamlit as st
from google import genai
from pydantic import BaseModel

# Configuración visual de la página
st.set_page_config(page_title="Comparador Acer Pro", page_icon="💻", layout="centered")

# Leemos la clave de forma segura desde la configuración oculta de la nube
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)


# ==============================================================================
# 1. MOLDE DE RESPUESTA CON BATERÍA Y EXPANSIÓN
# ==============================================================================
class ComparacionVenta(BaseModel):
    resumen_procesadores: str
    analisis_precio_calidad: str
    detalles_tecnicos_gamer: str
    bateria_y_autonomia: str         # Nuevo: Capacidad (Wh), material y horas reales
    capacidad_expansion: str         # Nuevo: Máximo de RAM y slots SSD M.2 adicionales
    ventajas_acer: list[str]
    cuando_elegir_competencia: str
    frase_cierre_cliente: str

# ==============================================================================
# 2. INTERFAZ VISUAL CON PRECIOS EN CLP
# ==============================================================================
st.title("💻 Asistente de Ventas: Acer vs. Competencia")
st.write("Compara modelos, precios y rendimiento real al instante.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🟢 Equipo Acer")
    modelo_acer = st.text_area(
        "Modelo o características Acer:",
        placeholder="Ej: Acer Nitro V 15, Core i5-13420H, RTX 4050, 16GB RAM, 512GB SSD, 165Hz",
        height=110
    )
    precio_acer = st.number_input("Precio Acer ($ CLP):", min_value=0, step=10000, value=799990)

with col2:
    st.subheader("⚪ Competencia")
    modelo_rival = st.text_area(
        "Modelo o características rival:",
        placeholder="Ej: HP Victus 15, Ryzen 5 7535HS, RTX 3050, 8GB RAM, 512GB SSD, 144Hz",
        height=110
    )
    precio_rival = st.number_input("Precio Rival ($ CLP):", min_value=0, step=10000, value=749990)

perfil_cliente = st.selectbox(
    "¿Para qué lo va a usar el cliente?",
    ("Uso diario / Oficina / Estudios", "Gaming / Diseño / Edición", "Portabilidad y Batería")
)

# ==============================================================================
# 3. LÓGICA DE ANÁLISIS CON INTELIGENCIA ARTIFICIAL
# ==============================================================================
if st.button("⚡ Comparar Ahora", type="primary", use_container_width=True):
    if not modelo_acer or not modelo_rival:
        st.warning("Por favor ingresa los datos de ambos equipos para comparar.")
    elif API_KEY == "PEGA_AQUI_TU_CLAVE_DE_GOOGLE_AI_STUDIO":
        st.error("⚠️ Falta configurar tu API Key de Google Gemini en el código.")
    else:
        with st.spinner("Analizando hardware, batería y capacidad de expansión..."):
            
            enfoque_extra = ""
            if perfil_cliente == "Gaming / Diseño / Edición":
                enfoque_extra = """
                ATENCIÓN - CLIENTE GAMER/EXIGENTE: Indaga y compara específicamente:
                1. Tarjeta gráfica dedicada (VRAM y TGP/watts estimados según el chasis).
                2. Pantalla (tasa de refresco en Hz, tiempo de respuesta y cobertura de color sRGB). 
                   IMPORTANTE: Los modelos gamer actuales de Acer en retail chileno (como Nitro V / Predator) cuentan con pantallas de 165 Hz si no se indica otra cifra en el texto; NO asumas 144 Hz para Acer y destaca los 165 Hz como ventaja frente a paneles de 120 Hz o 144 Hz de la competencia.
                3. Sistema de refrigeración (cantidad de ventiladores/salidas de aire).
                """
            else:
                enfoque_extra = "Enfócate en fluidez multitarea, calidad de pantalla (IPS vs TN) y comodidad de uso diario."

            prompt = f"""
            Eres un especialista senior de productos Acer en retail chileno.
            Un vendedor necesita comparar estos dos notebooks para un cliente interesado en: {perfil_cliente}.
            
            Equipo Acer: {modelo_acer} (Precio: ${precio_acer:,} CLP)
            Equipo Competencia: {modelo_rival} (Precio: ${precio_rival:,} CLP)
            
            {enfoque_extra}
            
            PREGUNTAS CLAVE DE CLIENTES TÉCNICOS (Responde para ambos equipos comparándolos):
            - Batería: Indica composición (Ion-Litio / Polímero de Litio), capacidad aproximada en Wh (ej. 50Wh, 57Wh, 76Wh) y duración real estimada en horas (uso mixto/oficina vs uso exigente/gaming).
            - Expansión (Upgrade): Indica cuánta memoria RAM máxima soporta el equipo (ej. hasta 32GB o 64GB DDR4/DDR5, aclarando si tiene 2 slots SO-DIMM o RAM soldada) y si permite agregar un segundo disco duro/SSD (ej. slot M.2 PCIe NVMe adicional libre).
            
            REGLA DE PRECISIÓN: Respeta estrictamente las especificaciones escritas por el vendedor. Si un dato técnico del equipo Acer no se menciona explícitamente, usa el estándar actual del mercado chileno (como pantallas de 165 Hz en la línea gamer Acer y doble slot M.2 en líneas Nitro V / Aspire). No inventes especificaciones inferiores.
            
            Sé directo, usa lenguaje técnico pero fácil de explicar a un cliente en tienda y dale argumentos honestos para recomendar el equipo Acer.
            """
            
            try:
                respuesta = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": ComparacionVenta,
                    },
                )
                
                resultado = respuesta.parsed

                # ==============================================================
                # 4. MOSTRAR RESULTADOS EN PANTALLA
                # ==============================================================
                st.divider()
                
                st.subheader("⚙️ Duelo de Procesadores y Rendimiento")
                st.info(resultado.resumen_procesadores)
                
                titulo_tecnico = "🎮 Ficha Técnica Gamer (GPU, Hz y Térmicas)" if perfil_cliente == "Gaming / Diseño / Edición" else "🔧 Detalles Técnicos y Pantalla"
                st.subheader(titulo_tecnico)
                st.write(resultado.detalles_tecnicos_gamer)

                # NUEVO: Dos columnas para Batería y Expansión
                st.divider()
                col_bat, col_exp = st.columns(2)
                
                with col_bat:
                    st.subheader("🔋 Batería y Autonomía")
                    st.write(resultado.bateria_y_autonomia)
                    
                with col_exp:
                    st.subheader("🛠️ Ampliación (RAM y SSD)")
                    st.write(resultado.capacidad_expansion)

                st.divider()
                st.subheader("💰 Análisis Precio - Calidad")
                st.write(resultado.analisis_precio_calidad)
                
                st.subheader("✅ 3 Argumentos Clave a favor de Acer")
                for ventaja in resultado.ventajas_acer:
                    st.success(f"• {ventaja}")
                    
                st.subheader("🗣️ Frase lista para decirle al cliente")
                st.warning(f'"{resultado.frase_cierre_cliente}"')
                
                with st.expander("Ver punto fuerte del rival (para estar preparado)"):
                    st.write(resultado.cuando_elegir_competencia)

                # Bloque listo para copiar y pegar en WhatsApp
                st.divider()
                st.subheader("📲 Resumen listo para enviar por WhatsApp")
                st.caption("Toca el ícono de copiar en la esquina superior derecha del recuadro:")
                
                lista_ventajas_texto = "\n".join([f"✅ {v}" for v in resultado.ventajas_acer])
                
                mensaje_whatsapp = f"""*COMPARATIVA DE NOTEBOOKS* 💻

🟢 *Opción Acer* (${precio_acer:,})
_{modelo_acer}_

⚪ *Alternativa* (${precio_rival:,})
_{modelo_rival}_

*¿Por qué te conviene el Acer?*
{lista_ventajas_texto}

🛠️ *Ampliación:* {resultado.capacidad_expansion}

💡 *En resumen:* {resultado.frase_cierre_cliente}"""

                st.code(mensaje_whatsapp, language="markdown")
                    
            except Exception as e:
                st.error(f"Ocurrió un error al conectar con la IA: {e}")
