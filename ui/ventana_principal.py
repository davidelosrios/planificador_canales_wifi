import math
import tkinter as tk
from tkinter import ttk, messagebox

from models.punto_acceso import PuntoAcceso
from models.grafo_red import GrafoRed
from logic.planificador import PlanificadorCanales
from logic.validador import Validador


class VentanaPrincipal(tk.Tk):
    """Interfaz gráfica principal del Planificador de Canales Wi-Fi (sin librerías externas)."""

    COLORES_CANALES = [
        "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd",
        "#17becf", "#e377c2", "#bcbd22", "#8c564b",
    ]

    def __init__(self):
        super().__init__()
        self.title("Planificador de Canales - Red Inalámbrica")
        self.geometry("1160x700")
        self.minsize(1000, 640)

        self.grafo = GrafoRed(umbral_distancia=10.0)
        self.ultimo_reporte = None
        self.var_mostrar_distancias = tk.BooleanVar(value=True)

        self._construir_interfaz()
        self._actualizar_vista()

    def _construir_interfaz(self):
        # Panel izquierdo (Controles)
        panel_izq = ttk.Frame(self, padding=12)
        panel_izq.pack(side=tk.LEFT, fill=tk.Y)

        # --- Sección 1: Agregar / Editar AP ---
        marco_ap = ttk.LabelFrame(panel_izq, text="Punto de Acceso (AP)", padding=10)
        marco_ap.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(marco_ap, text="ID (ej. AP-1):").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.entry_id = ttk.Entry(marco_ap, width=16)
        self.entry_id.grid(row=0, column=1, pady=2)

        ttk.Label(marco_ap, text="Posición X:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.entry_x = ttk.Entry(marco_ap, width=16)
        self.entry_x.grid(row=1, column=1, pady=2)

        ttk.Label(marco_ap, text="Posición Y:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.entry_y = ttk.Entry(marco_ap, width=16)
        self.entry_y.grid(row=2, column=1, pady=2)

        ttk.Button(marco_ap, text="Agregar / Actualizar AP", command=self._agregar_ap).grid(
            row=3, column=0, columnspan=2, sticky=tk.EW, pady=(8, 2)
        )
        ttk.Button(marco_ap, text="Eliminar AP por ID", command=self._eliminar_ap).grid(
            row=4, column=0, columnspan=2, sticky=tk.EW, pady=2
        )

        # --- Sección 2: Parámetros de Red ---
        marco_param = ttk.LabelFrame(panel_izq, text="Parámetros de Interferencia", padding=10)
        marco_param.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(marco_param, text="Umbral distancia:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.entry_umbral = ttk.Entry(marco_param, width=12)
        self.entry_umbral.insert(0, "10.0")
        self.entry_umbral.grid(row=0, column=1, pady=2)

        ttk.Label(marco_param, text="Canales disponibles:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.entry_canales = ttk.Entry(marco_param, width=12)
        self.entry_canales.insert(0, "3")
        self.entry_canales.grid(row=1, column=1, pady=2)

        ttk.Button(marco_param, text="Aplicar Umbral", command=self._aplicar_umbral).grid(
            row=2, column=0, columnspan=2, sticky=tk.EW, pady=(6, 4)
        )

        ttk.Checkbutton(
            marco_param,
            text="Mostrar distancias en aristas",
            variable=self.var_mostrar_distancias,
            command=self._dibujar_grafo
        ).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=2)

        # --- Sección 3: Escenarios y Ejecución ---
        marco_acciones = ttk.LabelFrame(panel_izq, text="Escenarios y Ejecución", padding=10)
        marco_acciones.pack(fill=tk.X, pady=(0, 8))

        self.combo_escenario = ttk.Combobox(
            marco_acciones,
            values=["Red Normal (7 APs)", "Caso Límite (K4, 2 canales)"],
            state="readonly",
            width=24
        )
        self.combo_escenario.current(0)
        self.combo_escenario.pack(fill=tk.X, pady=(0, 4))

        ttk.Button(
            marco_acciones, text="Cargar Escenario", command=self._cargar_escenario
        ).pack(fill=tk.X, pady=2)
        ttk.Button(
            marco_acciones, text="▶ Planificar Canales (Voraz)", command=self._ejecutar_planificador
        ).pack(fill=tk.X, pady=4)
        ttk.Button(
            marco_acciones, text="Resetear todos a Canal 1", command=self._resetear_canales
        ).pack(fill=tk.X, pady=2)
        ttk.Button(
            marco_acciones, text="Limpiar Todo", command=self._limpiar_todo
        ).pack(fill=tk.X, pady=2)

        # --- Sección 4: Resultados Numéricos ---
        marco_res = ttk.LabelFrame(panel_izq, text="Resumen de Conflictos", padding=10)
        marco_res.pack(fill=tk.BOTH, expand=True)

        self.lbl_resumen = ttk.Label(
            marco_res, text="Agrega APs o carga un escenario.", justify=tk.LEFT, font=("Segoe UI", 9)
        )
        self.lbl_resumen.pack(anchor=tk.W)

        # Panel derecho (Plano 2D arriba + Tabla interactiva abajo)
        panel_der = ttk.Frame(self, padding=(0, 10, 10, 10))
        panel_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        marco_plano = ttk.LabelFrame(panel_der, text="Plano 2D de Puntos de Acceso y Grafo de Conflictos", padding=8)
        marco_plano.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 8))

        self.canvas = tk.Canvas(marco_plano, bg="white", highlightthickness=1, highlightbackground="#cccccc")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda event: self._dibujar_grafo())

        # Tabla interactiva de APs
        marco_tabla = ttk.LabelFrame(panel_der, text="Detalle de Puntos de Acceso (haz clic en una fila para editar)", padding=6)
        marco_tabla.pack(side=tk.BOTTOM, fill=tk.X)

        columnas = ("id", "x", "y", "vecinos", "canal")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=6)
        self.tabla.heading("id", text="ID")
        self.tabla.heading("x", text="Coord X (m)")
        self.tabla.heading("y", text="Coord Y (m)")
        self.tabla.heading("vecinos", text="Vecinos en rango")
        self.tabla.heading("canal", text="Canal asignado")

        for col, ancho in [("id", 100), ("x", 100), ("y", 100), ("vecinos", 130), ("canal", 120)]:
            self.tabla.column(col, width=ancho, anchor=tk.CENTER)

        scroll_tabla = ttk.Scrollbar(marco_tabla, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_tabla.set)

        self.tabla.pack(side=tk.LEFT, fill=tk.X, expand=True)
        scroll_tabla.pack(side=tk.RIGHT, fill=tk.Y)
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)

    def _al_seleccionar_fila(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        if valores:
            self.entry_id.delete(0, tk.END)
            self.entry_id.insert(0, valores[0])
            self.entry_x.delete(0, tk.END)
            self.entry_x.insert(0, valores[1])
            self.entry_y.delete(0, tk.END)
            self.entry_y.insert(0, valores[2])

    def _agregar_ap(self):
        try:
            ap_id = Validador.validar_id(self.entry_id.get())
            x = Validador.validar_coordenada(self.entry_x.get(), "X")
            y = Validador.validar_coordenada(self.entry_y.get(), "Y")

            self.grafo.agregar_ap(PuntoAcceso(ap_id, x, y, canal=1))
            self.ultimo_reporte = None
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Entrada inválida", str(e))

    def _eliminar_ap(self):
        try:
            ap_id = Validador.validar_id(self.entry_id.get())
            if ap_id not in self.grafo.puntos_acceso:
                messagebox.showwarning("No encontrado", f"No existe un AP con ID '{ap_id}'.")
                return
            self.grafo.eliminar_ap(ap_id)
            self.ultimo_reporte = None
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Entrada inválida", str(e))

    def _aplicar_umbral(self):
        try:
            umbral = Validador.validar_umbral(self.entry_umbral.get())
            self.grafo.establecer_umbral(umbral)
            self.ultimo_reporte = None
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Umbral inválido", str(e))

    def _ejecutar_planificador(self):
        if not self.grafo.puntos_acceso:
            messagebox.showwarning("Red vacía", "Agrega al menos un punto de acceso antes de planificar.")
            return
        try:
            umbral = Validador.validar_umbral(self.entry_umbral.get())
            cant_canales = Validador.validar_cantidad_canales(self.entry_canales.get())

            self.grafo.establecer_umbral(umbral)
            lista_canales = list(range(1, cant_canales + 1))
            planificador = PlanificadorCanales(canales_disponibles=lista_canales)

            self.ultimo_reporte = planificador.asignar_canales_voraz(self.grafo)
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))

    def _cargar_escenario(self):
        escenario = self.combo_escenario.get()
        self.grafo = GrafoRed(umbral_distancia=10.0)
        self.entry_umbral.delete(0, tk.END)
        self.entry_umbral.insert(0, "10.0")
        self.entry_canales.delete(0, tk.END)

        if "K4" in escenario:
            self.entry_canales.insert(0, "2")
            ejemplos = [("AP-1", 0, 0), ("AP-2", 4, 0), ("AP-3", 0, 4), ("AP-4", 4, 4)]
        else:
            self.entry_canales.insert(0, "3")
            ejemplos = [
                ("AP-1", 2, 2), ("AP-2", 8, 3), ("AP-3", 5, 8),
                ("AP-4", 14, 6), ("AP-5", 18, 12), ("AP-6", 11, 14),
                ("AP-7", 24, 10),
            ]

        for ap_id, x, y in ejemplos:
            self.grafo.agregar_ap(PuntoAcceso(ap_id, x, y, canal=1))

        self.ultimo_reporte = None
        self._actualizar_vista()

    def _resetear_canales(self):
        for ap in self.grafo.puntos_acceso.values():
            ap.canal = 1
        self.ultimo_reporte = None
        self._actualizar_vista()

    def _limpiar_todo(self):
        self.grafo = GrafoRed(umbral_distancia=10.0)
        self.ultimo_reporte = None
        self._actualizar_vista()

    def _actualizar_vista(self):
        self._dibujar_grafo()
        self._actualizar_resumen()
        self._actualizar_tabla()

    def _actualizar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for ap_id, ap in sorted(self.grafo.puntos_acceso.items()):
            num_vecinos = len(self.grafo.adyacencias.get(ap_id, []))
            self.tabla.insert("", tk.END, values=(ap.id, f"{ap.x:.1f}", f"{ap.y:.1f}", num_vecinos, f"Canal {ap.canal}"))

    def _dibujar_grafo(self):
        self.canvas.delete("all")
        ancho = max(self.canvas.winfo_width(), 400)
        alto = max(self.canvas.winfo_height(), 300)
        margen = 55

        aps = list(self.grafo.puntos_acceso.values())
        if aps:
            min_x = min(ap.x for ap in aps)
            max_x = max(ap.x for ap in aps)
            min_y = min(ap.y for ap in aps)
            max_y = max(ap.y for ap in aps)

            rango_x = max(max_x - min_x, 10.0)
            rango_y = max(max_y - min_y, 10.0)
            min_x -= rango_x * 0.18
            max_x += rango_x * 0.18
            min_y -= rango_y * 0.18
            max_y += rango_y * 0.18
        else:
            min_x, max_x, min_y, max_y = 0.0, 20.0, 0.0, 20.0

        def a_pixeles(x: float, y: float) -> tuple[float, float]:
            px = margen + ((x - min_x) / (max_x - min_x)) * (ancho - 2 * margen)
            py = (alto - margen) - ((y - min_y) / (max_y - min_y)) * (alto - 2 * margen)
            return px, py

        # 1. Cuadrícula y ejes
        pasos = 5
        for i in range(pasos + 1):
            frac = i / pasos
            x_val = min_x + frac * (max_x - min_x)
            px = margen + frac * (ancho - 2 * margen)
            self.canvas.create_line(px, margen, px, alto - margen, fill="#eeeeee", dash=(3, 3))
            self.canvas.create_text(px, alto - margen + 18, text=f"{x_val:.1f}", font=("Segoe UI", 8), fill="#555555")

            y_val = min_y + frac * (max_y - min_y)
            py = (alto - margen) - frac * (alto - 2 * margen)
            self.canvas.create_line(margen, py, ancho - margen, py, fill="#eeeeee", dash=(3, 3))
            self.canvas.create_text(margen - 25, py, text=f"{y_val:.1f}", font=("Segoe UI", 8), fill="#555555")

        self.canvas.create_rectangle(margen, margen, ancho - margen, alto - margen, outline="#999999")
        self.canvas.create_text(ancho / 2, alto - 12, text="Coordenada X (m)", font=("Segoe UI", 9, "bold"))
        self.canvas.create_text(16, alto / 2, text="Y (m)", font=("Segoe UI", 9, "bold"), angle=90)

        if not aps:
            self.canvas.create_text(
                ancho / 2, alto / 2,
                text="Sin puntos de acceso.\nElige un escenario y pulsa 'Cargar Escenario' o agrega un AP.",
                fill="#777777", font=("Segoe UI", 11), justify=tk.CENTER
            )
            return

        # 2. Aristas y etiquetas de distancia
        pares_conflicto = set(self.grafo.obtener_pares_en_conflicto())
        aristas_dibujadas = set()

        for ap_id, vecinos in self.grafo.adyacencias.items():
            ap1 = self.grafo.puntos_acceso[ap_id]
            x1, y1 = a_pixeles(ap1.x, ap1.y)
            for v_id in vecinos:
                par = tuple(sorted((ap_id, v_id)))
                if par in aristas_dibujadas:
                    continue
                aristas_dibujadas.add(par)
                ap2 = self.grafo.puntos_acceso[v_id]
                x2, y2 = a_pixeles(ap2.x, ap2.y)

                en_conflicto = par in pares_conflicto
                if en_conflicto:
                    self.canvas.create_line(x1, y1, x2, y2, fill="#e53935", width=2.5)
                else:
                    self.canvas.create_line(x1, y1, x2, y2, fill="#9e9e9e", width=1.4, dash=(4, 4))

                if self.var_mostrar_distancias.get():
                    dist = math.hypot(ap1.x - ap2.x, ap1.y - ap2.y)
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    color_txt = "#b71c1c" if en_conflicto else "#555555"
                    self.canvas.create_rectangle(mx - 19, my - 8, mx + 19, my + 8, fill="white", outline="")
                    self.canvas.create_text(mx, my, text=f"{dist:.1f}m", fill=color_txt, font=("Segoe UI", 7.5, "bold"))

        # 3. Nodos (APs)
        radio = 15
        for ap in aps:
            px, py = a_pixeles(ap.x, ap.y)
            color = self.COLORES_CANALES[(ap.canal - 1) % len(self.COLORES_CANALES)]
            self.canvas.create_oval(
                px - radio, py - radio, px + radio, py + radio,
                fill=color, outline="#222222", width=1.8
            )
            self.canvas.create_text(px, py, text=f"C{ap.canal}", fill="white", font=("Segoe UI", 8.5, "bold"))
            self.canvas.create_text(px, py - radio - 10, text=ap.id, fill="#111111", font=("Segoe UI", 8.5, "bold"))

        # 4. Leyenda en la esquina superior derecha
        lx, ly = ancho - margen - 155, margen + 10
        self.canvas.create_rectangle(lx, ly, lx + 145, ly + 44, fill="#fafafa", outline="#cccccc")
        self.canvas.create_line(lx + 10, ly + 14, lx + 32, ly + 14, fill="#e53935", width=2.5)
        self.canvas.create_text(lx + 38, ly + 14, text="Conflicto activo", anchor=tk.W, font=("Segoe UI", 8))
        self.canvas.create_line(lx + 10, ly + 31, lx + 32, ly + 31, fill="#9e9e9e", width=1.5, dash=(4, 4))
        self.canvas.create_text(lx + 38, ly + 31, text="Vecino sin conflicto", anchor=tk.W, font=("Segoe UI", 8))

    def _actualizar_resumen(self):
        total_aps = len(self.grafo.puntos_acceso)
        conflictos_actuales = self.grafo.contar_conflictos()

        texto = (
            f"Total APs: {total_aps}\n"
            f"Umbral actual: {self.grafo.umbral_distancia} m\n"
            f"Conflictos activos: {conflictos_actuales}\n"
            f"──────────────────────\n"
        )

        if self.ultimo_reporte:
            r = self.ultimo_reporte
            texto += (
                f"Última planificación:\n"
                f"• Conflictos ANTES: {r['conflictos_antes']}\n"
                f"• Conflictos DESPUÉS: {r['conflictos_despues']}\n"
                f"• Reducción: {r['reduccion']}\n"
                f"• Canales usados: {r['canales_usados']}"
            )
        else:
            texto += "Pulsa 'Planificar Canales'\npara asignar canales y ver\nla comparativa antes/después."

        self.lbl_resumen.config(text=texto)