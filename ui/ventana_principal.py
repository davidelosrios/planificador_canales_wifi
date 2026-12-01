import tkinter as tk
from tkinter import messagebox, ttk

from logic.planificador import PlanificadorCanales
from logic.validador import Validador
from models.grafo_red import GrafoRed
from models.punto_acceso import PuntoAcceso


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Planificador de Canales - Red Inalámbrica")
        self.geometry("1220x740")
        self.minsize(1020, 650)

        self.grafo = GrafoRed(umbral_distancia=10.0)
        self.ultimo_reporte = None
        self.var_mostrar_dist = tk.BooleanVar(value=True)

        self._construir_interfaz()
        self._cargar_escenario()
        self.bind("<Configure>", self._al_redimensionar)

    def _construir_interfaz(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Panel izquierdo de controles
        panel_izq = ttk.Frame(self, padding=10, width=290)
        panel_izq.grid(row=0, column=0, sticky="nsew")
        panel_izq.grid_propagate(False)

        # 1. Punto de Acceso
        marco_ap = ttk.LabelFrame(panel_izq, text="Punto de Acceso (AP)", padding=8)
        marco_ap.pack(fill="x", pady=(0, 8))

        ttk.Label(marco_ap, text="ID (ej. AP-1):").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_id = ttk.Entry(marco_ap)
        self.entry_id.grid(row=0, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(marco_ap, text="Posición X:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_x = ttk.Entry(marco_ap)
        self.entry_x.grid(row=1, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(marco_ap, text="Posición Y:").grid(row=2, column=0, sticky="w", pady=2)
        self.entry_y = ttk.Entry(marco_ap)
        self.entry_y.grid(row=2, column=1, sticky="ew", pady=2, padx=(6, 0))

        marco_ap.columnconfigure(1, weight=1)

        ttk.Button(marco_ap, text="Agregar / Actualizar AP", command=self._agregar_o_actualizar_ap).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(6, 2)
        )
        ttk.Button(marco_ap, text="Eliminar AP por ID", command=self._eliminar_ap).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=2
        )

        # 2. Parámetros de interferencia
        marco_param = ttk.LabelFrame(panel_izq, text="Parámetros de Interferencia", padding=8)
        marco_param.pack(fill="x", pady=(0, 8))

        ttk.Label(marco_param, text="Umbral distancia:").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_umbral = ttk.Entry(marco_param)
        self.entry_umbral.insert(0, "10.0")
        self.entry_umbral.grid(row=0, column=1, sticky="ew", pady=2, padx=(6, 0))

        ttk.Label(marco_param, text="Canales disponibles:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_canales = ttk.Entry(marco_param)
        self.entry_canales.insert(0, "3")
        self.entry_canales.grid(row=1, column=1, sticky="ew", pady=2, padx=(6, 0))

        marco_param.columnconfigure(1, weight=1)

        ttk.Button(marco_param, text="Aplicar Umbral", command=self._aplicar_umbral).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(6, 4)
        )
        ttk.Checkbutton(
            marco_param,
            text="Mostrar distancias en aristas",
            variable=self.var_mostrar_dist,
            command=self._dibujar_grafo,
        ).grid(row=3, column=0, columnspan=2, sticky="w")

        # 3. Escenarios y ejecución
        marco_acc = ttk.LabelFrame(panel_izq, text="Escenarios y Ejecución", padding=8)
        marco_acc.pack(fill="x", pady=(0, 8))

        self.combo_escenario = ttk.Combobox(
            marco_acc,
            values=["Red Normal (7 APs)", "Grafo Completo K4 (2 canales)"],
            state="readonly",
        )
        self.combo_escenario.set("Red Normal (7 APs)")
        self.combo_escenario.pack(fill="x", pady=(0, 6))

        ttk.Button(marco_acc, text="Cargar Escenario", command=self._cargar_escenario).pack(fill="x", pady=2)
        ttk.Button(marco_acc, text="▶ Planificar Canales (Voraz)", command=self._planificar_canales).pack(
            fill="x", pady=2
        )
        ttk.Button(marco_acc, text="Resetear todos a Canal 1", command=self._resetear_canales).pack(fill="x", pady=2)
        ttk.Button(marco_acc, text="Limpiar Todo", command=self._limpiar_todo).pack(fill="x", pady=2)

        # 4. Resumen de conflictos
        marco_res = ttk.LabelFrame(panel_izq, text="Resumen de Conflictos", padding=8)
        marco_res.pack(fill="both", expand=True)

        self.lbl_resumen = ttk.Label(marco_res, text="", justify="left", anchor="nw")
        self.lbl_resumen.pack(fill="both", expand=True)

        # Panel derecho: Canvas 2D + Tabla inferior
        panel_der = ttk.Frame(self, padding=(0, 10, 10, 10))
        panel_der.grid(row=0, column=1, sticky="nsew")
        panel_der.rowconfigure(0, weight=3)
        panel_der.rowconfigure(1, weight=1)
        panel_der.columnconfigure(0, weight=1)

        marco_canvas = ttk.LabelFrame(panel_der, text="Plano 2D de Puntos de Acceso y Grafo de Conflictos", padding=6)
        marco_canvas.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        marco_canvas.rowconfigure(0, weight=1)
        marco_canvas.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(marco_canvas, bg="#FFFFFF", highlightthickness=1, highlightbackground="#CBD5E1")
        self.canvas.grid(row=0, column=0, sticky="nsew")

        marco_tabla = ttk.LabelFrame(
            panel_der, text="Detalle de Puntos de Acceso (haz clic en una fila para editar)", padding=6
        )
        marco_tabla.grid(row=1, column=0, sticky="nsew")
        marco_tabla.rowconfigure(0, weight=1)
        marco_tabla.columnconfigure(0, weight=1)

        columnas = ("id", "x", "y", "vecinos", "canal")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=5)
        self.tabla.heading("id", text="ID")
        self.tabla.heading("x", text="Coord X (m)")
        self.tabla.heading("y", text="Coord Y (m)")
        self.tabla.heading("vecinos", text="Vecinos en rango")
        self.tabla.heading("canal", text="Canal asignado")

        for col in columnas:
            self.tabla.column(col, anchor="center", width=110)

        self.tabla.grid(row=0, column=0, sticky="nsew")
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)

    def _al_redimensionar(self, event):
        if event.widget is self:
            self._dibujar_grafo()

    def _al_seleccionar_fila(self, _event):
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

    def _agregar_o_actualizar_ap(self):
        try:
            ap_id = Validador.validar_id_ap(self.entry_id.get())
            x = Validador.validar_coordenada(self.entry_x.get(), "Posición X")
            y = Validador.validar_coordenada(self.entry_y.get(), "Posición Y")

            canal_actual = 1
            if ap_id in self.grafo.puntos_acceso:
                canal_actual = self.grafo.puntos_acceso[ap_id].canal

            self.grafo.agregar_ap(PuntoAcceso(ap_id, x, y, canal=canal_actual))
            self.ultimo_reporte = None
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Entrada inválida", str(e))

    def _eliminar_ap(self):
        ap_id = self.entry_id.get().strip()
        if not ap_id:
            messagebox.showwarning("Aviso", "Ingresa el ID del AP a eliminar.")
            return
        if ap_id not in self.grafo.puntos_acceso:
            messagebox.showwarning("Aviso", f"No existe un AP con ID '{ap_id}'.")
            return

        self.grafo.eliminar_ap(ap_id)
        self.ultimo_reporte = None
        self._actualizar_vista()

    def _aplicar_umbral(self):
        try:
            umbral = Validador.validar_umbral(self.entry_umbral.get())
            self.grafo.establecer_umbral(umbral)
            self.ultimo_reporte = None
            self._actualizar_vista()
        except ValueError as e:
            messagebox.showerror("Umbral inválido", str(e))

    def _cargar_escenario(self):
        escenario = self.combo_escenario.get()
        self.entry_umbral.delete(0, tk.END)
        self.entry_umbral.insert(0, "10.0")
        self.entry_canales.delete(0, tk.END)

        if "K4" in escenario:
            self.entry_canales.insert(0, "2")
            ejemplos = [("AP-1", 0, 0), ("AP-2", 4, 0), ("AP-3", 0, 4), ("AP-4", 4, 4)]
        else:
            self.entry_canales.insert(0, "3")
            ejemplos = [
                ("AP-1", 2, 2),
                ("AP-2", 8, 3),
                ("AP-3", 5, 8),
                ("AP-4", 14, 6),
                ("AP-5", 18, 12),
                ("AP-6", 11, 14),
                ("AP-7", 24, 10),
            ]

        nueva_red = GrafoRed(umbral_distancia=10.0)
        for ap_id, x, y in ejemplos:
            nueva_red.agregar_ap(PuntoAcceso(ap_id, x, y, canal=1))

        self.grafo = nueva_red
        self.ultimo_reporte = None
        self._actualizar_vista()

    def _planificar_canales(self):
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
        self.update_idletasks()
        self._actualizar_resumen()
        self._actualizar_tabla()
        self._dibujar_grafo()

    def _actualizar_resumen(self):
        total_aps = len(self.grafo.puntos_acceso)
        conflictos_actuales = self.grafo.contar_conflictos()

        texto = (
            f"Total APs: {total_aps}\n"
            f"Umbral actual: {self.grafo.umbral_distancia:.1f} m\n"
            f"Conflictos activos: {conflictos_actuales}\n"
            "─────────────────────────\n"
        )

        if self.ultimo_reporte:
            r = self.ultimo_reporte
            texto += (
                "Última planificación:\n"
                f"• Conflictos ANTES: {r['conflictos_antes']}\n"
                f"• Conflictos DESPUÉS: {r['conflictos_despues']}\n"
                f"• Reducción: {r['reduccion']}\n"
                f"• Canales usados: {r['canales_usados']}"
            )
        else:
            texto += "Pulsa 'Planificar Canales'\npara asignar canales y ver\nla comparativa antes/después."

        self.lbl_resumen.config(text=texto)

    def _actualizar_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for ap_id, ap in self.grafo.puntos_acceso.items():
            num_vecinos = len(self.grafo.adyacencias.get(ap_id, []))
            self.tabla.insert(
                "",
                "end",
                values=(ap.id, f"{ap.x:.1f}", f"{ap.y:.1f}", num_vecinos, f"Canal {ap.canal}"),
            )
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

        x0, y0 = a_pixeles(min_x, min_y)
        x1, y1 = a_pixeles(max_x, max_y)
        self.canvas.create_rectangle(x1, y1, x0, y0, outline="#CBD5E1", width=1, fill="#FFFFFF")

        pasos = 5
        for i in range(pasos + 1):
            frac = i / pasos
            gx = min_x + frac * (max_x - min_x)
            gy = min_y + frac * (max_y - min_y)
            px, _ = a_pixeles(gx, min_y)
            _, py = a_pixeles(min_x, gy)

            self.canvas.create_line(px, y1, px, y0, fill="#F1F5F9", dash=(2, 2))
            self.canvas.create_line(x1, py, x0, py, fill="#F1F5F9", dash=(2, 2))
            self.canvas.create_text(px, y0 + 14, text=f"{gx:.1f}", fill="#475569", font=("Segoe UI", 8))
            self.canvas.create_text(x1 - 16, py, text=f"{gy:.1f}", fill="#475569", font=("Segoe UI", 8), anchor="e")

        self.canvas.create_text(
            (x1 + x0) / 2, alto - 12, text="Coordenada X (m)", fill="#0F172A", font=("Segoe UI", 9, "bold")
        )
        self.canvas.create_text(14, (y1 + y0) / 2, text="Y (m)", fill="#0F172A", font=("Segoe UI", 9, "bold"))

        # Aristas primero para quedar debajo de los nodos
        # Aristas primero para quedar debajo de los nodos
        mostrar_dist = self.var_mostrar_dist.get()
        visitados = set()
        for ap in aps:
            for vecino_id in self.grafo.adyacencias.get(ap.id, []):
                vecino = self.grafo.puntos_acceso.get(vecino_id)
                if not vecino:
                    continue
                par = tuple(sorted([ap.id, vecino.id]))
                if par in visitados:
                    continue
                visitados.add(par)

                px1, py1 = a_pixeles(ap.x, ap.y)
                px2, py2 = a_pixeles(vecino.x, vecino.y)
                hay_conflicto = ap.canal == vecino.canal
                color_linea = "#DC2626" if hay_conflicto else "#94A3B8"
                estilo_dash = () if hay_conflicto else (4, 3)
                ancho_linea = 2.5 if hay_conflicto else 1.5

                self.canvas.create_line(px1, py1, px2, py2, fill=color_linea, width=ancho_linea, dash=estilo_dash)

                if mostrar_dist:
                    dist = ap.calcular_distancia(vecino)
                    mx, my = (px1 + px2) / 2, (py1 + py2) / 2
                    self.canvas.create_text(
                        mx,
                        my - 8,
                        text=f"{dist:.1f}m",
                        fill="#991B1B" if hay_conflicto else "#334155",
                        font=("Segoe UI", 8, "bold"),
                    )
        # Nodos encima de las aristas
        paleta_canales = [
            "#2563EB",
            "#16A34A",
            "#D97706",
            "#9333EA",
            "#0891B2",
            "#DB2777",
            "#4F46E5",
            "#65A30D",
        ]
        radio = 16
        for ap in aps:
            px, py = a_pixeles(ap.x, ap.y)
            color_nodo = paleta_canales[(ap.canal - 1) % len(paleta_canales)]
            self.canvas.create_oval(
                px - radio,
                py - radio,
                px + radio,
                py + radio,
                fill=color_nodo,
                outline="#0F172A",
                width=2,
            )
            self.canvas.create_text(px, py, text=f"C{ap.canal}", fill="#FFFFFF", font=("Segoe UI", 8, "bold"))
            self.canvas.create_text(px, py - radio - 10, text=ap.id, fill="#0F172A", font=("Segoe UI", 8, "bold"))
