import psycopg2
import streamlit as st

def obtener_conexion():
    return psycopg2.connect(st.secrets["DATABASE_URL"])

def probar_conexion():
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM usuarios;")
        total_usuarios = cur.fetchone()[0]
        cur.close()
        conn.close()
        return True, f"Conexión exitosa a Neon. Usuarios registrados: {total_usuarios}"
    except Exception as e:
        return False, f"Error de conexión: {e}"