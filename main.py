from typing import Dict, List, Tuple


class Camino:
    """
    Representa una arista del grafo.
    Cada camino conecta el lugar actual con un destino y guarda varios datos.
    """

    def _init_(self, destino, distancia, tiempo, congestion, accesible, estado):
        self.destino = destino
        self.distancia = distancia
        self.tiempo = tiempo
        self.congestion = congestion
        self.accesible = accesible
        self.estado = estado


class GrafoCampus:
    """
    Representa el campus de la Universidad de Medellín mediante lista de adyacencia.

    La estructura queda así:
    {
        "Lugar": [Camino(...), Camino(...)]
    }
    """

    def _init_(self):
        self.listaAdy: Dict[str, List[Camino]] = {}

    def agregar_lugar(self, lugar: str):
        """
        Agrega un vértice al grafo.
        Si ya existe, no hace nada para evitar borrar sus conexiones.
        """
        if lugar not in self.listaAdy:
            self.listaAdy[lugar] = []

    def agregar_camino(
        self,
        origen: str,
        destino: str,
        distancia: float,
        tiempo: float,
        congestion: float,
        accesible: bool,
        estado: str = "disponible",
        dirigido: bool = False
    ):
        """
        Agrega una arista entre dos lugares.

        estado puede ser:
        - disponible
        - bloqueado
        - mantenimiento

        Si dirigido es False, el camino se guarda en ambos sentidos.
        """
        estados_validos = ["disponible", "bloqueado", "mantenimiento"]

        if estado not in estados_validos:
            raise ValueError("Estado no válido. Use: disponible, bloqueado o mantenimiento.")

        self.agregar_lugar(origen)
        self.agregar_lugar(destino)

        camino = Camino(destino, distancia, tiempo, congestion, accesible, estado)
        self.listaAdy[origen].append(camino)

        if not dirigido:
            camino_inverso = Camino(origen, distancia, tiempo, congestion, accesible, estado)
            self.listaAdy[destino].append(camino_inverso)

    def listar_lugares(self):
        """
        Muestra los lugares disponibles en el campus.
        """
        print("\nLugares disponibles:")

        contador = 1
        for lugar in self.listaAdy:
            print(f"{contador}. {lugar}")
            contador += 1

    def camino_es_valido(self, camino: Camino, criterio: str) -> bool:
        """
        Define si un camino se puede usar o no.

        Reglas:
        1. No se usan caminos bloqueados.
        2. No se usan caminos en mantenimiento.
        3. Si el criterio es accesible, no se usan caminos sin accesibilidad.
        """
        if camino.estado == "bloqueado":
            return False

        if camino.estado == "mantenimiento":
            return False

        if criterio == "accesible" and not camino.accesible:
            return False

        return True

    def obtener_peso(self, camino: Camino, criterio: str) -> float:
        """
        Retorna el valor que Dijkstra debe minimizar según el criterio elegido.
        """
        if criterio == "distancia":
            return camino.distancia

        if criterio == "tiempo":
            return camino.tiempo

        if criterio == "congestion":
            return camino.congestion

        if criterio == "accesible":
            # Supuesto del proyecto:
            # Para ruta accesible se filtran caminos no accesibles
            # y luego se busca la menor distancia.
            return camino.distancia

        raise ValueError("Criterio no válido.")

    def dijkstra(self, origen: str, destino: str, criterio: str) -> Tuple[float, List[str]]:
        """
        Calcula la mejor ruta entre origen y destino según el criterio seleccionado.
        """
        if criterio not in ["distancia", "tiempo", "congestion", "accesible"]:
            return float("inf"), []

        if origen not in self.listaAdy or destino not in self.listaAdy:
            return float("inf"), []

        distancias = {lugar: float("inf") for lugar in self.listaAdy}
        distancias[origen] = 0

        predecesores = {lugar: None for lugar in self.listaAdy}
        visitados = set()

        while len(visitados) < len(self.listaAdy):

            lugar_actual = None
            menor_distancia = float("inf")

            # Buscar el lugar no visitado con menor costo acumulado.
            for lugar in self.listaAdy:
                if lugar not in visitados and distancias[lugar] < menor_distancia:
                    menor_distancia = distancias[lugar]
                    lugar_actual = lugar

            if lugar_actual is None:
                break

            if lugar_actual == destino:
                break

            visitados.add(lugar_actual)

            for camino in self.listaAdy[lugar_actual]:

                if not self.camino_es_valido(camino, criterio):
                    continue

                vecino = camino.destino

                if vecino in visitados:
                    continue

                peso = self.obtener_peso(camino, criterio)
                nuevo_costo = distancias[lugar_actual] + peso

                if nuevo_costo < distancias[vecino]:
                    distancias[vecino] = nuevo_costo
                    predecesores[vecino] = lugar_actual

        if distancias[destino] == float("inf"):
            return float("inf"), []

        ruta = []
        actual = destino

        while actual is not None:
            ruta.insert(0, actual)
            actual = predecesores[actual]

        return distancias[destino], ruta

    def arbol_expansion_minima(self, inicio: str = None) -> Tuple[float, List[Tuple[str, str, float]]]:
        """
        Implementación sencilla del algoritmo de Prim.

        Objetivo:
        conectar todos los lugares usando la menor distancia total.

        Para este árbol solo se tienen en cuenta caminos disponibles.
        No se filtra por accesibilidad porque el enunciado dice que los visitantes
        no tienen restricciones de movilidad.
        """
        if len(self.listaAdy) == 0:
            return 0, []

        if inicio is None or inicio not in self.listaAdy:
            inicio = list(self.listaAdy.keys())[0]

        visitados = {inicio}
        conexiones_arbol = []
        distancia_total = 0

        while len(visitados) < len(self.listaAdy):

            mejor_origen = None
            mejor_destino = None
            menor_distancia = float("inf")

            for origen in visitados:
                for camino in self.listaAdy[origen]:

                    if camino.estado != "disponible":
                        continue

                    if camino.destino not in visitados and camino.distancia < menor_distancia:
                        menor_distancia = camino.distancia
                        mejor_origen = origen
                        mejor_destino = camino.destino

            if mejor_destino is None:
                return float("inf"), conexiones_arbol

            visitados.add(mejor_destino)
            conexiones_arbol.append((mejor_origen, mejor_destino, menor_distancia))
            distancia_total += menor_distancia

        return distancia_total, conexiones_arbol