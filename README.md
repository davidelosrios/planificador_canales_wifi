# Planificador de Canales para una Red Inalámbrica

Aplicación de escritorio desarrollada en Python bajo el paradigma de Programación Orientada a Objetos (POO) para modelar la proximidad entre puntos de acceso (AP) inalámbricos en un plano 2D, construir su grafo de interferencias y asignar canales mediante una heurística voraz de coloreado de grafos.

## Integrantes
* [David Santiago De los Rios Gonzalez]

## Arquitectura del Proyecto
El código está separado por responsabilidades en los siguientes módulos:
* `models/punto_acceso.py`: Clase `PuntoAcceso` que encapsula coordenadas $(x, y)$, canal asignado y cálculo de distancia euclidiana.
* `models/grafo_red.py`: Clase `GrafoRed` que construye las listas de adyacencia según el umbral de distancia y contabiliza los conflictos activos.
* `logic/planificador.py`: Clase `PlanificadorCanales` que ejecuta el algoritmo voraz de coloreado (Welsh-Powell) y genera el reporte comparativo antes/después.
* `logic/validador.py`: Clase `Validador` encargada de validar entradas y controlar errores previsibles.
* `ui/ventana_principal.py`: Interfaz gráfica (GUI) en `tkinter` nativo con plano 2D interactivo, sin dependencias externas.
* `tests/test_casos.py`: Suite con los 3 casos de prueba exigidos (normal, condición límite y entrada inválida).

## Ejecución
No requiere instalar librerías externas (usa únicamente la biblioteca estándar de Python).
* **Ejecutar la aplicación:** `python main.py`
* **Ejecutar los casos de prueba:** `python tests/test_casos.py`

## Justificación del Algoritmo y Limitaciones de la Heurística
Se implementó el algoritmo voraz **Welsh-Powell**:
1. Ordena los puntos de acceso de mayor a menor grado (los que tienen más vecinos en rango de interferencia se atienden primero).
2. Recorre cada nodo y le asigna el primer canal disponible que no esté en uso por ninguno de sus vecinos directos.
3. En condiciones límite (cuando todos los canales están ocupados por vecinos), selecciona el canal que genera la menor cantidad de conflictos posibles.

**¿Por qué una heurística voraz no garantiza siempre la solución óptima?**
El problema de encontrar el mínimo número de canales sin conflictos equivale al problema del *número cromático* en grafos, el cual es **NP-completo**. Un algoritmo voraz toma la mejor decisión local en cada paso sin retroceder ni explorar todas las combinaciones posibles; por ello, dependiendo de la topología del grafo y del orden de evaluación, puede utilizar más canales de los estrictamente necesarios o dejar conflictos evitables. A cambio, ofrece soluciones rápidas y prácticas en tiempo polinomial.

## Casos de Prueba Verificados
1. **Funcionamiento normal:** 4 APs con umbral de 10 m y 3 canales disponibles; reduce los conflictos de 3 a 0.
2. **Condición límite:** Grafo completo $K_4$ (4 APs todos dentro del umbral) con solo 2 canales disponibles; el sistema no falla y reduce los conflictos de 6 a 2 (mínimo teórico posible).
3. **Entradas inválidas:** Umbral negativo (`-5`), coordenadas no numéricas (`"abc"`) y 0 canales disponibles; el sistema captura las excepciones y muestra alertas claras sin detener la ejecución.

## Uso y Validación de Herramientas de IA
* **Herramienta utilizada:** Gemini (asistencia en diseño modular POO, implementación del algoritmo Welsh-Powell, interfaz gráfica en Tkinter y depuración).
* **Validación realizada:** Todo el código generado fue integrado manualmente por módulos, verificado paso a paso en consola y validado mediante la ejecución de los tres casos de prueba (`tests/test_casos.py`) y pruebas manuales interactivas en la interfaz gráfica (modificación de coordenadas, umbrales y canales).