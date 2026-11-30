from models.punto_acceso import PuntoAcceso


class GrafoRed:
    """Modela la red inalámbrica como un grafo de conflictos por proximidad."""

    def __init__(self, umbral_distancia: float = 10.0):
        self.umbral_distancia = float(umbral_distancia)
        self.puntos_acceso: dict[str, PuntoAcceso] = {}
        self.adyacencias: dict[str, list[str]] = {}

    def agregar_ap(self, ap: PuntoAcceso) -> None:
        """Agrega o actualiza un punto de acceso en la red."""
        self.puntos_acceso[ap.id] = ap
        self.construir_grafo_conflictos()

    def eliminar_ap(self, ap_id: str) -> None:
        """Elimina un punto de acceso por su ID y recalcula el grafo."""
        if ap_id in self.puntos_acceso:
            del self.puntos_acceso[ap_id]
            self.construir_grafo_conflictos()

    def establecer_umbral(self, nuevo_umbral: float) -> None:
        """Cambia el umbral de interferencia y reconstruye las conexiones."""
        self.umbral_distancia = float(nuevo_umbral)
        self.construir_grafo_conflictos()

    def construir_grafo_conflictos(self) -> None:
        """Conecta pares de APs cuya distancia sea menor o igual al umbral."""
        self.adyacencias = {ap_id: [] for ap_id in self.puntos_acceso}
        lista_aps = list(self.puntos_acceso.values())

        for i in range(len(lista_aps)):
            for j in range(i + 1, len(lista_aps)):
                ap1 = lista_aps[i]
                ap2 = lista_aps[j]
                if ap1.calcular_distancia(ap2) <= self.umbral_distancia:
                    self.adyacencias[ap1.id].append(ap2.id)
                    self.adyacencias[ap2.id].append(ap1.id)

    def obtener_pares_en_conflicto(self) -> list[tuple[str, str]]:
        """Devuelve la lista de pares de APs vecinos que comparten el mismo canal."""
        conflictos = []
        visitados = set()

        for ap_id, vecinos in self.adyacencias.items():
            canal_actual = self.puntos_acceso[ap_id].canal
            for vecino_id in vecinos:
                par = tuple(sorted((ap_id, vecino_id)))
                if par not in visitados:
                    visitados.add(par)
                    if canal_actual is not None and canal_actual == self.puntos_acceso[vecino_id].canal:
                        conflictos.append(par)

        return conflictos

    def contar_conflictos(self) -> int:
        """Retorna el número total de conflictos activos en la red."""
        return len(self.obtener_pares_en_conflicto())