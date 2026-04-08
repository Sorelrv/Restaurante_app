import customtkinter as ctk
from ui.styles import init_theme, toggle_theme, FONT_TITLE, FONT_NORMAL

# Importación de vistas (se irán desarrollando paso a paso)
from ui.dashboard import DashboardView
from ui.inventario import InventarioView
from ui.ventas_pos import VentasPOSView
from ui.control_ventas import ControlVentasView
from ui.reportes import ReportesView

class RestoAdminApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Inicialización de tema básico
        init_theme()

        self.title("RestoAdmin - Sistema de Gestión")
        self.geometry("1100x700")
        self.minsize(900, 600)

        # Configurar grid layout (1 fila, 2 columnas)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Frames Principales ---
        
        # 1. Menú Lateral (Sidebar)
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1) # Espacio flexible abajo
        
        # Título Sidebar
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="RestoAdmin", font=FONT_TITLE)
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))

        # 2. Contenedor Principal (Main View)
        self.main_container = ctk.CTkFrame(self, corner_radius=10, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Instanciar las Vistas
        self.views = {
            "Dashboard": DashboardView(self.main_container),
            "Inventario": InventarioView(self.main_container),
            "Punto de Venta": VentasPOSView(self.main_container),
            "Historial Ventas": ControlVentasView(self.main_container),
            "Reportes": ReportesView(self.main_container)
        }

        # Botones del Sidebar
        self.sidebar_buttons = {}
        for idx, view_name in enumerate(self.views.keys(), start=1):
            btn = ctk.CTkButton(
                self.sidebar_frame, 
                text=view_name,
                font=FONT_NORMAL,
                height=40,
                anchor="w",
                command=lambda name=view_name: self.select_view(name)
            )
            btn.grid(row=idx, column=0, padx=20, pady=5, sticky="ew")
            self.sidebar_buttons[view_name] = btn

        # Botón para cambiar Tema (Dark / Light) en la parte inferior
        self.theme_btn = ctk.CTkButton(
            self.sidebar_frame, 
            text="Alternar Tema (Oscuro/Claro)",
            command=self.toggle_appearance,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "gray90")
        )
        self.theme_btn.grid(row=7, column=0, padx=20, pady=20, sticky="s")

        # Seleccionar Vista inicial
        self.current_view_name = None
        self.select_view("Dashboard")

    def toggle_appearance(self):
        toggle_theme()

    def select_view(self, name):
        if self.current_view_name == name:
            return # Ya estamos en esta vista
            
        # Ocultar vista actual si existe
        if self.current_view_name:
            self.views[self.current_view_name].grid_forget()
            
            # Quitar estado "seleccionado" del botón (poniéndolo de color default)
            self.sidebar_buttons[self.current_view_name].configure(fg_color=["#3a7ebf", "#1f538d"]) 
            # Los colores listados son los valores default en CustomTkinter (Light/Dark)

        # Mostrar nueva vista
        self.views[name].grid(row=0, column=0, sticky="nsew")
        
        # Resaltar el botón activo
        self.sidebar_buttons[name].configure(fg_color=["#1f538d", "#14375e"]) # Un azul más oscuro/fuerte
        
        # Notificar a la vista que ha sido montada (para que refresque datos de ser necesario)
        if hasattr(self.views[name], 'on_mount'):
            self.views[name].on_mount()

        self.current_view_name = name

if __name__ == "__main__":
    app = RestoAdminApp()
    app.mainloop()
