"""Ventana principal y controlador de navegación de la Calculadora de Álgebra Lineal.
Gestiona el sidebar, el dashboard interactivo y la alternancia de temas y formatos.
Tema de clase: interfaz gráfica integrada para el aprendizaje de álgebra lineal.
Elaborado por: Grupo x"""

import os
import time
import customtkinter as ctk
import tkinter as tk
from typing import Dict, List, Optional

from src.ui.cargador_guia import cargar_ejercicio_en_app
from src.ui.matrix_canvas import MatrixCanvas, PlaybackControls, create_matrix_steps_from_gauss
from src.core.gauss import resolver_gauss, resolver_gauss_jordan, copiar_matriz, Matriz, SolucionUnica, SolucionInfinita, SinSolucion, SolucionGeneral, PasoGauss
from src.core.domain import formatear_numero, formatear_fraccion, a_subindice
from src.ui.vectors_view import VectorsView
from src.ui.matrix_ops_view import MatrixOpsView
from src.ui.lu_view import LUView
from src.ui.teoremas_view import TeoremasView
from src.ui.numericos.hub import NumericosView
from src.ui.light_theme import (
    LIGHT, SIDEBAR, apply_light_palette, card_style, configure_light_defaults,
    dashboard_card_surface,
)

class App(ctk.CTk):
    """
    Ventana principal de PyMatrix con Arquitectura Moderna (Sidebar + Dashboard).
    Navega entre Inicio, Gauss/Jordan, Vectores en ℝⁿ y Operaciones Matriciales.
    """
    
    def __init__(self, modulo_inicial: str = "inicio", ejercicio_inicial: Optional[str] = None):
        super().__init__()
        self._root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        self._cmd_path = os.path.join(self._root_dir, ".pymatrix_cmd")
        self._hb_path = os.path.join(self._root_dir, ".pymatrix_running")

        # Configuración de ventana
        self.title("PyMatrix - Calculadora de Álgebra Lineal")
        escala = self._get_window_scaling()
        ancho_pantalla = max(self.winfo_vrootwidth(), int(self.winfo_screenwidth() * escala))
        alto_pantalla = max(self.winfo_vrootheight(), int(self.winfo_screenheight() * escala))
        ancho_ventana = min(1100, max(1, int((ancho_pantalla - 80) / escala)))
        alto_ventana = min(700, max(1, int((alto_pantalla - 120) / escala)))
        self.geometry(f"{ancho_ventana}x{alto_ventana}")
        self.minsize(min(850, ancho_ventana), min(500, alto_ventana))
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        configure_light_defaults()
        self.configure(fg_color=(LIGHT["background"], "#111827"))
        
        # Grid principal: 2 columnas (Sidebar y Contenido)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables de estado
        self._modo_numero = "fraccion"
        self._modulo_activo = "inicio"
        self._nav_btns: Dict[str, ctk.CTkButton] = {}

        self._setup_ui()
        self._show_module(modulo_inicial)
        self._light_refresh_pending = False
        self.bind_all("<ButtonRelease-1>", self._sync_light_after_interaction, add="+")
        self.bind_all("<Control-g>", lambda _e: self.entry_guia.focus_set(), add="+")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._actualizar_latido()
        self._revisar_comando_externo()
        if ejercicio_inicial:
            self.after(120, lambda c=ejercicio_inicial: self.cargar_ejercicio(c))

    def _setup_ui(self):
        """Construye el Sidebar, el Topbar del contenido y los paneles de los módulos."""
        
        # ================= SIDEBAR =================
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=SIDEBAR["background"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(1, weight=1)

        # Logo
        logo_label = ctk.CTkLabel(self.sidebar, text="PyMatrix  ▦", font=ctk.CTkFont(size=22, weight="bold"), text_color=("#7dd3fc", "#38bdf8"))
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        # Botones de navegación
        self.nav_scroll = ctk.CTkScrollableFrame(self.sidebar, width=175, fg_color="transparent")
        self.nav_scroll.grid(row=1, column=0, sticky="nsew", padx=5)
        self.nav_scroll.grid_columnconfigure(0, weight=1)
        self._nav_btns["inicio"] = self._create_sidebar_btn("🏠 Inicio", "inicio", 0)
        self._nav_btns["gauss"] = self._create_sidebar_btn("📐 Gauss / Jordan", "gauss", 1)
        self._nav_btns["vectores"] = self._create_sidebar_btn("🚀 Vectores en ℝⁿ", "vectores", 2)
        self._nav_btns["matrices"] = self._create_sidebar_btn("🧮 Matrices", "matrices", 3)
        self._nav_btns["lu"] = self._create_sidebar_btn("🔷 Factorización LU", "lu", 4)
        self._nav_btns["teoremas"] = self._create_sidebar_btn("🔬 Teoremas", "teoremas", 5)
        self._nav_btns["numericos"] = self._create_sidebar_btn("🎯 Métodos Num.", "numericos", 6)

        # Configuraciones (Abajo)
        config_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        config_frame.grid(row=2, column=0, padx=16, pady=(0, 18), sticky="ew")

        guia_row = ctk.CTkFrame(config_frame, fg_color="transparent")
        guia_row.pack(fill="x", pady=(0, 10))
        self.entry_guia = ctk.CTkEntry(guia_row, height=28)
        self.entry_guia.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.entry_guia.bind("<Return>", lambda _e: self._ir_a_ejercicio_ui())
        ctk.CTkButton(
            guia_row, text="Ir", width=38, height=28,
            fg_color=("#0284c7", "#0369a1"), hover_color=("#0369a1", "#075985"),
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._ir_a_ejercicio_ui,
        ).pack(side="left")
        
        ctk.CTkLabel(config_frame, text="Formato:", font=ctk.CTkFont(size=12), text_color=SIDEBAR["muted"]).pack(anchor="w")
        self.fmt_seg = ctk.CTkSegmentedButton(
            config_frame, 
            values=["Fracción", "Decimal"],
            command=self._change_number_format,
            selected_color=SIDEBAR["active"],
            selected_hover_color=SIDEBAR["hover"]
        )
        self.fmt_seg.pack(fill="x", pady=(5, 15))
        self.fmt_seg.set("Fracción")

        ctk.CTkLabel(config_frame, text="Tema:", font=ctk.CTkFont(size=12), text_color=SIDEBAR["muted"]).pack(anchor="w")
        self.theme_seg = ctk.CTkSegmentedButton(
            config_frame,
            values=["Dark", "Light"],
            command=self._change_theme,
            selected_color=SIDEBAR["active"],
            selected_hover_color=SIDEBAR["hover"]
        )
        self.theme_seg.pack(fill="x", pady=(5, 0))
        self.theme_seg.set("Dark")

        # ================= CONTENIDO PRINCIPAL =================
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        # Crear paneles de módulos
        self._create_dashboard()
        self._create_gauss_panel()
        
        self.vectores_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.vectores_panel.grid_rowconfigure(0, weight=1)
        self.vectores_panel.grid_columnconfigure(0, weight=1)
        self.vectores_view = VectorsView(self.vectores_panel, lambda: self._modo_numero)
        self.vectores_view.grid(row=0, column=0, sticky="nsew")
        
        self.matrices_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.matrices_panel.grid_rowconfigure(0, weight=1)
        self.matrices_panel.grid_columnconfigure(0, weight=1)
        self.matrices_view = MatrixOpsView(self.matrices_panel, lambda: self._modo_numero)
        self.matrices_view.grid(row=0, column=0, sticky="nsew")

        self.lu_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.lu_panel.grid_rowconfigure(0, weight=1)
        self.lu_panel.grid_columnconfigure(0, weight=1)
        self.lu_view = LUView(self.lu_panel, lambda: self._modo_numero, self.matrices_view.banco_matrices)
        self.lu_view.grid(row=0, column=0, sticky="nsew")

        self.teoremas_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.teoremas_panel.grid_rowconfigure(0, weight=1)
        self.teoremas_panel.grid_columnconfigure(0, weight=1)
        self.teoremas_view = TeoremasView(
            self.teoremas_panel, lambda: self._modo_numero, self.matrices_view.banco_matrices
        )
        self.teoremas_view.grid(row=0, column=0, sticky="nsew")

        self.numericos_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.numericos_panel.grid_rowconfigure(0, weight=1)
        self.numericos_panel.grid_columnconfigure(0, weight=1)
        self.numericos_view = NumericosView(self.numericos_panel, lambda: self._modo_numero)
        self.numericos_view.grid(row=0, column=0, sticky="nsew")

    def _create_sidebar_btn(self, text: str, modulo: str, row: int) -> ctk.CTkButton:
        btn = ctk.CTkButton(
            self.nav_scroll,
            text=text,
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="transparent",
            text_color=SIDEBAR["text"],
            hover_color=SIDEBAR["hover"],
            command=lambda m=modulo: self._show_module(m)
        )
        btn.grid(row=row, column=0, sticky="ew", padx=10, pady=5)
        return btn

    def _create_dashboard(self):
        self.inicio_panel = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        
        header = ctk.CTkLabel(self.inicio_panel, text="¡Bienvenido a PyMatrix!", font=ctk.CTkFont(size=28, weight="bold"))
        header.pack(pady=(24, 8))
        sub = ctk.CTkLabel(self.inicio_panel, text="Selecciona una herramienta matemática para comenzar", text_color="gray")
        sub.pack(pady=(0, 16))

        cards_frame = ctk.CTkFrame(self.inicio_panel, fg_color="transparent")
        cards_frame.pack(pady=(0, 24))
        cards_frame.grid_columnconfigure((0, 1), weight=1, uniform="card_col")
        cards_frame.grid_rowconfigure((0, 1, 2), weight=1, uniform="card_row")

        self.dashboard_cards = [
            self._create_card(cards_frame, 0, 0, "📐 Sistemas Gauss/Jordan", "Resuelve sistemas lineales Ax=b mostrando el proceso de eliminación paso a paso.", "gauss", "#1d4ed8"),
            self._create_card(cards_frame, 0, 1, "🧮 Álgebra de Matrices", "Operaciones básicas (suma, resta, producto), transposición, determinantes e inversas.", "matrices", "#7c3aed"),
            self._create_card(cards_frame, 1, 0, "🚀 Vectores en ℝⁿ", "Operaciones básicas, producto punto, combinaciones e independencia lineal.", "vectores", "#0d9488"),
            self._create_card(cards_frame, 1, 1, "🔬 Verificador de Propiedades", "Comprueba ambos miembros de las igualdades de operaciones, inversas y determinantes.", "teoremas", "#b45309"),
            self._create_card(cards_frame, 2, 0, "🔷 Factorización LU", "Obtén L y U, verifica L·U=A y resuelve Ax=b con doble sustitución.", "lu", "#0891b2"),
            self._create_card(cards_frame, 2, 1, "🎯 Métodos Numéricos", "Newton-Raphson, Bisección, Jacobi, Gauss-Seidel, gráficas y errores.", "numericos", "#0f766e"),
        ]
        self._dashboard_columnas = 2
        self.inicio_panel.bind("<Configure>", self._reorganizar_dashboard, add="+")
        for widget in (header, sub, cards_frame):
            self._enlazar_scroll_dashboard(widget)

    def _enlazar_scroll_dashboard(self, widget):
        """Enlaza solo hojas Tk para evitar eventos duplicados en controles CTk."""

        hijos = widget.winfo_children()
        if hijos:
            for hijo in hijos:
                self._enlazar_scroll_dashboard(hijo)
            return
        for secuencia in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget.bind(secuencia, self._scroll_dashboard, add="+")

    def _scroll_dashboard(self, event):
        """Dirige la rueda al canvas interno del inicio, incluso sobre tarjetas."""

        if event.num in (4, 5):
            pasos = -3 if event.num == 4 else 3
        else:
            delta = getattr(event, "delta", 0)
            pasos = (-1 if delta > 0 else 1) * max(1, abs(delta) // 120) * 3
        self.inicio_panel._parent_canvas.yview_scroll(pasos, "units")
        return "break"

    def _create_card(self, parent, row, col, title, desc, target_module, color):
        card = ctk.CTkFrame(parent, corner_radius=12,
                            fg_color=(dashboard_card_surface(color), "#1e293b"),
                            border_width=1, border_color=(LIGHT["border"], "#334155"),
                            width=340, height=160)
        card.grid(row=row, column=col, padx=12, pady=12)
        card.pack_propagate(False)
        card.grid_propagate(False)
        
        title_light, title_dark, button_dark, hover_light, hover_dark = card_style(color)
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=15, weight="bold"),
                     text_color=(title_light, title_dark)).pack(pady=(14, 6), padx=16, anchor="w")
        lbl_desc = ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=12),
                                text_color=("gray40", "gray70"), wraplength=300,
                                height=44, anchor="nw", justify="left")
        lbl_desc.pack(padx=16, anchor="w")
        
        btn = ctk.CTkButton(card, text="Abrir", fg_color=(title_light, button_dark),
                            hover_color=(hover_light, hover_dark), width=95, height=34,
                            font=ctk.CTkFont(size=12, weight="bold"),
                            command=lambda m=target_module: self._show_module(m))
        btn.pack(side="bottom", pady=12, padx=16, anchor="e")
        return card

    def _reorganizar_dashboard(self, event):
        """Pasa las tarjetas a una columna si dos excederían el ancho visible."""

        columnas = 2 if event.width >= int(740 * self._get_window_scaling()) else 1
        if columnas == self._dashboard_columnas:
            return
        self._dashboard_columnas = columnas
        for indice, tarjeta in enumerate(self.dashboard_cards):
            tarjeta.grid(row=indice // columnas, column=indice % columnas, sticky="")

    def _show_module(self, modulo: str):
        self._modulo_activo = modulo
        
        # Actualizar Sidebar
        for key, btn in self._nav_btns.items():
            if key == modulo:
                btn.configure(fg_color=SIDEBAR["active"], text_color=SIDEBAR["text"])
            else:
                btn.configure(fg_color="transparent", text_color=SIDEBAR["text"])

        # Ocultar todos
        self.inicio_panel.grid_forget()
        self.gauss_panel.grid_forget()
        self.vectores_panel.grid_forget()
        self.matrices_panel.grid_forget()
        self.lu_panel.grid_forget()
        self.teoremas_panel.grid_forget()
        self.numericos_panel.grid_forget()

        # Mostrar activo
        if modulo == "inicio":
            self.inicio_panel.grid(row=0, column=0, sticky="nsew")
        elif modulo == "gauss":
            self.gauss_panel.grid(row=0, column=0, sticky="nsew")
        elif modulo == "vectores":
            self.vectores_panel.grid(row=0, column=0, sticky="nsew")
            self.vectores_view.refresh_format()
        elif modulo == "matrices":
            self.matrices_panel.grid(row=0, column=0, sticky="nsew")
            self.matrices_view.refresh_format()
        elif modulo == "lu":
            self.lu_panel.grid(row=0, column=0, sticky="nsew")
            self.lu_view.actualizar_banco()
            self.lu_view.refresh_format()
        elif modulo == "teoremas":
            self.teoremas_panel.grid(row=0, column=0, sticky="nsew")
            self.teoremas_view.actualizar_banco()
            self.teoremas_view.refresh_format()
        elif modulo == "numericos":
            self.numericos_panel.grid(row=0, column=0, sticky="nsew")
            self.numericos_view.refresh_format()
        if ctk.get_appearance_mode() == "Light":
            apply_light_palette(self, True)

    def _change_number_format(self, mode_str: str):
        self._modo_numero = "decimal" if mode_str == "Decimal" else "fraccion"
        if hasattr(self, 'vectores_view'):
            self.vectores_view.refresh_format()
        if hasattr(self, 'matrices_view'):
            self.matrices_view.refresh_format()
        if hasattr(self, 'lu_view'):
            self.lu_view.refresh_format()
        if hasattr(self, 'teoremas_view'):
            self.teoremas_view.refresh_format()
        if hasattr(self, 'numericos_view'):
            self.numericos_view.refresh_format()

    def _change_theme(self, mode: str):
        if mode == "Dark":
            apply_light_palette(self, False)
        ctk.set_appearance_mode(mode)
        if mode == "Light":
            apply_light_palette(self, True)
        self.matrix_canvas._refresh_theme()
        self.numericos_view.set_theme(mode)

    def _sync_light_after_interaction(self, _event) -> None:
        """Da el tema correcto a matrices y tarjetas creadas por una acción."""
        if ctk.get_appearance_mode() != "Light" or self._light_refresh_pending:
            return
        self._light_refresh_pending = True
        self.after_idle(self._refresh_light_widgets)

    def _refresh_light_widgets(self) -> None:
        self._light_refresh_pending = False
        if ctk.get_appearance_mode() == "Light":
            apply_light_palette(self, True)

    # =========================================================================
    # MÓDULO GAUSS (Se mantiene la lógica funcional, adaptada al nuevo layout)
    # =========================================================================
    def _create_gauss_panel(self):
        self.gauss_panel = ctk.CTkFrame(self.main_container, corner_radius=0, fg_color="transparent")
        self.gauss_panel.grid_columnconfigure(0, weight=0, minsize=380)
        self.gauss_panel.grid_columnconfigure(1, weight=1)
        self.gauss_panel.grid_rowconfigure(0, weight=1)
        
        self.left_panel = ctk.CTkScrollableFrame(self.gauss_panel, width=380, corner_radius=0, fg_color=("#f1f5f9", "#111827"))
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.left_panel.grid_rowconfigure(2, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)
        
        # 1. Tamaño
        sec1_frame = ctk.CTkFrame(self.left_panel, fg_color=("#ffffff", "#1f2937"), corner_radius=10)
        sec1_frame.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))
        sec1_frame.grid_columnconfigure(3, weight=1)
        ctk.CTkLabel(sec1_frame, text="1. Tamaño del Sistema", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, columnspan=4, sticky="w", padx=12, pady=(10, 6))
        
        ctk.CTkLabel(sec1_frame, text="Ecs (m):").grid(row=1, column=0, padx=(12, 2))
        self.entry_m = ctk.CTkEntry(sec1_frame, width=45, justify="center")
        self.entry_m.grid(row=1, column=1, padx=2)
        self.entry_m.insert(0, "3")
        
        ctk.CTkLabel(sec1_frame, text="Vars (n):").grid(row=1, column=2, padx=2)
        self.entry_n = ctk.CTkEntry(sec1_frame, width=45, justify="center")
        self.entry_n.grid(row=1, column=3, padx=(2, 12), sticky="w")
        self.entry_n.insert(0, "3")
        
        btn_frame = ctk.CTkFrame(sec1_frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=4, pady=(10, 12), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(btn_frame, text="Generar", width=80, command=self.generar_matriz).grid(row=0, column=0, padx=(12, 4))
        ctk.CTkButton(btn_frame, text="🎲 Ejemplo", width=80, fg_color="#475569", hover_color="#334155", command=self.cargar_ejemplo).grid(row=0, column=1, padx=(4, 12))
        
        # 2. Método
        sec2_frame = ctk.CTkFrame(self.left_panel, fg_color=("#ffffff", "#1f2937"), corner_radius=10)
        sec2_frame.grid(row=1, column=0, sticky="ew", padx=14, pady=6)
        sec2_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(sec2_frame, text="2. Método de Resolución", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 6))
        
        self.metodo_var = tk.StringVar(value="Gauss-Jordan")
        self.seg_method = ctk.CTkSegmentedButton(sec2_frame, values=["Gauss", "Gauss-Jordan"], variable=self.metodo_var, command=self._on_method_changed)
        self.seg_method.grid(row=1, column=0, sticky="ew", padx=12)
        
        self.lbl_metodo_desc = ctk.CTkLabel(sec2_frame, text="Gauss-Jordan: Reduce a Forma Escalonada Reducida (RREF)", font=ctk.CTkFont(size=10), text_color="gray")
        self.lbl_metodo_desc.grid(row=2, column=0, sticky="w", padx=12, pady=(4, 10))

        # 3. Coeficientes
        sec3_frame = ctk.CTkFrame(self.left_panel, fg_color=("#ffffff", "#1f2937"), corner_radius=10)
        sec3_frame.grid(row=2, column=0, sticky="nsew", padx=14, pady=6)
        sec3_frame.grid_columnconfigure(0, weight=1)
        sec3_frame.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(sec3_frame, text="3. Coeficientes y Términos [A | b]", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 0))
        
        self.input_scroll = ctk.CTkScrollableFrame(sec3_frame, fg_color="transparent", orientation="horizontal")
        self.input_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        
        # Botón Resolver
        sec4_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        sec4_frame.grid(row=3, column=0, sticky="ew", padx=14, pady=(6, 14))
        sec4_frame.grid_columnconfigure(0, weight=1)
        self.btn_resolver = ctk.CTkButton(sec4_frame, text="🚀 Resolver Sistema", font=ctk.CTkFont(size=14, weight="bold"), fg_color=("#10b981", "#059669"), hover_color=("#059669", "#047857"), height=40, command=self.resolver)
        self.btn_resolver.grid(row=0, column=0, sticky="ew")

        # Right Panel
        self.right_panel = ctk.CTkFrame(self.gauss_panel, corner_radius=0, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.right_panel.grid_rowconfigure(0, weight=3)
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)
        
        self.tabview = ctk.CTkTabview(self.right_panel)
        self.tabview.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.tab_visual = self.tabview.add("📊 Visualización Paso a Paso")
        self.tab_text = self.tabview.add("📝 Detalle de Operaciones (Texto)")
        
        self.tab_visual.grid_columnconfigure(0, weight=1)
        self.tab_visual.grid_rowconfigure(0, weight=1)
        self.tab_text.grid_columnconfigure(0, weight=1)
        self.tab_text.grid_rowconfigure(0, weight=1)

        self.canvas_frame = ctk.CTkFrame(self.tab_visual, corner_radius=10,
                                         fg_color=(LIGHT["border"], "#0f172a"))
        self.canvas_frame.grid(row=0, column=0, sticky="nsew")
        self.matrix_canvas = MatrixCanvas(self.canvas_frame)
        self.matrix_canvas.pack(fill="both", expand=True, padx=4, pady=4)
        self.playback_controls = PlaybackControls(self.tab_visual, self.matrix_canvas)
        self.playback_controls.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.text_log = ctk.CTkTextbox(self.tab_text, font=ctk.CTkFont(family="Consolas", size=13), fg_color=("#f8fafc", "#1e293b"), text_color=("#0f172a", "#f8fafc"), corner_radius=10)
        self.text_log.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.text_log.configure(state="disabled")

        self._create_bottom_conclusion()
        self.generar_matriz()

    def _create_bottom_conclusion(self):
        self.results_frame = ctk.CTkFrame(self.right_panel, corner_radius=10,
                                          fg_color=(LIGHT["card_alt"], "#1e293b"))
        self.results_frame.grid(row=1, column=0, sticky="nsew")
        self.results_frame.grid_columnconfigure((0, 1, 2), weight=1)
        self.results_frame.grid_rowconfigure(1, weight=1)
        
        header_concl = ctk.CTkFrame(self.results_frame, fg_color="transparent", height=30)
        header_concl.grid(row=0, column=0, columnspan=3, sticky="ew", padx=15, pady=(10, 0))
        ctk.CTkLabel(header_concl, text="🎯 RESUMEN DE LA SOLUCIÓN Y CLASIFICACIÓN", font=ctk.CTkFont(size=12, weight="bold"), text_color=("#0284c7", "#38bdf8")).pack(side="left")

        self.card_clasif = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.card_clasif.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        ctk.CTkLabel(self.card_clasif, text="Tipo de Sistema", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w")
        self.lbl_tipo_badge = ctk.CTkLabel(self.card_clasif, text="Sin resolver", font=ctk.CTkFont(size=12, weight="bold"), fg_color="#475569", text_color="white", corner_radius=6, padx=10, pady=4)
        self.lbl_tipo_badge.pack(anchor="w", pady=(5, 5))
        self.lbl_clasif_desc = ctk.CTkLabel(self.card_clasif, text="Listo para resolver...", font=ctk.CTkFont(size=11), text_color="gray", wraplength=180, justify="left")
        self.lbl_clasif_desc.pack(anchor="w")

        self.card_vars = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.card_vars.grid(row=1, column=1, sticky="nsew", padx=15, pady=10)
        ctk.CTkLabel(self.card_vars, text="Estructura de Variables", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w")
        self.lbl_vars_basicas = ctk.CTkLabel(self.card_vars, text="• Variables Básicas (Pivotes): -", font=ctk.CTkFont(size=11), text_color=("#0284c7", "#38bdf8"), justify="left")
        self.lbl_vars_basicas.pack(anchor="w", pady=(5, 2))
        self.lbl_vars_libres = ctk.CTkLabel(self.card_vars, text="• Variables Libres (Parámetros): -", font=ctk.CTkFont(size=11), text_color=("#d97706", "#fbbf24"), justify="left")
        self.lbl_vars_libres.pack(anchor="w")

        self.card_resp = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.card_resp.grid(row=1, column=2, sticky="nsew", padx=15, pady=10)
        ctk.CTkLabel(self.card_resp, text="Conjunto Solución", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w")
        self.lbl_solucion_final = ctk.CTkLabel(self.card_resp, text="Esperando resolución...", font=ctk.CTkFont(size=12), text_color="gray", justify="left")
        self.lbl_solucion_final.pack(anchor="w", pady=(5, 0))

    def _on_method_changed(self, value: str):
        if value.lower() == "gauss":
            self.lbl_metodo_desc.configure(text="Gauss: Reduce a Forma Escalonada (REF) simple.")
        else:
            self.lbl_metodo_desc.configure(text="Gauss-Jordan: Reduce a Forma Escalonada Reducida (RREF).")

    def _enlazar_scroll_gauss(self, widget):
        """Enlaza la rueda del ratón sobre la cuadrícula horizontal para desplazar left_panel verticalmente."""
        def _on_wheel(event):
            shift = getattr(self.input_scroll, "_shift_pressed", False) or (getattr(event, "state", 0) & 0x0001 != 0)
            if shift:
                if event.num in (4, 5):
                    pasos = -1 if event.num == 4 else 1
                else:
                    delta = getattr(event, "delta", 0)
                    pasos = -int(delta / 6) if delta else 0
                if self.input_scroll._parent_canvas.xview() != (0.0, 1.0):
                    self.input_scroll._parent_canvas.xview("scroll", pasos, "units")
                return "break"
            else:
                if event.num in (4, 5):
                    pasos = -3 if event.num == 4 else 3
                else:
                    delta = getattr(event, "delta", 0)
                    pasos = (-1 if delta > 0 else 1) * max(1, abs(delta) // 120) * 3
                if self.left_panel._parent_canvas.yview() != (0.0, 1.0):
                    self.left_panel._parent_canvas.yview_scroll(pasos, "units")
                return "break"

        def _enlazar(w):
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                try:
                    w.bind(seq, _on_wheel, add="+")
                except Exception:
                    pass
            if hasattr(w, "_entry"):
                for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                    try:
                        w._entry.bind(seq, _on_wheel, add="+")
                    except Exception:
                        pass
            for child in w.winfo_children():
                _enlazar(child)

        _enlazar(widget)

    def generar_matriz(self):
        try:
            m = int(self.entry_m.get())
            n = int(self.entry_n.get())
            if m <= 0 or n <= 0 or m > 12 or n > 12: raise ValueError
        except ValueError:
            self._log_text("❌ Error: Dimensiones deben ser entre 1 y 12.", limpiar=True)
            return

        for widget in self.input_scroll.winfo_children():
            widget.destroy()
            
        self.entries_matriz = []
        self.input_scroll.configure(height=38 + 32 * m)
        header_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkLabel(header_frame, text="", width=32).grid(row=0, column=0, padx=2)
        
        for j in range(n + 1):
            if j < n:
                ctk.CTkLabel(header_frame, text=f"x{a_subindice(j+1)}", font=ctk.CTkFont(weight="bold"), width=50, text_color=("#0284c7", "#38bdf8")).grid(row=0, column=j+1, padx=2)
            else:
                ctk.CTkLabel(header_frame, text="= b", font=ctk.CTkFont(weight="bold"), width=50, text_color=("#e11d48", "#f43f5e")).grid(row=0, column=j+1, padx=2)
        
        for i in range(m):
            row_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
            row_frame.grid(row=i+1, column=0, sticky="ew", pady=2)
            ctk.CTkLabel(row_frame, text=f"E{a_subindice(i+1)}", width=32, text_color="gray").grid(row=0, column=0, padx=2)
            fila_entries = []
            for j in range(n + 1):
                e = ctk.CTkEntry(row_frame, width=50, justify="center")
                e.grid(row=0, column=j+1, padx=2)
                e.insert(0, "0")
                fila_entries.append(e)
            self.entries_matriz.append(fila_entries)
        
        self._enlazar_scroll_gauss(self.input_scroll)
        self.left_panel.update_idletasks()
        if hasattr(self.left_panel, "_parent_canvas"):
            self.left_panel._parent_canvas.configure(scrollregion=self.left_panel._parent_canvas.bbox("all"))

        self.matrix_canvas.load_steps([])
        self._reset_conclusion()
        self._log_text(f"✓ Sistema {m}x{n} generado. Ingrese los coeficientes.", limpiar=True)

    def cargar_ejemplo(self):
        self.entry_m.delete(0, 'end'); self.entry_m.insert(0, "3")
        self.entry_n.delete(0, 'end'); self.entry_n.insert(0, "3")
        self.generar_matriz()
        
        ejemplo = [
            [2,  1, -1,   8],
            [-3, -1, 2, -11],
            [-2,  1, 2,  -3]
        ]
        
        for i, fila in enumerate(ejemplo):
            for j, val in enumerate(fila):
                self.entries_matriz[i][j].delete(0, 'end')
                self.entries_matriz[i][j].insert(0, str(val))
        self._log_text("✓ Ejemplo 3x3 cargado. Presione 'Resolver Sistema'.", limpiar=True)

    def leer_matriz_interfaz(self) -> List[List[float]]:
        matriz_amp = []
        for fila_entries in self.entries_matriz:
            fila_vals = []
            for entry in fila_entries:
                val_str = entry.get().strip()
                if "/" in val_str:
                    num, den = val_str.split("/")
                    fila_vals.append(float(num) / float(den))
                else:
                    fila_vals.append(float(val_str))
            matriz_amp.append(fila_vals)
        return matriz_amp

    def _log_text(self, texto: str, limpiar: bool = False):
        self.text_log.configure(state="normal")
        if limpiar:
            self.text_log.delete("1.0", "end")
        self.text_log.insert("end", texto + "\n")
        self.text_log.configure(state="disabled")
        self.text_log.see("end")

    def _reset_conclusion(self):
        self.lbl_tipo_badge.configure(text="Sin resolver", fg_color="#475569")
        self.lbl_clasif_desc.configure(text="Listo para resolver...")
        self.lbl_vars_basicas.configure(text="• Variables Básicas (Pivotes): -")
        self.lbl_vars_libres.configure(text="• Variables Libres (Parámetros): -")
        self.lbl_solucion_final.configure(text="Esperando resolución...")

    def resolver(self):
        try:
            A_amp = self.leer_matriz_interfaz()
        except ValueError:
            self._log_text("❌ Error: Por favor, ingrese solo números válidos (ej. 2, -1.5, 3/4).", limpiar=True)
            return

        usar_jordan = self.metodo_var.get().lower() != "gauss"
        resolver_fn = resolver_gauss_jordan if usar_jordan else resolver_gauss

        self.matrix_canvas.load_steps([])
        self._log_text("🚀 INICIANDO ELIMINACIÓN GAUSSIANA...\n", limpiar=True)
        self.tabview.set("📊 Visualización Paso a Paso")

        try:
            pasos, clasificacion, sol_gen = resolver_fn(A_amp)

            # Visualización animada
            try:
                steps_visual = create_matrix_steps_from_gauss(pasos, A_amp)
                self.matrix_canvas.load_steps(steps_visual)
                self.matrix_canvas.set_number_mode(self._modo_numero)
            except Exception as e_vis:
                self._log_text(f"⚠ Advertencia visualización: {e_vis}", limpiar=False)

            # Log de texto
            self._refresh_text_log(pasos)

            # Clasificar resultado
            if isinstance(clasificacion, SolucionUnica):
                self.lbl_tipo_badge.configure(text="Solución Única", fg_color=("#10b981", "#059669"))
                self.lbl_clasif_desc.configure(text="Sistema Consistente Determinado.")
                n_vars = len(A_amp[0]) - 1
                self.lbl_vars_basicas.configure(text=f"• Variables básicas: x₁…x{a_subindice(n_vars)}")
                self.lbl_vars_libres.configure(text="• Variables libres: Ninguna")
                sol_str = "\n".join([
                    f"x{a_subindice(i+1)} = {formatear_numero(val, self._modo_numero)}"
                    for i, val in enumerate(clasificacion.variables)
                ])
                self.lbl_solucion_final.configure(text=sol_str)

                # Comprobación automática Ax = b en el detalle de operaciones
                verif_lines = ["\n══════════════════════════════════════════════════",
                               "✓ VERIFICACIÓN SUSTITUYENDO EN LAS ECUACIONES (Ax = b):",
                               "══════════════════════════════════════════════════"]
                todas_ok = True
                for r_idx, fila in enumerate(A_amp):
                    coefs, b_val = fila[:-1], fila[-1]
                    suma = sum(c * v for c, v in zip(coefs, clasificacion.variables))
                    ok = abs(suma - b_val) < 1e-7
                    if not ok:
                        todas_ok = False
                    expr = " + ".join(
                        f"({formatear_numero(c, self._modo_numero)})·({formatear_numero(v, self._modo_numero)})"
                        for c, v in zip(coefs, clasificacion.variables)
                    )
                    verif_lines.append(
                        f"  Ec. {r_idx+1}: {expr} = {formatear_numero(suma, self._modo_numero)} "
                        f"{'==' if ok else '!='} {formatear_numero(b_val, self._modo_numero)}"
                    )
                verif_lines.append(
                    "  ► Resultado: Se cumple A·x = b exactamente." if todas_ok
                    else "  ► Advertencia: Diferencia numérica detectada."
                )
                self._log_text("\n".join(verif_lines), limpiar=False)

            elif isinstance(clasificacion, SolucionInfinita):
                self.lbl_tipo_badge.configure(text="∞ Infinitas Soluciones", fg_color=("#d97706", "#d97706"))
                self.lbl_clasif_desc.configure(text="Sistema Consistente Indeterminado.")
                libres = clasificacion.variables_libres
                n_vars = len(A_amp[0]) - 1
                basicas = [i+1 for i in range(n_vars) if i not in libres]
                self.lbl_vars_basicas.configure(text=f"• Básicas: {', '.join(f'x{a_subindice(b)}' for b in basicas)}")
                self.lbl_vars_libres.configure(text=f"• Libres: {', '.join(f'x{a_subindice(l+1)}' for l in libres)}")
                if sol_gen:
                    names = {i: f"t{a_subindice(k+1)}" for k, i in enumerate(sol_gen.variables_libres)}
                    lines = []
                    for idx, expr in sol_gen.variables_basicas.items():
                        parts = [formatear_numero(expr.constante, self._modo_numero)]
                        for t in expr.terminos:
                            coef = formatear_numero(t.coef, self._modo_numero)
                            parts.append(f"{coef}·{names.get(t.var_libre_idx, f't{t.var_libre_idx}')}")
                        lines.append(f"x{a_subindice(idx+1)} = {' + '.join(parts)}")
                    for free_idx in sol_gen.variables_libres:
                        lines.append(f"x{a_subindice(free_idx+1)} = {names[free_idx]} (libre)")
                    self.lbl_solucion_final.configure(text="\n".join(lines))
                else:
                    self.lbl_solucion_final.configure(text="Hay variables libres (ver texto).")

            elif isinstance(clasificacion, SinSolucion):
                self.lbl_tipo_badge.configure(text="Sin Solución", fg_color=("#ef4444", "#dc2626"))
                self.lbl_clasif_desc.configure(text=f"Sistema Inconsistente: {getattr(clasificacion, 'mensaje', '')}")
                self.lbl_vars_basicas.configure(text="• Variables Básicas: -")
                self.lbl_vars_libres.configure(text="• Variables Libres: -")
                self.lbl_solucion_final.configure(text="No existe solución.")

        except Exception as e:
            self._log_text(f"❌ Error al resolver: {e}", limpiar=False)
            import traceback
            self._log_text(traceback.format_exc(), limpiar=False)

    def _refresh_text_log(self, historial: List[PasoGauss]):
        self.text_log.configure(state="normal")
        self.text_log.delete("1.0", "end")
        
        for paso in historial:
            self.text_log.insert("end", f"▶ {paso.descripcion}\n")
            if paso.matriz_estado:
                for fila in paso.matriz_estado:
                    fmt_fila = [formatear_numero(v, self._modo_numero) for v in fila]
                    self.text_log.insert("end", f"   [{', '.join(fmt_fila)}]\n")
                self.text_log.insert("end", "\n")
        
        self.text_log.configure(state="disabled")

    def _formatear_lista_legible(self, elementos: list[str]) -> str:
        if not elementos: return "Ninguna"
        if len(elementos) == 1: return elementos[0]
        return ", ".join(elementos[:-1]) + " y " + elementos[-1]

    def _update_conclusion_cards(self, cols_pivote: List[int]):
        n_vars = len(self.entries_matriz[0]) - 1
        vars_basicas = [f"x{a_subindice(c+1)}" for c in cols_pivote]
        vars_libres = [f"x{a_subindice(c+1)}" for c in range(n_vars) if c not in cols_pivote]
        
        self.lbl_vars_basicas.configure(text=f"• Variables Básicas (Pivotes):\n  {self._formatear_lista_legible(vars_basicas)}")
        self.lbl_vars_libres.configure(text=f"• Variables Libres (Parámetros):\n  {self._formatear_lista_legible(vars_libres)}")

    def _ir_a_ejercicio_ui(self) -> None:
        codigo = self.entry_guia.get().strip()
        if codigo:
            self.cargar_ejercicio(codigo)

    def cargar_ejercicio(self, codigo: str) -> bool:
        """Carga automáticamente un ejercicio del catálogo (1–131)."""
        try:
            ej = cargar_ejercicio_en_app(self, codigo)
        except Exception:
            return False
        self.entry_guia.delete(0, "end")
        self.entry_guia.insert(0, ej.codigo)
        return True

    def _actualizar_latido(self) -> None:
        try:
            with open(self._hb_path, "w", encoding="utf-8") as f:
                f.write(str(time.time()))
        except OSError:
            pass
        if self.winfo_exists():
            self.after(1000, self._actualizar_latido)

    def _revisar_comando_externo(self) -> None:
        try:
            if os.path.exists(self._cmd_path):
                with open(self._cmd_path, "r", encoding="utf-8") as f:
                    codigo = f.read().strip()
                os.remove(self._cmd_path)
                if codigo:
                    self.cargar_ejercicio(codigo)
                    self.deiconify()
                    self.lift()
                    self.attributes("-topmost", True)
                    self.after(200, lambda: self.attributes("-topmost", False))
                    self.focus_force()
        except OSError:
            pass
        if self.winfo_exists():
            self.after(350, self._revisar_comando_externo)

    def _on_close(self) -> None:
        for ruta in (self._hb_path, self._cmd_path):
            try:
                if os.path.exists(ruta):
                    os.remove(ruta)
            except OSError:
                pass
        self.destroy()


def main(modulo_inicial: str = "inicio", ejercicio_inicial: Optional[str] = None):
    app = App(modulo_inicial=modulo_inicial, ejercicio_inicial=ejercicio_inicial)
    app.mainloop()

if __name__ == "__main__":
    main()
