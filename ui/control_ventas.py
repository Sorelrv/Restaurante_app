import customtkinter as ctk
from tkinter import messagebox
from database import obtener_ventas, observar_detalle_venta, anular_venta
from ui.styles import FONT_TITLE, FONT_SUBTITLE, FONT_NORMAL, FONT_SMALL

class ControlVentasView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        
        self.lbl_titulo = ctk.CTkLabel(self, text="Control y Registro de Ventas", font=FONT_TITLE)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=20, pady=10, sticky="w")

        # --- Mitad Izquierda: Lista de Ventas ---
        self.frame_lista = ctk.CTkFrame(self, corner_radius=10)
        self.frame_lista.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.frame_lista.grid_rowconfigure(1, weight=1)
        self.frame_lista.grid_columnconfigure(0, weight=1)

        # Encabezado
        cabecera = ctk.CTkFrame(self.frame_lista, height=30, fg_color=("gray85", "gray25"))
        cabecera.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        cabecera.grid_columnconfigure((0,1,2,3,4), weight=1)
        ctk.CTkLabel(cabecera, text="ID", font=FONT_SMALL).grid(row=0, column=0)
        ctk.CTkLabel(cabecera, text="Fecha/Hora", font=FONT_SMALL).grid(row=0, column=1)
        ctk.CTkLabel(cabecera, text="Total Bs.", font=FONT_SMALL).grid(row=0, column=2)
        ctk.CTkLabel(cabecera, text="Estado", font=FONT_SMALL).grid(row=0, column=3)
        ctk.CTkLabel(cabecera, text="Acción", font=FONT_SMALL).grid(row=0, column=4)

        self.scroll_lista = ctk.CTkScrollableFrame(self.frame_lista, fg_color="transparent")
        self.scroll_lista.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # --- Mitad Derecha: Detalle de Venta ---
        self.frame_detalle = ctk.CTkFrame(self, corner_radius=10)
        self.frame_detalle.grid(row=1, column=1, padx=(0, 20), pady=10, sticky="nsew")
        self.frame_detalle.grid_rowconfigure(1, weight=1)
        self.frame_detalle.grid_columnconfigure(0, weight=1)

        self.lbl_detalle_titulo = ctk.CTkLabel(self.frame_detalle, text="Detalle de Venta", font=FONT_SUBTITLE)
        self.lbl_detalle_titulo.grid(row=0, column=0, pady=10)

        self.scroll_detalle = ctk.CTkScrollableFrame(self.frame_detalle, fg_color="transparent")
        self.scroll_detalle.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.btn_anular = ctk.CTkButton(self.frame_detalle, text="Anular Venta", fg_color="#e34d4d", hover_color="#a83232", command=self.procesar_anulacion, state="disabled")
        self.btn_anular.grid(row=2, column=0, pady=15, padx=20, sticky="ew")

        self.venta_actual_seleccionada = None

    def on_mount(self):
        self.limpiar_detalle()
        self.cargar_ventas()

    def cargar_ventas(self):
        for widget in self.scroll_lista.winfo_children():
            widget.destroy()

        ventas = obtener_ventas()
        
        for v in ventas:
            row = ctk.CTkFrame(self.scroll_lista, corner_radius=5)
            row.pack(fill="x", pady=2, padx=5)
            row.grid_columnconfigure((0,1,2,3,4), weight=1)

            ctk.CTkLabel(row, text=f"#{v['id_venta']}").grid(row=0, column=0)
            ctk.CTkLabel(row, text=v['fecha_hora']).grid(row=0, column=1)
            ctk.CTkLabel(row, text=f"{v['total']:.2f} Bs.", font=("Roboto", 14, "bold")).grid(row=0, column=2)
            
            color_estado = "#1fcf54" if v['estado'] == 'Activa' else "#e34d4d"
            ctk.CTkLabel(row, text=v['estado'], text_color=color_estado).grid(row=0, column=3)
            
            btn_ver = ctk.CTkButton(row, text="Ver Detalles", width=100, height=30, fg_color="#3a7ebf", hover_color="#266199", command=lambda v=v: self.ver_detalle(v))
            btn_ver.grid(row=0, column=4, pady=5)

    def ver_detalle(self, venta):
        self.venta_actual_seleccionada = venta
        
        # Limpiar anterior
        for widget in self.scroll_detalle.winfo_children():
            widget.destroy()
            
        self.lbl_detalle_titulo.configure(text=f"Detalle Ticket #{venta['id_venta']}\nTipo Pago: {venta['metodo_pago']}")

        detalles = observar_detalle_venta(venta['id_venta'])
        
        for d in detalles:
            item_frame = ctk.CTkFrame(self.scroll_detalle, fg_color="transparent")
            item_frame.pack(fill="x", pady=2)
            ctk.CTkLabel(item_frame, text=f"{d['cantidad']}x {d['producto_nombre']}", anchor="w").pack(side="left")
            ctk.CTkLabel(item_frame, text=f"{d['subtotal']:.2f} Bs.").pack(side="right")
            
        # Habilitar botón de anular sólo si la venta está activa
        if venta['estado'] == 'Activa':
            self.btn_anular.configure(state="normal")
        else:
            self.btn_anular.configure(state="disabled")

    def limpiar_detalle(self):
        self.venta_actual_seleccionada = None
        self.lbl_detalle_titulo.configure(text="Seleccione un Ticket")
        for widget in self.scroll_detalle.winfo_children():
            widget.destroy()
        self.btn_anular.configure(state="disabled")

    def procesar_anulacion(self):
        if not self.venta_actual_seleccionada:
            return
            
        id_venta = self.venta_actual_seleccionada['id_venta']
        
        if messagebox.askyesno("Anular Venta", f"¿Anular el ticket #{id_venta}? El stock será devuelto."):
            try:
                exito = anular_venta(id_venta)
                if exito:
                    messagebox.showinfo("Venta Anulada", "La venta fue anulada y el stock fue devuelto.")
                    self.limpiar_detalle()
                    self.cargar_ventas()
                else:
                    messagebox.showerror("Error", "La venta ya estaba anulada o no existe.")
            except Exception as e:
                messagebox.showerror("Error", f"Ocurrió un error al anular: {str(e)}")
