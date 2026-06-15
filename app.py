import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

# ==============================================================================
# CONFIGURACIÓN DE LA PÁGINA WEB
# ==============================================================================
st.set_page_config(
    page_title="Mi Primer Dashboard Financiero",
    page_icon="📈",
    layout="wide" # Aprovecha todo el ancho de la pantalla
)

# ==============================================================================
# TÍTULO Y BARRA LATERAL (Sidebar)
# ==============================================================================
st.title("📈 Dashboard Interactivo: El Poder de Python en las Finanzas")
st.markdown("Bienvenido a tu primera aplicación web de datos creada 100% con Python.")

# Barra lateral para control de usuario
# st.sidebar.header("⚙️ Configuración del Dashboard")

# Diccionario con empresas conocidas a nivel mundial
# lista_empresas = {
#     'Apple (AAPL)': 'AAPL',
#     'Microsoft (MSFT)': 'MSFT',
#     'Google (GOOGL)': 'GOOGL',
#     'Amazon (AMZN)': 'AMZN',
#     'Nvidia (NVDA)': 'NVDA'
# }

# ==============================================================================
# DESCARGA AUTOMÁTICA DE LAS 500 EMPRESAS DEL S&P 500
# ==============================================================================

import requests
import bs4 as bs

import streamlit as st
import requests
import bs4 as bs

# ==============================================================================
# TU FUNCIÓN PARA EL S&P 500 (Con corrección estética de find_all)
# ==============================================================================
import urllib.request

@st.cache_data
def obtener_constituyentes_sp500():
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    
    # 1. Creamos la petición y nos disfrazamos de un navegador Google Chrome real
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
    )
    
    # 2. Abrimos la conexión segura y se la pasamos al método que encontraste
    with urllib.request.urlopen(req) as response:
        # Usamos tu gran truco: filtrar directo por el ID 'constituents'
        df_sp500 = pd.read_html(response.read(), attrs={'id': 'constituents'})[0]
    
    # 3. Construimos el diccionario para el multiselect de Streamlit
    diccionario_empresas = {
        f"{row['Security']} ({index})": index.replace('.', '-')
        for index, row in df_sp500.set_index('Symbol').iterrows()
    }
    return diccionario_empresas

# Llamamos a tu función modificada en la interfaz
lista_empresas = obtener_constituyentes_sp500()

# ==============================================================================
# INTERFAZ DE LA BARRA LATERAL (Sidebar)
# ==============================================================================
st.sidebar.header("⚙️ Configuración del Dashboard")

# Creamos la lista ordenada de las llaves (nombres de empresas)
opciones_disponibles = sorted(list(lista_empresas.keys()))

# 🔥 SOLUCIÓN DEFINITIVA AL DEFAULT: Buscamos dinámicamente cómo llamó Wikipedia a las empresas hoy
valores_por_defecto = [
    empresa for empresa in opciones_disponibles 
    if "(AAPL)" in empresa or "(MSFT)" in empresa or "(NVDA)" in empresa
]

# Si por algún motivo extremo la lista fallara, seleccionamos las 3 primeras de la lista
if not valores_por_defecto:
    valores_por_defecto = opciones_disponibles[:3]

# Filtro 1: Selección múltiple de empresas (¡Ahora con las 500 disponibles!)
seleccionados = st.sidebar.multiselect(
    "Selecciona las empresas a comparar:",
    options=opciones_disponibles, # Las ordena alfabéticamente para que sea fácil buscar
    default=valores_por_defecto   # Valores iniciales automáticos y seguros
)

# Filtro 2: Periodo de tiempo
periodo = st.sidebar.selectbox(
    "Selecciona el horizonte de tiempo:",
    options=["1mo", "3mo", "6mo", "1y", "2y", "5y"],
    index=3, # Apunta a "1y" (un año) por defecto
    format_func=lambda x: {"1mo": "Último Mes", "3mo": "Últimos 3 Meses", "6mo": "Últimos 6 Meses", "1y": "Último Año", "2y": "Últimos 2 Años", "5y": "Últimos 5 Años"}[x]
)

# Guardamos los tickers limpios seleccionados para pasárselos a yfinance más abajo
tickers_finales = [lista_empresas[emp] for emp in seleccionados]

# ==============================================================================
# PROCESAMIENTO Y DESPLIEGUE DE DATOS
# ==============================================================================
# if len(tickers_finales) > 0:
#     with st.spinner("⏳ Conectándose a Yahoo Finance y descargando datos en vivo..."):
#         # Descargamos los datos según la selección del usuario
#         datos = yf.download(tickers_finales, period=periodo, progress=False)
        
#         # Corregimos la extracción según tu ajuste de Colab
#         if len(tickers_finales) == 1:
#             # Si es solo una empresa, yfinance devuelve una Serie; la convertimos a DataFrame
#             precios_cierre = pd.DataFrame({tickers_finales[0]: datos['Close']})
#         else:
#             # Si son varias, extraemos la matriz limpia de precios 'Close'
#             precios_cierre = datos['Close']

# ==============================================================================
# DESCARGA Y CORRECCIÓN DE MATRIZ DE DATOS
# ==============================================================================
if len(tickers_finales) > 0:
    with st.spinner("⏳ Conectándose a Yahoo Finance y descargando datos en vivo..."):
        # Descargamos los datos usando 'periodo' que ya definiste arriba
        datos = yf.download(tickers_finales, period=periodo, progress=False)
        
        # EXTRACCIÓN SEGURA DEL PRECIO DE CIERRE ('Close')
        # Si es una sola empresa, forzamos a que mantenga el formato de DataFrame e índice de fechas
        if len(tickers_finales) == 1:
            precios_cierre = pd.DataFrame(datos['Close'])
            precios_cierre.columns = tickers_finales # Nos aseguramos de que la columna se llame como el Ticker
        else:
            precios_cierre = datos['Close']
            
    # A partir de aquí, el resto de tus gráficos funcionará de maravilla...

    # --------------------------------------------------------------------------
    # GRÁFICO 1: Precios Nominales de Cierre
    # --------------------------------------------------------------------------
    st.subheader("1. Evolución del Precio por Acción (USD)")
    fig1 = px.line(
        precios_cierre, 
        x=precios_cierre.index, 
        y=tickers_finales,
        labels={'Date': 'Fecha', 'value': 'Precio de la Acción (USD)', 'variable': 'Empresa'}
    )
    fig1.update_layout(
        template='plotly_dark', 
        hovermode='x unified',
        legend=dict(title="Empresas", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    # En Streamlit se usa st.plotly_chart para renderizar gráficos interactivos
    st.plotly_chart(fig1, use_container_width=True)

    # --------------------------------------------------------------------------
    # GRÁFICO 2: Rendimiento Porcentual Acumulado
    # --------------------------------------------------------------------------
    st.subheader("2. ¿Cuánto habrías ganado? Rendimiento Porcentual Acumulado")
    
    # Cálculo idéntico al tuyo corregido
    rendimiento_acumulado = (precios_cierre / precios_cierre.iloc[0] - 1) * 100
    
    fig2 = px.line(
        rendimiento_acumulado, 
        x=rendimiento_acumulado.index, 
        y=tickers_finales,
        labels={'Date': 'Fecha', 'value': 'Crecimiento de la Inversión (%)', 'variable': 'Empresa'}
    )
    fig2.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Punto de partida")
    fig2.update_layout(
        template='plotly_dark', 
        hovermode='x unified', 
        yaxis=dict(ticksuffix="%"), # Tu ajuste clave aplicado aquí
        legend=dict(title="Empresas", orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig2, use_container_width=True)

    # --------------------------------------------------------------------------
    # GRÁFICO 3: Distribución de Retornos Diarios (Riesgo y Volatilidad)
    # --------------------------------------------------------------------------
    st.subheader("3. Volatilidad y Riesgo (Retornos Diarios)")
    
    retornos_diarios = precios_cierre.pct_change().dropna() * 100
    
    # Usamos melt para acomodar el DataFrame si se selecciona una sola empresa o varias
    retornos_melted = retornos_diarios.reset_index().melt(id_vars='Date', value_vars=tickers_finales)

    fig3 = px.box(
        retornos_melted, 
        x='Ticker',
        y='value',
        color='Ticker',
        labels={'value': 'Variación Diaria (%)', 'variable': 'Empresa'}
    )
    fig3.update_layout(
        template='plotly_dark',
        showlegend=False,
        xaxis_title="Empresa",
        yaxis=dict(ticksuffix="%")
    )
    st.plotly_chart(fig3, use_container_width=True)

    # --------------------------------------------------------------------------
    # EXPANSIÓN: Datos Crudos
    # --------------------------------------------------------------------------
    with st.expander("👀 Ver tabla de datos crudos descargados"):
        st.dataframe(precios_cierre)

else:
    st.warning("⚠️ Por favor, selecciona al menos una empresa en la barra lateral para mostrar el análisis.")