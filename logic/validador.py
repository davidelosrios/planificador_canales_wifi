class Validador:
    """Valida las entradas del usuario antes de pasarlas al modelo."""

    @staticmethod
    def validar_id(ap_id: str) -> str:
        ap_id_limpio = str(ap_id).strip()
        if not ap_id_limpio:
            raise ValueError("El identificador (ID) del punto de acceso no puede estar vacío.")
        return ap_id_limpio

    @staticmethod
    def validar_coordenada(valor: str, nombre_eje: str) -> float:
        try:
            return float(valor)
        except (ValueError, TypeError):
            raise ValueError(f"La coordenada {nombre_eje} debe ser un número válido.")

    @staticmethod
    def validar_umbral(valor: str) -> float:
        try:
            umbral = float(valor)
        except (ValueError, TypeError):
            raise ValueError("El umbral de distancia debe ser un número válido.")
        if umbral <= 0:
            raise ValueError("El umbral de distancia debe ser mayor que 0.")
        return umbral

    @staticmethod
    def validar_cantidad_canales(valor: str) -> int:
        try:
            canales = int(valor)
        except (ValueError, TypeError):
            raise ValueError("La cantidad de canales debe ser un número entero.")
        if canales < 1:
            raise ValueError("Debe haber al menos 1 canal disponible.")
        return canales