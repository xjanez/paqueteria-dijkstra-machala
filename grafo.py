import math


class GrafoPonderado:

    def __init__(self):
        self.grafo = {}

    # Agregar un vértice
    def agregar_vertice(self, vertice):
        if vertice not in self.grafo:
            self.grafo[vertice] = {}

    # Agregar una arista con su peso (en metros)
    def agregar_arista(self, origen, destino, peso):
        if peso < 0:
            raise ValueError("Dijkstra no admite pesos negativos")

        self.agregar_vertice(origen)
        self.agregar_vertice(destino)

        self.grafo[origen][destino] = peso
        self.grafo[destino][origen] = peso

    # Mostrar la lista de adyacencia
    def mostrar(self):
        for vertice in self.grafo:
            print(vertice, ":", self.grafo[vertice])

    # Algoritmo de Dijkstra
    def dijkstra(self, inicio):
        if inicio not in self.grafo:
            raise ValueError("El vértice no existe")

        distancias = {}
        anteriores = {}
        no_visitados = list(self.grafo.keys())

        for vertice in self.grafo:
            distancias[vertice] = float("inf")
            anteriores[vertice] = None

        distancias[inicio] = 0

        while no_visitados:
            actual = min(no_visitados, key=lambda v: distancias[v])

            if distancias[actual] == float("inf"):
                break

            no_visitados.remove(actual)

            for vecino, peso in self.grafo[actual].items():
                if vecino in no_visitados:
                    nueva_distancia = distancias[actual] + peso
                    if nueva_distancia < distancias[vecino]:
                        distancias[vecino] = nueva_distancia
                        anteriores[vecino] = actual

        return distancias, anteriores

    # Reconstruir el camino de menor costo
    def camino_minimo(self, inicio, destino):
        if destino not in self.grafo:
            raise ValueError("El vértice destino no existe")

        distancias, anteriores = self.dijkstra(inicio)

        if distancias[destino] == float("inf"):
            return [], float("inf")

        camino = []
        actual = destino

        while actual is not None:
            camino.append(actual)
            actual = anteriores[actual]

        camino.reverse()
        return camino, distancias[destino]

    # Calcular la ruta óptima + hasta 2 rutas alternativas (simulando tráfico/cierre)
    def obtener_rutas(self, inicio, destino, max_alternativas=2):
        ruta_optima, dist_optima = self.camino_minimo(inicio, destino)
        if not ruta_optima:
            return []

        rutas = [(ruta_optima, dist_optima)]
        alternativas_candidatas = []

        for i in range(len(ruta_optima) - 1):
            u = ruta_optima[i]
            v = ruta_optima[i + 1]
            peso_original = self.grafo[u][v]

            # Penalizamos temporalmente la vía
            self.grafo[u][v] = peso_original * 10
            self.grafo[v][u] = peso_original * 10

            camino_alt, _ = self.camino_minimo(inicio, destino)

            # Restauramos el peso original
            self.grafo[u][v] = peso_original
            self.grafo[v][u] = peso_original

            if camino_alt and camino_alt != ruta_optima:
                dist_real = sum(
                    self.grafo[camino_alt[j]][camino_alt[j + 1]]
                    for j in range(len(camino_alt) - 1)
                )
                if (camino_alt, dist_real) not in alternativas_candidatas:
                    alternativas_candidatas.append((camino_alt, dist_real))

        alternativas_candidatas.sort(key=lambda x: x[1])
        rutas.extend(alternativas_candidatas[:max_alternativas])
        return rutas


# 25 nodos estratégicos de Machala (Latitud, Longitud reales)
COORDENADAS_NODOS = {
    "Malecón Puerto Bolívar": (-3.269356, -80.003449),
    "Parque de la Madre (PB)": (-3.253967, -79.988149),
    "Av. Bolívar Madero Vargas": (-3.253166, -79.976098),
    "Redondel Circunvalación Oeste": (-3.257551, -79.980447),
    "Parque Lineal": (-3.264267, -79.972830),
    "Circunvalación Sur": (-3.267918, -79.971650),
    "Estadio 9 de Mayo": (-3.264500, -79.961000),
    "Coliseo Walter Sacco": (-3.271000, -79.956000),
    "Parroquia 9 de Mayo": (-3.279000, -79.952000),
    "Hospital del IESS": (-3.281883, -79.945447),
    "Cdla. Las Brisas": (-3.271503, -79.946673),
    "Av. Ferroviaria": (-3.270500, -79.946500),
    "Parque Juan Montalvo": (-3.258100, -79.955400),
    "Mercado Central": (-3.256500, -79.958500),
    "Hospital Teófilo Dávila": (-3.261000, -79.951000),
    "Parque Zoila Ugarte": (-3.252000, -79.963000),
    "Av. Las Palmeras": (-3.253500, -79.955000),
    "Circunvalación Norte (Oeste)": (-3.248500, -79.968000),
    "Circunvalación Norte (Centro)": (-3.245000, -79.956000),
    "Paseo Shopping": (-3.249000, -79.946000),
    "Vía Primavera": (-3.246000, -79.941000),
    "Terminal Terrestre": (-3.256000, -79.939000),
    "UTMACH": (-3.262500, -79.934000),
    "Monumento al Bananero": (-3.265000, -79.943000),
    "El Cambio": (-3.287041, -79.901234),
}


# Distancia real aproximada en metros (Haversine * 1.2 por trazado urbano)
def distancia_metros_haversine(coord1, coord2):
    R = 6371000  # Radio de la Tierra en metros
    lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
    lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    distancia_linea_recta = 2 * R * math.asin(math.sqrt(a))
    return int(round(distancia_linea_recta * 1.2))


# Conexiones bidireccionales por avenidas principales
CONEXIONES_VIALES = [
    # Oeste / Puerto Bolívar
    ("Malecón Puerto Bolívar", "Parque de la Madre (PB)"),
    ("Parque de la Madre (PB)", "Av. Bolívar Madero Vargas"),
    ("Parque de la Madre (PB)", "Redondel Circunvalación Oeste"),
    ("Av. Bolívar Madero Vargas", "Redondel Circunvalación Oeste"),
    ("Av. Bolívar Madero Vargas", "Circunvalación Norte (Oeste)"),
    ("Av. Bolívar Madero Vargas", "Parque Zoila Ugarte"),
    ("Redondel Circunvalación Oeste", "Parque Lineal"),
    # Suroeste
    ("Parque Lineal", "Circunvalación Sur"),
    ("Parque Lineal", "Estadio 9 de Mayo"),
    ("Circunvalación Sur", "Estadio 9 de Mayo"),
    ("Circunvalación Sur", "Coliseo Walter Sacco"),
    ("Circunvalación Sur", "Parroquia 9 de Mayo"),
    # Centro
    ("Estadio 9 de Mayo", "Mercado Central"),
    ("Estadio 9 de Mayo", "Parque Juan Montalvo"),
    ("Estadio 9 de Mayo", "Coliseo Walter Sacco"),
    ("Parque Juan Montalvo", "Mercado Central"),
    ("Parque Juan Montalvo", "Hospital Teófilo Dávila"),
    ("Parque Juan Montalvo", "Av. Las Palmeras"),
    ("Mercado Central", "Parque Zoila Ugarte"),
    ("Mercado Central", "Av. Las Palmeras"),
    ("Hospital Teófilo Dávila", "Coliseo Walter Sacco"),
    ("Hospital Teófilo Dávila", "Monumento al Bananero"),
    ("Hospital Teófilo Dávila", "Av. Ferroviaria"),
    # Norte
    ("Parque Zoila Ugarte", "Circunvalación Norte (Oeste)"),
    ("Parque Zoila Ugarte", "Circunvalación Norte (Centro)"),
    ("Circunvalación Norte (Oeste)", "Circunvalación Norte (Centro)"),
    ("Av. Las Palmeras", "Circunvalación Norte (Centro)"),
    ("Av. Las Palmeras", "Paseo Shopping"),
    ("Circunvalación Norte (Centro)", "Paseo Shopping"),
    ("Circunvalación Norte (Centro)", "Vía Primavera"),
    ("Paseo Shopping", "Vía Primavera"),
    ("Paseo Shopping", "Terminal Terrestre"),
    ("Vía Primavera", "Terminal Terrestre"),
    # Este y Sureste
    ("Terminal Terrestre", "UTMACH"),
    ("Terminal Terrestre", "Monumento al Bananero"),
    ("Monumento al Bananero", "UTMACH"),
    ("Monumento al Bananero", "Av. Ferroviaria"),
    ("Coliseo Walter Sacco", "Parroquia 9 de Mayo"),
    ("Coliseo Walter Sacco", "Av. Ferroviaria"),
    ("Av. Ferroviaria", "Cdla. Las Brisas"),
    ("Cdla. Las Brisas", "Parroquia 9 de Mayo"),
    ("Cdla. Las Brisas", "Hospital del IESS"),
    ("Parroquia 9 de Mayo", "Hospital del IESS"),
    ("UTMACH", "El Cambio"),
    ("Hospital del IESS", "El Cambio"),
]

# Construir la lista final (origen, destino, metros) compatible con app.py
ARISTAS_MACHALA = [
    (u, v, distancia_metros_haversine(COORDENADAS_NODOS[u], COORDENADAS_NODOS[v]))
    for u, v in CONEXIONES_VIALES
]


def construir_grafo_machala():
    grafo = GrafoPonderado()
    for origen, destino, metros in ARISTAS_MACHALA:
        grafo.agregar_arista(origen, destino, metros)
    return grafo


def nodo_mas_cercano(lat_clic, lon_clic):
    mejor_nodo = None
    menor_distancia = float("inf")

    for nodo, (lat, lon) in COORDENADAS_NODOS.items():
        distancia = math.sqrt((lat_clic - lat) ** 2 + (lon_clic - lon) ** 2)
        if distancia < menor_distancia:
            menor_distancia = distancia
            mejor_nodo = nodo

    return mejor_nodo


if __name__ == "__main__":
    g = construir_grafo_machala()
    rutas = g.obtener_rutas("Malecón Puerto Bolívar", "El Cambio")
    for idx, (camino, metros) in enumerate(rutas, start=1):
        etiqueta = "Óptima" if idx == 1 else f"Alternativa {idx - 1}"
        print(f"{etiqueta} ({metros / 1000:.2f} km): {' -> '.join(camino)}")