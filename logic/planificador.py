from models.grafo_red import GrafoRed


class PlanificadorCanales:
    """Ejecuta el algoritmo voraz de coloreado de grafos para asignar canales."""

    def __init__(self, canales_disponibles: list[int] | None = None):
        # Por defecto usa 3 canales (como los clásicos 1, 6, 11 o 1, 2, 3)
        self.canales_disponibles = canales_disponibles or [1, 2, 3]

    def asignar_canales_voraz(self, grafo: GrafoRed) -> dict:
        """
        Asigna canales usando la heurística voraz Welsh-Powell:
        1. Ordena los APs de mayor a menor grado (más vecinos primero).
        2. Asigna el primer canal libre que no usen sus vecinos.
        3. Si no hay canal libre (condición límite), elige el que genere menos conflictos.
        """
        grafo.construir_grafo_conflictos()
        conflictos_antes = grafo.contar_conflictos()

        # Paso 1: Ordenar APs por cantidad de vecinos (descendente)
        aps_ordenados = sorted(
            grafo.puntos_acceso.keys(),
            key=lambda ap_id: len(grafo.adyacencias.get(ap_id, [])),
            reverse=True
        )

        # Reiniciar canales temporalmente para calcular desde cero
        asignacion: dict[str, int] = {}

        # Paso 2 y 3: Recorrer y asignar el mejor canal disponible
        for ap_id in aps_ordenados:
            vecinos = grafo.adyacencias.get(ap_id, [])
            canales_vecinos = [asignacion[v] for v in vecinos if v in asignacion]

            # Buscar el primer canal que NO esté en los vecinos
            canal_elegido = None
            for canal in self.canales_disponibles:
                if canal not in canales_vecinos:
                    canal_elegido = canal
                    break

            # Condición límite: si todos los canales están ocupados por vecinos,
            # elegir el canal que menos veces se repita entre los vecinos
            if canal_elegido is None:
                canal_elegido = min(
                    self.canales_disponibles,
                    key=lambda c: canales_vecinos.count(c)
                )

            asignacion[ap_id] = canal_elegido

        # Aplicar los canales nuevos al grafo
        for ap_id, canal in asignacion.items():
            grafo.puntos_acceso[ap_id].canal = canal

        conflictos_despues = grafo.contar_conflictos()

        return {
            "conflictos_antes": conflictos_antes,
            "conflictos_despues": conflictos_despues,
            "reduccion": conflictos_antes - conflictos_despues,
            "canales_usados": len(set(asignacion.values())) if asignacion else 0,
        }