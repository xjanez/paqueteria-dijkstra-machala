import psycopg2
from psycopg2.extras import RealDictCursor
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


# 1. Validar inicio de sesión (devuelve diccionario con datos del usuario o None)
def validar_login(usuario, password):
    conn = obtener_conexion()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, nombre, usuario, rol
                FROM usuarios
                WHERE usuario = %s AND password = %s;
                """,
                (usuario, password),
            )
            return cur.fetchone()
    finally:
        conn.close()


# 2. Registrar un nuevo paquete elegido por el usuario
def registrar_paquete(
    usuario_id, descripcion, nodo_origen, nodo_destino, ruta_elegida, distancia_metros
):
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO paquetes (
                    usuario_id, descripcion, nodo_origen, nodo_destino,
                    ruta_elegida, distancia_metros
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    usuario_id,
                    descripcion,
                    nodo_origen,
                    nodo_destino,
                    ruta_elegida,
                    int(distancia_metros),
                ),
            )
            paquete_id = cur.fetchone()[0]
        conn.commit()
        return paquete_id
    finally:
        conn.close()


# 3. Ver los paquetes de un usuario específico
def listar_paquetes_usuario(usuario_id):
    conn = obtener_conexion()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, descripcion, nodo_origen, nodo_destino,
                       ruta_elegida, distancia_metros, estado, fecha_registro
                FROM paquetes
                WHERE usuario_id = %s
                ORDER BY fecha_registro DESC;
                """,
                (usuario_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()


# 4. Ver todos los paquetes (para el panel del Administrador)
def listar_todos_los_paquetes():
    conn = obtener_conexion()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT p.id, u.nombre AS cliente, p.descripcion,
                       p.nodo_origen, p.nodo_destino, p.ruta_elegida,
                       p.distancia_metros, p.estado, p.fecha_registro
                FROM paquetes p
                JOIN usuarios u ON p.usuario_id = u.id
                ORDER BY p.fecha_registro DESC;
                """
            )
            return cur.fetchall()
    finally:
        conn.close()


# 5. Cambiar el estado de un paquete (solo Administrador)
def actualizar_estado_paquete(paquete_id, nuevo_estado):
    conn = obtener_conexion()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE paquetes
                SET estado = %s
                WHERE id = %s;
                """,
                (nuevo_estado, paquete_id),
            )
        conn.commit()
    finally:
        conn.close()