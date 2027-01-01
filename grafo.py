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

        # Probamos penalizar temporalmente cada tramo de la ruta óptima
        for i in range(len(ruta_optima) - 1):
            u = ruta_optima[i]
            v = ruta_optima[i + 1]
            peso_original = self.grafo[u][v]

            # Penalizamos la vía (simulación de tráfico pesado o cierre)
            self.grafo[u][v] = peso_original * 10
            self.grafo[v][u] = peso_original * 10

            camino_alt, _ = self.camino_minimo(inicio, destino)

            # Restauramos el peso original
            self.grafo[u][v] = peso_original
            self.grafo[v][u] = peso_original

            # Si encontramos una ruta distinta, calculamos su distancia real
            if camino_alt and camino_alt != ruta_optima:
                dist_real = sum(
                    self.grafo[camino_alt[j]][camino_alt[j + 1]]
                    for j in range(len(camino_alt) - 1)
                )
                if (camino_alt, dist_real) not in alternativas_candidatas:
                    alternativas_candidatas.append((camino_alt, dist_real))

        # Ordenamos las alternativas de menor a mayor distancia
        alternativas_candidatas.sort(key=lambda x: x[1])
        rutas.extend(alternativas_candidatas[:max_alternativas])
        return rutas


# 25 nodos estratégicos de Machala (Latitud, Longitud)
COORDENADAS_NODOS = {
    "Malecón Puerto Bolívar": (-3.2665, -79.9985),
    "Parque de la Madre (PB)": (-3.2650, -79.9910),
    "Av. Bolívar Madero Vargas": (-3.2630, -79.9810),
    "Redondel Circunvalación Oeste": (-3.2615, -79.9720),
    "Hospital del IESS": (-3.2680, -79.9690),
    "Parque Lineal": (-3.2740, -79.9650),
    "Coliseo Walter Sacco": (-3.2710, -79.9560),
    "Parroquia 9 de Mayo": (-3.2790, -79.9520),
    "Circunvalación Sur": (-3.2810, -79.9620),
    "Estadio 9 de Mayo": (-3.2645, -79.9610),
    "Parque Juan Montalvo": (-3.2581, -79.9554),
    "Mercado Central": (-3.2565, -79.9585),
    "Hospital Teófilo Dávila": (-3.2610, -79.9510),
    "Parque Zoila Ugarte": (-3.2520, -79.9630),
    "Av. Las Palmeras": (-3.2535, -79.9550),
    "Paseo Shopping": (-3.2490, -79.9460),
    "Terminal Terrestre": (-3.2560, -79.9390),
    "UTMACH": (-3.2625, -79.9340),
    "Monumento al Bananero": (-3.2650, -79.9430),
    "Av. Ferroviaria": (-3.2705, -79.9465),
    "Circunvalación Norte (Oeste)": (-3.2485, -79.9680),
    "Circunvalación Norte (Centro)": (-3.2450, -79.9560),
    "Vía Primavera": (-3.2460, -79.9410),
    "El Cambio": (-3.2740, -79.9260),
    "Cdla. Las Brisas": (-3.2720, -79.9740),
}

# Conexiones bidireccionales por avenidas principales (distancia aproximada en metros)
ARISTAS_MACHALA = [
    ("Malecón Puerto Bolívar", "Parque de la Madre (PB)", 950),
    ("Parque de la Madre (PB)", "Av. Bolívar Madero Vargas", 1200),
    ("Av. Bolívar Madero Vargas", "Redondel Circunvalación Oeste", 1100),
    ("Av. Bolívar Madero Vargas", "Cdla. Las Brisas", 1350),
    ("Redondel Circunvalación Oeste", "Hospital del IESS", 850),
    ("Redondel Circunvalación Oeste", "Parque Zoila Ugarte", 1500),
    ("Redondel Circunvalación Oeste", "Circunvalación Norte (Oeste)", 1600),
    ("Cdla. Las Brisas", "Hospital del IESS", 800),
    ("Cdla. Las Brisas", "Parque Lineal", 1150),
    ("Hospital del IESS", "Parque Lineal", 900),
    ("Hospital del IESS", "Estadio 9 de Mayo", 1050),
    ("Parque Lineal", "Coliseo Walter Sacco", 1150),
    ("Parque Lineal", "Circunvalación Sur", 1000),
    ("Circunvalación Sur", "Parroquia 9 de Mayo", 1250),
    ("Coliseo Walter Sacco", "Parroquia 9 de Mayo", 1050),
    ("Coliseo Walter Sacco", "Estadio 9 de Mayo", 1000),
    ("Coliseo Walter Sacco", "Hospital Teófilo Dávila", 1300),
    ("Coliseo Walter Sacco", "Av. Ferroviaria", 1150),
    ("Parroquia 9 de Mayo", "Av. Ferroviaria", 1200),
    ("Estadio 9 de Mayo", "Parque Juan Montalvo", 1000),
    ("Estadio 9 de Mayo", "Mercado Central", 950),
    ("Parque Juan Montalvo", "Mercado Central", 450),
    ("Parque Juan Montalvo", "Hospital Teófilo Dávila", 650),
    ("Parque Juan Montalvo", "Av. Las Palmeras", 600),
    ("Mercado Central", "Parque Zoila Ugarte", 800),
    ("Mercado Central", "Av. Las Palmeras", 650),
    ("Hospital Teófilo Dávila", "Monumento al Bananero", 1050),
    ("Hospital Teófilo Dávila", "Av. Ferroviaria", 1250),
    ("Parque Zoila Ugarte", "Circunvalación Norte (Oeste)", 750),
    ("Parque Zoila Ugarte", "Circunvalación Norte (Centro)", 1150),
    ("Av. Las Palmeras", "Paseo Shopping", 1150),
    ("Av. Las Palmeras", "Circunvalación Norte (Centro)", 1050),
    ("Circunvalación Norte (Oeste)", "Circunvalación Norte (Centro)", 1450),
    ("Circunvalación Norte (Centro)", "Paseo Shopping", 1250),
    ("Circunvalación Norte (Centro)", "Vía Primavera", 1750),
    ("Paseo Shopping", "Terminal Terrestre", 1150),
    ("Paseo Shopping", "Vía Primavera", 750),
    ("Vía Primavera", "Terminal Terrestre", 1200),
    ("Terminal Terrestre", "UTMACH", 950),
    ("Terminal Terrestre", "Monumento al Bananero", 1150),
    ("Monumento al Bananero", "UTMACH", 1100),
    ("Monumento al Bananero", "Av. Ferroviaria", 800),
    ("UTMACH", "El Cambio", 1650),
    ("Av. Ferroviaria", "El Cambio", 2400),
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


# Prueba rápida por consola si ejecutas: python grafo.py
if __name__ == "__main__":
    g = construir_grafo_machala()
    rutas = g.obtener_rutas("Malecón Puerto Bolívar", "UTMACH")
    for idx, (camino, metros) in enumerate(rutas, start=1):
        etiqueta = "Óptima" if idx == 1 else f"Alternativa {idx - 1}"
        print(f"{etiqueta} ({metros / 1000:.2f} km): {' -> '.join(camino)}")