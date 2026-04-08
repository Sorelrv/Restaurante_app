import customtkinter as ctk
import datetime
from database import obtener_reporte_ventas, obtener_productos_top
from ui.styles import FONT_TITLE, FONT_SUBTITLE, FONT_NORMAL

class ReportesView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)
        
        self.lbl_titulo = ctk.CTkLabel(self, text="Reportes y Estadísticas", font=FONT_TITLE)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="w")

        # Tarjeta Izquierda (Top Productos)
        self.frame_top = ctk.CTkFrame(self, corner_radius=15)
        self.frame_top.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.frame_top, text="Top 5 Productos Más Vendidos", font=FONT_SUBTITLE).pack(pady=(20, 10))
        
        self.container_top = ctk.CTkFrame(self.frame_top, fg_color="transparent")
        self.container_top.pack(fill="both", expand=True, padx=20, pady=10)

        # Tarjeta Derecha (Ventas 7 Días)
        self.frame_ventas = ctk.CTkFrame(self, corner_radius=15)
        self.frame_ventas.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.frame_ventas, text="Ventas de los Últimos 7 Días", font=FONT_SUBTITLE).pack(pady=(20, 10))

        self.container_ventas = ctk.CTkFrame(self.frame_ventas, fg_color="transparent")
        self.container_ventas.pack(fill="both", expand=True, padx=20, pady=10)

    def on_mount(self):
        self.cargar_reporte_top()
        self.cargar_reporte_semanal()

    def cargar_reporte_top(self):
        for widget in self.container_top.winfo_children():
            widget.destroy()

        top_productos = obtener_productos_top(limite=5)
        
        if not top_productos:
            ctk.CTkLabel(self.container_top, text="No hay suficientes datos de ventas.", font=FONT_NORMAL).pack(pady=20)
            return

        # Calcular el maximo para la barra de progreso
        max_vendido = max([p['total_vendido'] for p in top_productos]) if top_productos else 1
        
        for p in top_productos:
            row = ctk.CTkFrame(self.container_top, fg_color="transparent")
            row.pack(fill="x", pady=10)
            
            # Nombre y cantidad
            top_info = ctk.CTkFrame(row, fg_color="transparent")
            top_info.pack(fill="x")
            ctk.CTkLabel(top_info, text=f"{p['nombre']} ({p['categoria']})", font=FONT_NORMAL, anchor="w").pack(side="left")
            ctk.CTkLabel(top_info, text=f"{p['total_vendido']} unds.", font=("Roboto", 14, "bold")).pack(side="right")
            
            # Barra progreso
            progreso_val = p['total_vendido'] / max_vendido
            bar = ctk.CTkProgressBar(row, progress_color="#1fcf54", height=10)
            bar.pack(fill="x", pady=(5, 0))
            bar.set(progreso_val)


    def cargar_reporte_semanal(self):
        for widget in self.container_ventas.winfo_children():
            widget.destroy()

        # Calcular fechas
        hoy = datetime.datetime.now().date()
        hace_7_dias = hoy - datetime.timedelta(days=6)
        
        ventas_data = obtener_reporte_ventas(hace_7_dias.strftime("%Y-%m-%d"), hoy.strftime("%Y-%m-%d"))
        
        # Mapear resultados a diccionario para rellenar días sin ventas
        ventas_dict = { v['fecha']: v['ingresos'] for v in ventas_data }
        
        dias_plot = []
        ingresos_plot = []
        
        # Iterar ultimos 7 dias generados
        for i in range(7):
            dia_actual = hace_7_dias + datetime.timedelta(days=i)
            dia_str = dia_actual.strftime("%Y-%m-%d")
            dia_corto = dia_actual.strftime("%a %d") # Ej: Mon 05
            
            ingreso = ventas_dict.get(dia_str, 0.0)
            dias_plot.append(dia_corto)
            ingresos_plot.append(ingreso)

        max_ingreso = max(ingresos_plot) if ingresos_plot and max(ingresos_plot) > 0 else 1

        for dia, ingreso in zip(dias_plot, ingresos_plot):
            row = ctk.CTkFrame(self.container_ventas, fg_color="transparent")
            row.pack(fill="x", pady=8)
            
            top_info = ctk.CTkFrame(row, fg_color="transparent")
            top_info.pack(fill="x")
            ctk.CTkLabel(top_info, text=dia, font=FONT_NORMAL, anchor="w").pack(side="left")
            ctk.CTkLabel(top_info, text=f"{ingreso:.2f} Bs.", font=("Roboto", 14, "bold")).pack(side="right")
            
            progreso_val = ingreso / max_ingreso
            bar = ctk.CTkProgressBar(row, progress_color="#3a7ebf", height=10)
            bar.pack(fill="x", pady=(5, 0))
            bar.set(progreso_val)
