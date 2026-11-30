import math


class PuntoAcceso:
    """Representa un punto de acceso inalámbrico (AP) en un plano 2D."""

    def __init__(self, ap_id: str, x: float, y: float, canal: int = 1):
        self.id = ap_id
        self.x = float(x)
        self.y = float(y)
        self.canal = canal  # Por defecto todos inician en canal 1 para medir conflictos iniciales

    def calcular_distancia(self, otro_ap: "PuntoAcceso") -> float:
        """Calcula la distancia euclidiana entre este AP y otro."""
        return math.hypot(self.x - otro_ap.x, self.y - otro_ap.y)

    def __repr__(self) -> str:
        return f"AP({self.id}, pos=({self.x}, {self.y}), canal={self.canal})"