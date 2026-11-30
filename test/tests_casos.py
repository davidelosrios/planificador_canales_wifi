import sys
import os

# Permite ejecutar este archivo directamente desde la carpeta tests o desde la raíz
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.punto_acceso import PuntoAcceso
from models.grafo_red import GrafoRed
from logic.planificador import PlanificadorCanales
from logic.validador import Validador


def caso_1_normal():
    print("=== CASO 1: FUNCIONAMIENTO NORMAL ===")
    red = GrafoRed(umbral_distancia=10.0)
    red.agregar_ap(PuntoAcceso("AP-1", 0, 0, canal=1))
    red.agregar_ap(PuntoAcceso("AP-2", 5, 0, canal=1))
    red.agregar_ap(PuntoAcceso("AP-3", 2, 4, canal=1))
    red.agregar_ap(PuntoAcceso("AP-4", 20, 0, canal=1))

    planificador = PlanificadorCanales(canales_disponibles=[1, 2, 3])
    reporte = planificador.asignar_canales_voraz(red)

    print("Esperado : Conflictos antes = 3, Conflictos después = 0")
    print(f"Observado: Conflictos antes = {reporte['conflictos_antes']}, Conflictos después = {reporte['conflictos_despues']}")
    assert reporte["conflictos_antes"] == 3
    assert reporte["conflictos_despues"] == 0
    print("Resultado: PASÓ\n")


def caso_2_condicion_limite():
    print("=== CASO 2: CONDICIÓN LÍMITE (Grafo completo K4 con solo 2 canales) ===")
    # 4 APs todos dentro del umbral entre sí (6 conflictos iniciales), pero solo 2 canales disponibles
    red = GrafoRed(umbral_distancia=10.0)
    red.agregar_ap(PuntoAcceso("AP-1", 0, 0, canal=1))
    red.agregar_ap(PuntoAcceso("AP-2", 3, 0, canal=1))
    red.agregar_ap(PuntoAcceso("AP-3", 0, 3, canal=1))
    red.agregar_ap(PuntoAcceso("AP-4", 3, 3, canal=1))

    planificador = PlanificadorCanales(canales_disponibles=[1, 2])
    reporte = planificador.asignar_canales_voraz(red)

    print("Esperado : No colapsa; reduce de 6 conflictos a 2 (mínimo posible con 2 canales en K4)")
    print(f"Observado: Conflictos antes = {reporte['conflictos_antes']}, Conflictos después = {reporte['conflictos_despues']}")
    assert reporte["conflictos_antes"] == 6
    assert reporte["conflictos_despues"] == 2
    print("Resultado: PASÓ\n")


def caso_3_entrada_invalida():
    print("=== CASO 3: ENTRADAS INVÁLIDAS ===")
    entradas_malas = [
        ("Umbral negativo", lambda: Validador.validar_umbral("-5")),
        ("Coordenada con letras", lambda: Validador.validar_coordenada("abc", "X")),
        ("Cero canales", lambda: Validador.validar_cantidad_canales("0")),
    ]

    for nombre, funcion in entradas_malas:
        try:
            funcion()
            assert False, f"Debió lanzar error para: {nombre}"
        except ValueError as e:
            print(f"• {nombre} -> Error atrapado correctamente: {e}")

    print("Resultado: PASÓ\n")


if __name__ == "__main__":
    caso_1_normal()
    caso_2_condicion_limite()
    caso_3_entrada_invalida()
    print("TODOS LOS CASOS DE PRUEBA PASARON CORRECTAMENTE.")