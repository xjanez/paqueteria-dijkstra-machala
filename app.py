import streamlit as st
import folium
from streamlit_folium import st_folium
from db import probar_conexion

st.set_page_config(page_title="Paquetería Machala - Dijkstra", layout="wide")
st.title("Servicio de Paquetería Local - Machala")

# 1. Verificar conexión con PostgreSQL (Neon)
ok, mensaje = probar_conexion()
if ok:
    st.success(mensaje)
else:
    st.error(mensaje)

# 2. Mapa base centrado en Machala
mapa = folium.Map(location=[-3.2581, -79.9554], zoom_start=14)
salida_mapa = st_folium(mapa, width=900, height=500)

# 3. Mostrar coordenadas del último clic
if salida_mapa and salida_mapa.get("last_clicked"):
    lat = salida_mapa["last_clicked"]["lat"]
    lon = salida_mapa["last_clicked"]["lng"]
    st.info(f"Último clic en el mapa -> Latitud: {lat:.6f}, Longitud: {lon:.6f}")