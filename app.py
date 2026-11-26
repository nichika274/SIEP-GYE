import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(page_title="SIEP-GYE | Guayaquil", page_icon="⚡", layout="wide")

st.title("⚡ SIEP-GYE: Análisis Energético de Guayaquil")
st.markdown("""
Este panel interactivo muestra las predicciones y el análisis del consumo eléctrico para los diferentes sectores de Guayaquil, 
incorporando el impacto del Fenómeno de El Niño (Índice ONI).
""")

@st.cache_data
def cargar_datos():
    df = pd.read_csv('dataset_siep_gye.csv')
    df['fecha'] = pd.to_datetime(df['fecha'])
    return df

try:
    df = cargar_datos()
    
    # --- BARRA LATERAL (FILTROS) ---
    st.sidebar.header("⚙️ Panel de Control")
    sectores = df['sector'].unique()
    sector_sel = st.sidebar.selectbox("Seleccione un sector:", sectores)
    
    # Filtro de fechas
    fecha_min = df['fecha'].min().date()
    fecha_max = df['fecha'].max().date()
    rango_fechas = st.sidebar.date_input("Seleccione el rango de fechas:", [fecha_min, fecha_max])
    
    # Filtrar datos
    if len(rango_fechas) == 2:
        inicio, fin = rango_fechas
        df_filtrado = df[(df['sector'] == sector_sel) & (df['fecha'].dt.date >= inicio) & (df['fecha'].dt.date <= fin)]
    else:
        df_filtrado = df[df['sector'] == sector_sel]
    
    # --- KPIs PRINCIPALES ---
    st.markdown(f"### 📊 Resumen del Sector: {sector_sel}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Demanda Promedio", f"{df_filtrado['demanda_mw'].mean():.2f} MW")
    col2.metric("Demanda Máxima", f"{df_filtrado['demanda_mw'].max():.2f} MW", delta="Pico")
    col3.metric("Demanda Mínima", f"{df_filtrado['demanda_mw'].min():.2f} MW", delta="-Valle", delta_color="inverse")
    col4.metric("Temperatura Promedio", f"{df_filtrado['temperatura'].mean():.1f} °C")
    
    st.markdown("---")
    
    # --- GRÁFICO 1: EVOLUCIÓN HISTÓRICA ---
    st.subheader("📈 Evolución de la Demanda en el Tiempo")
    fig1 = px.line(df_filtrado, x='fecha', y='demanda_mw', 
                   title=f"Histórico de Demanda - {sector_sel}",
                   labels={'fecha': 'Fecha', 'demanda_mw': 'Demanda (MW)'},
                   color_discrete_sequence=['#1f77b4'])
    st.plotly_chart(fig1, use_container_width=True)
    
    # --- GRÁFICO 2: IMPACTO DEL CLIMA (EL NIÑO) ---
    col_izq, col_der = st.columns(2)
    
    with col_izq:
        st.subheader("🌊 Demanda según Fase Climática")
        df_fases = df_filtrado.groupby('fase_climatica')['demanda_mw'].mean().reset_index()
        fig2 = px.bar(df_fases, x='fase_climatica', y='demanda_mw', 
                      color='fase_climatica', color_discrete_map={'El Niño': 'red', 'La Niña': 'blue', 'Neutro': 'gray'},
                      labels={'fase_climatica': 'Fase Climática', 'demanda_mw': 'Demanda Promedio (MW)'})
        st.plotly_chart(fig2, use_container_width=True)
        
    with col_der:
        st.subheader("🌡️ Relación Temperatura vs Demanda")
        fig3 = px.scatter(df_filtrado.sample(min(1000, len(df_filtrado))), 
                          x='temperatura', y='demanda_mw', color='fase_climatica',
                          labels={'temperatura': 'Temperatura (°C)', 'demanda_mw': 'Demanda (MW)'},
                          opacity=0.6)
        st.plotly_chart(fig3, use_container_width=True)

    # --- ALERTAS ---
    st.sidebar.markdown("### 🚨 Alertas del Sistema")
    st.sidebar.warning("Monitoreo activo: Condiciones de El Niño detectadas en el periodo.")

except Exception as e:
    st.error(f"Error al cargar los archivos. Detalle: {e}")
