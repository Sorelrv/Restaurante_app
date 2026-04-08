import customtkinter as ctk
import datetime
from database import obtener_ventas_del_dia, obtener_productos_bajo_stock
from ui.styles import FONT_TITLE, FONT_SUBTITLE, FONT_NORMAL

class DashboardView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        # Grid básico
        self.grid_rowconfigure(0, weight=0) # Título
        self.grid_rowconfigure(1, weight=0) # Cards
        self.grid_rowconfigure(2, weight=1) # Lista
        self.grid_columnconfigure((0, 1), weight=1)

        # Título
        self.lbl_titulo = ctk.CTkLabel(self, text="Dashboard Principal", font=FONT_TITLE)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="w")

        # Tarjeta 1: Ventas Hoy
        self.card_ventas = ctk.CTkFrame(self, corner_radius=15)
        self.card_ventas.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        ctk.CTkLabel(self.card_ventas, text="Ventas del Día (Bs.)", font=FONT_SUBTITLE).pack(pady=(15, 5))
        self.lbl_ingresos = ctk.CTkLabel(self.card_ventas, text="0.00", font=("Roboto", 30, "bold"), text_color="#1fcf54")
        self.lbl_ingresos.pack(pady=(0, 15))

        # Tarjeta 2: Transacciones Hoy
        self.card_transacciones = ctk.CTkFrame(self, corner_radius=15)
        self.card_transacciones.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        ctk.CTkLabel(self.card_transacciones, text="Transacciones", font=FONT_SUBTITLE).pack(pady=(15, 5))
        self.lbl_tickets = ctk.CTkLabel(self.card_transacciones, text="0", font=("Roboto", 30, "bold"), text_color="#3a7ebf")
        self.lbl_tickets.pack(pady=(0, 15))

        # Sección: Alertas de Stock
        self.alerta_frame = ctk.CTkFrame(self, corner_radius=10)
        self.alerta_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=20, sticky="nsew")
        ctk.CTkLabel(self.alerta_frame, text="⚠ Productos con Stock Crítico", font=FONT_SUBTITLE, text_color="#e34d4d").pack(pady=10)
        
        self.scrollable_alertas = ctk.CTkScrollableFrame(self.alerta_frame, fg_color="transparent")
        self.scrollable_alertas.pack(fill="both", expand=True, padx=10, pady=10)

    def on_mount(self):
        """Método llamado por app.py al mostrar la vista. Sirve para recargar datos."""
        hoy = datetime.datetime.now().strftime("%Y-%m-%d")
        ventas_hoy = obtener_ventas_del_dia(hoy)
        
        ingresos = ventas_hoy['ingresos'] if ventas_hoy['ingresos'] else 0.0
        transacciones = ventas_hoy['transacciones'] if ventas_hoy['transacciones'] else 0
        
        self.lbl_ingresos.configure(text=f"{ingresos:.2f}")
        self.lbl_tickets.configure(text=f"{transacciones}")

        # Limpiar lista anterior
        for widget in self.scrollable_alertas.winfo_children():
            widget.destroy()

        productos_alarma = obtener_productos_bajo_stock()
        if not productos_alarma:
            ctk.CTkLabel(self.scrollable_alertas, text="Todo está en orden. ¡Buen stock!", font=FONT_NORMAL).pack(pady=20)
        else:
            for p in productos_alarma:
                texto = f"[{p['categoria']}] {p['nombre']} - Stock restante: {p['stock']} (Mínimo: {p['stock_minimo']})"
                ctk.CTkLabel(self.scrollable_alertas, text=texto, font=FONT_NORMAL, text_color="#f5a142").pack(anchor="w", pady=2)
