import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd

from grafo import (
    COORDENADAS_NODOS,
    ARISTAS_MACHALA,
    construir_grafo_machala,
    nodo_mas_cercano,
)
from db import (
    validar_login,
    registrar_paquete,
    listar_paquetes_usuario,
    listar_todos_los_paquetes,
    actualizar_estado_paquete,
)

st.set_page_config(page_title="Paquetería Machala - Dijkstra", layout="wide")


# Cargar el grafo una sola vez en memoria
@st.cache_resource
def obtener_grafo():
    return construir_grafo_machala()


grafo = obtener_grafo()

# Inicializar variables de sesión
if "usuario" not in st.session_state:
    st.session_state["usuario"] = None
if "origen" not in st.session_state:
    st.session_state["origen"] = None
if "destino" not in st.session_state:
    st.session_state["destino"] = None
if "ultimo_clic" not in st.session_state:
    st.session_state["ultimo_clic"] = None


# ==================== PANTALLA DE LOGIN ====================
def mostrar_login():
    st.title("Servicio de Paquetería Local - Machala")
    st.subheader("Inicio de Sesión")

    with st.form("form_login"):
        user_input = st.text_input("Usuario")
        pass_input = st.text_input("Contraseña", type="password")
        enviar = st.form_submit_button("Ingresar")

        if enviar:
            datos_usuario = validar_login(user_input.strip(), pass_input.strip())
            if datos_usuario:
                st.session_state["usuario"] = dict(datos_usuario)
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")

    st.caption("Cuentas de prueba -> Cliente: `cliente1` / `1234` | Admin: `admin` / `admin123`")


# ==================== VISTA DE USUARIO ====================
def mostrar_vista_usuario(usuario):
    st.title("Envío de Paquetes - Rutas Óptimas (Dijkstra)")

    tab_nuevo, tab_mis_envios = st.tabs(["Nuevo Envío", "Mis Paquetes"])

    with tab_nuevo:
        st.write(
            "Haz **clic en el mapa** para elegir el punto de **Origen** (1er clic) "
            "y el punto de **Destino** (2do clic). El sistema asignará el nodo estratégico más cercano."
        )

        col_info1, col_info2, col_btn = st.columns([2, 2, 1])
        col_info1.info(f"**Origen:** {st.session_state['origen'] or 'Sin seleccionar'}")
        col_info2.info(f"**Destino:** {st.session_state['destino'] or 'Sin seleccionar'}")
        if col_btn.button("Reiniciar selección"):
            st.session_state["origen"] = None
            st.session_state["destino"] = None
            st.session_state["ultimo_clic"] = None
            st.rerun()

        # Calcular rutas si ya hay origen y destino distintos
        rutas = []
        if (
            st.session_state["origen"]
            and st.session_state["destino"]
            and st.session_state["origen"] != st.session_state["destino"]
        ):
            rutas = grafo.obtener_rutas(
                st.session_state["origen"], st.session_state["destino"]
            )

        # Construir el mapa base de Machala
        mapa = folium.Map(location=[-3.2610, -79.9580], zoom_start=13)

        # 1. Dibujar la red vial base (aristas en gris suave)
        for u, v, _ in ARISTAS_MACHALA:
            folium.PolyLine(
                [COORDENADAS_NODOS[u], COORDENADAS_NODOS[v]],
                color="#999999",
                weight=2,
                opacity=0.45,
            ).add_to(mapa)

        # 2. Dibujar las rutas calculadas por Dijkstra (primero alternativas, al final la óptima)
        colores_rutas = ["#2ecc71", "#3498db", "#e67e22"]  # Verde, Azul, Naranja
        for idx in range(len(rutas) - 1, -1, -1):
            camino, metros = rutas[idx]
            puntos = [COORDENADAS_NODOS[n] for n in camino]
            etiqueta = "Ruta Óptima" if idx == 0 else f"Alternativa {idx}"
            folium.PolyLine(
                puntos,
                color=colores_rutas[idx],
                weight=6 if idx == 0 else 4,
                opacity=0.9 if idx == 0 else 0.7,
                dash_array=None if idx == 0 else "8, 6",
                tooltip=f"{etiqueta}: {metros / 1000:.2f} km",
            ).add_to(mapa)

        # 3. Dibujar los 25 nodos estratégicos
        for nombre, (lat, lon) in COORDENADAS_NODOS.items():
            if nombre == st.session_state["origen"]:
                color_nodo = "green"
                radio = 8
            elif nombre == st.session_state["destino"]:
                color_nodo = "red"
                radio = 8
            else:
                color_nodo = "#2c3e50"
                radio = 5

            folium.CircleMarker(
                location=[lat, lon],
                radius=radio,
                color=color_nodo,
                fill=True,
                fill_color=color_nodo,
                fill_opacity=0.9,
                tooltip=nombre,
            ).add_to(mapa)

        # Renderizar mapa y capturar clics
        salida_mapa = st_folium(mapa, width=950, height=500, key="mapa_machala")

        if salida_mapa and salida_mapa.get("last_clicked"):
            clic_actual = (
                salida_mapa["last_clicked"]["lat"],
                salida_mapa["last_clicked"]["lng"],
            )
            if clic_actual != st.session_state["ultimo_clic"]:
                st.session_state["ultimo_clic"] = clic_actual
                nodo_cercano = nodo_mas_cercano(clic_actual[0], clic_actual[1])

                if st.session_state["origen"] is None:
                    st.session_state["origen"] = nodo_cercano
                    st.rerun()
                elif st.session_state["destino"] is None:
                    if nodo_cercano == st.session_state["origen"]:
                        st.warning("El destino debe ser distinto al origen.")
                    else:
                        st.session_state["destino"] = nodo_cercano
                        st.rerun()

        # Mostrar opciones de ruta y formulario de registro
        if rutas:
            st.subheader("Rutas disponibles (Dijkstra)")
            opciones = []
            for idx, (camino, metros) in enumerate(rutas):
                etiqueta = "Óptima (Verde)" if idx == 0 else f"Alternativa {idx} ({'Azul' if idx == 1 else 'Naranja'})"
                texto_ruta = " -> ".join(camino)
                opciones.append(f"{etiqueta} | {metros / 1000:.2f} km | {texto_ruta}")

            indice_elegido = st.radio(
                "Selecciona la ruta para el camión:",
                options=range(len(opciones)),
                format_func=lambda i: opciones[i],
            )

            with st.form("form_paquete"):
                descripcion = st.text_input(
                    "Descripción del paquete (ej. Caja con repuestos, Documentos)"
                )
                confirmar = st.form_submit_button("Confirmar y Registrar Paquete")

                if confirmar:
                    if not descripcion.strip():
                        st.warning("Escribe una descripción para el paquete.")
                    else:
                        camino_sel, metros_sel = rutas[indice_elegido]
                        paquete_id = registrar_paquete(
                            usuario["id"],
                            descripcion.strip(),
                            st.session_state["origen"],
                            st.session_state["destino"],
                            " -> ".join(camino_sel),
                            metros_sel,
                        )
                        st.success(f"Paquete #{paquete_id} registrado correctamente.")
                        st.session_state["origen"] = None
                        st.session_state["destino"] = None

    with tab_mis_envios:
        st.subheader("Historial y estado de mis paquetes")
        paquetes = listar_paquetes_usuario(usuario["id"])
        if not paquetes:
            st.info("Aún no has registrado ningún paquete.")
        else:
            df = pd.DataFrame(paquetes)
            df["distancia_km"] = (df["distancia_metros"] / 1000).round(2)
            st.dataframe(
                df[
                    [
                        "id",
                        "descripcion",
                        "nodo_origen",
                        "nodo_destino",
                        "distancia_km",
                        "estado",
                        "fecha_registro",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
            )


# ==================== VISTA DE ADMINISTRADOR ====================
def mostrar_vista_admin():
    st.title("Panel de Administración - Gestión de Paquetes")
    st.caption("Acceso exclusivo para gestión de estados de envío desde escritorio.")

    paquetes = listar_todos_los_paquetes()
    if not paquetes:
        st.info("No hay paquetes registrados todavía.")
        return

    df = pd.DataFrame(paquetes)
    df["distancia_km"] = (df["distancia_metros"] / 1000).round(2)

    st.dataframe(
        df[
            [
                "id",
                "cliente",
                "descripcion",
                "nodo_origen",
                "nodo_destino",
                "distancia_km",
                "estado",
                "fecha_registro",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Actualizar estado de un paquete")

    col1, col2 = st.columns(2)
    ids_disponibles = [p["id"] for p in paquetes]
    paquete_sel = col1.selectbox("ID del paquete", ids_disponibles)
    nuevo_estado = col2.selectbox(
        "Nuevo estado", ["Registrado", "En camino", "Entregado"]
    )

    if st.button("Guardar cambio de estado"):
        actualizar_estado_paquete(paquete_sel, nuevo_estado)
        st.success(f"Estado del paquete #{paquete_sel} actualizado a '{nuevo_estado}'.")
        st.rerun()


# ==================== CONTROL PRINCIPAL ====================
if st.session_state["usuario"] is None:
    mostrar_login()
else:
    user = st.session_state["usuario"]
    with st.sidebar:
        st.write(f"**Sesión:** {user['nombre']}")
        st.write(f"**Rol:** {user['rol'].upper()}")
        if st.button("Cerrar sesión"):
            st.session_state["usuario"] = None
            st.session_state["origen"] = None
            st.session_state["destino"] = None
            st.rerun()

    if user["rol"] == "admin":
        mostrar_vista_admin()
    else:
        mostrar_vista_usuario(user)