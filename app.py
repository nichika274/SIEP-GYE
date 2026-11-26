import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(page_title="SIEP-GYE", page_icon="⚡", layout="wide")

st.title("⚡ SIEP-GYE: Análisis Energético de Guayaquil")
st.markdown("""
Este panel interactivo muestra las predicciones de consumo eléctrico para los diferentes sectores de Guayaquil, 
incorporando variables climáticas y el impacto del Fenómeno de El Niño (ONI).
""")

# Cargar datos y modelo (en Streamlit Cloud debes subir estos archivos al repositorio)
@st.cache_data
def cargar_datos():
    df = pd.read_csv('dataset_siep_gye.csv')
    df['fecha'] = pd.to_datetime(df['fecha'])
    return df

@st.cache_resource
def cargar_modelo():
    return joblib.load('modelo_xgboost_siep_gye.pkl')

# Intentar cargar
try:
    df = cargar_datos()
    modelo = cargar_modelo()
    
    # Barra lateral
    st.sidebar.header("Filtros de Análisis")
    sectores = df['sector'].unique()
    sector_sel = st.sidebar.selectbox("Seleccione un sector:", sectores)
    
    # Filtrar datos
    df_filtrado = df[df['sector'] == sector_sel]
    
    # KPIs principales
    col1, col2, col3 = st.columns(3)
    col1.metric("Demanda Promedio", f"{df_filtrado['demanda_mw'].mean():.2f} MW")
    col2.metric("Demanda Máxima", f"{df_filtrado['demanda_mw'].max():.2f} MW")
    col3.metric("Temperatura Promedio", f"{df_filtrado['temperatura'].mean():.1f} °C")
    
    st.markdown("---")
    
    # Gráfico 1: Curva de demanda
    st.subheader(f"Curva de Demanda Histórica - {sector_sel}")
    fig1 = px.line(df_filtrado.head(168), x='fecha', y='demanda_mw', 
                   title="Comportamiento en la primera semana de 2024",
                   labels={'fecha': 'Fecha', 'demanda_mw': 'Demanda (MW)'})
    st.plotly_chart(fig1, use_container_width=True)
    
    # Gráfico 2: Impacto del clima
    st.subheader("Relación Temperatura vs Demanda")
    fig2 = px.scatter(df_filtrado.sample(min(1000, len(df_filtrado))), 
                      x='temperatura', y='demanda_mw', color='fase_climatica',
                      labels={'temperatura': 'Temperatura (°C)', 'demanda_mw': 'Demanda (MW)', 'fase_climatica': 'Fase Climática'})
    st.plotly_chart(fig2, use_container_width=True)

    # Alertas
    st.sidebar.markdown("### 🚨 Alertas del Sistema")
    st.sidebar.warning("Monitoreo activo. Fenómeno de El Niño en observación.")

except Exception as e:
    st.error(f"Error al cargar los archivos. Detalle: {e}")
    st.info("Asegúrate de subir 'dataset_siep_gye.csv' y 'modelo_xgboost_siep_gye.pkl' al servidor.")
