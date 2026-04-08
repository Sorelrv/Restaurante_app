import customtkinter as ctk
from tkinter import messagebox
from database import obtener_productos, agregar_producto, actualizar_producto, eliminar_producto
from ui.styles import FONT_TITLE, FONT_SUBTITLE, FONT_NORMAL, FONT_SMALL

class InventarioView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        
        # Título
        self.lbl_titulo = ctk.CTkLabel(self, text="Inventario y Menú", font=FONT_TITLE)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=20, pady=10, sticky="w")

        # --- Panel Izquierdo: Formulario ---
        self.frame_form = ctk.CTkFrame(self, corner_radius=10)
        self.frame_form.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        ctk.CTkLabel(self.frame_form, text="Datos del Producto", font=FONT_SUBTITLE).pack(pady=15)

        self.id_actual = None # Para saber si estamos editando
        
        # Campos
        self.entry_nombre = ctk.CTkEntry(self.frame_form, placeholder_text="Nombre del Plato/Producto", width=250)
        self.entry_nombre.pack(pady=5)
        
        self.entry_cat = ctk.CTkEntry(self.frame_form, placeholder_text="Categoría (Ej: Bebidas, Platos)", width=250)
        self.entry_cat.pack(pady=5)

        self.entry_precio = ctk.CTkEntry(self.frame_form, placeholder_text="Precio de Venta (Bs.)", width=250)
        self.entry_precio.pack(pady=5)

        self.entry_stock = ctk.CTkEntry(self.frame_form, placeholder_text="Stock Actual", width=250)
        self.entry_stock.pack(pady=5)

        self.entry_stock_min = ctk.CTkEntry(self.frame_form, placeholder_text="Stock Mínimo (Alarma)", width=250)
        self.entry_stock_min.pack(pady=5)

        # Botones de Acción
        self.btn_guardar = ctk.CTkButton(self.frame_form, text="Guardar Producto", command=self.guardar_producto, fg_color="#1fcf54", hover_color="#15a641")
        self.btn_guardar.pack(pady=15)

        self.btn_limpiar = ctk.CTkButton(self.frame_form, text="Limpiar Formulario", command=self.limpiar_form, fg_color="#636363", hover_color="#4f4f4f")
        self.btn_limpiar.pack(pady=5)

        # --- Panel Derecho: Lista de Productos ---
        self.frame_lista = ctk.CTkFrame(self, corner_radius=10)
        self.frame_lista.grid(row=1, column=1, padx=(0, 20), pady=10, sticky="nsew")
        self.frame_lista.grid_rowconfigure(1, weight=1)
        self.frame_lista.grid_columnconfigure(0, weight=1)

        # Cabecera simulada
        cabecera = ctk.CTkFrame(self.frame_lista, height=30, fg_color=("gray85", "gray25"))
        cabecera.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        cabecera.grid_columnconfigure((0,1,2,3,4), weight=1)
        ctk.CTkLabel(cabecera, text="Nombre", font=FONT_SMALL).grid(row=0, column=0)
        ctk.CTkLabel(cabecera, text="Categ.", font=FONT_SMALL).grid(row=0, column=1)
        ctk.CTkLabel(cabecera, text="Precio", font=FONT_SMALL).grid(row=0, column=2)
        ctk.CTkLabel(cabecera, text="Stock", font=FONT_SMALL).grid(row=0, column=3)
        ctk.CTkLabel(cabecera, text="Acciones", font=FONT_SMALL).grid(row=0, column=4)

        self.scroll_lista = ctk.CTkScrollableFrame(self.frame_lista, fg_color="transparent")
        self.scroll_lista.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

    def on_mount(self):
        self.cargar_productos()

    def cargar_productos(self):
        # Limpiar lista
        for widget in self.scroll_lista.winfo_children():
            widget.destroy()

        productos = obtener_productos()
        for p in productos:
            row_frame = ctk.CTkFrame(self.scroll_lista, corner_radius=5)
            row_frame.pack(fill="x", pady=2, padx=5)
            row_frame.grid_columnconfigure((0,1,2,3,4), weight=1)

            lbl_nom = ctk.CTkLabel(row_frame, text=p['nombre'], font=FONT_NORMAL)
            lbl_nom.grid(row=0, column=0, sticky="w", padx=10, pady=5)

            ctk.CTkLabel(row_frame, text=p['categoria']).grid(row=0, column=1)
            ctk.CTkLabel(row_frame, text=f"{p['precio']:.2f} Bs.").grid(row=0, column=2)
            
            color_stock = "#e34d4d" if p['stock'] <= p['stock_minimo'] else ("gray10", "gray90")
            ctk.CTkLabel(row_frame, text=f"{p['stock']}", text_color=color_stock, font=("Roboto", 14, "bold")).grid(row=0, column=3)

            # Botones dentro de la fila
            acciones_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            acciones_frame.grid(row=0, column=4)

            # Wrapper for the command to avoid late binding issues in loops
            btn_edit = ctk.CTkButton(acciones_frame, text="✏️", width=30, height=30, fg_color="#3a7ebf", hover_color="#266199", command=lambda p=p: self.cargar_datos_form(p))
            btn_edit.pack(side="left", padx=2)

            btn_del = ctk.CTkButton(acciones_frame, text="🗑️", width=30, height=30, fg_color="#e34d4d", hover_color="#a83232", command=lambda id_p=p['id'], nom=p['nombre']: self.borrar_producto(id_p, nom))
            btn_del.pack(side="left", padx=2)

    def cargar_datos_form(self, p):
        self.limpiar_form()
        self.id_actual = p['id']
        self.entry_nombre.insert(0, p['nombre'])
        self.entry_cat.insert(0, p['categoria'])
        self.entry_precio.insert(0, str(p['precio']))
        self.entry_stock.insert(0, str(p['stock']))
        self.entry_stock_min.insert(0, str(p['stock_minimo']))
        self.btn_guardar.configure(text="Actualizar Producto", fg_color="#3a7ebf", hover_color="#266199")

    def limpiar_form(self):
        self.id_actual = None
        self.entry_nombre.delete(0, 'end')
        self.entry_cat.delete(0, 'end')
        self.entry_precio.delete(0, 'end')
        self.entry_stock.delete(0, 'end')
        self.entry_stock_min.delete(0, 'end')
        self.btn_guardar.configure(text="Guardar Producto", fg_color="#1fcf54", hover_color="#15a641")

    def guardar_producto(self):
        nombre = self.entry_nombre.get().strip()
        cat = self.entry_cat.get().strip()
        
        try:
            precio = float(self.entry_precio.get())
            stock = int(self.entry_stock.get())
            s_min = int(self.entry_stock_min.get())
        except ValueError:
            messagebox.showerror("Error", "Precio debe ser número; Stock debe ser entero.")
            return

        if not nombre or not cat:
            messagebox.showerror("Error", "El nombre y categoría no pueden estar vacíos.")
            return

        if self.id_actual:
            actualizar_producto(self.id_actual, nombre, cat, precio, stock, s_min)
        else:
            agregar_producto(nombre, cat, precio, stock, s_min)
            
        self.limpiar_form()
        self.cargar_productos()

    def borrar_producto(self, id_prod, nombre):
        if messagebox.askyesno("Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar '{nombre}'? Esta acción no se puede deshacer."):
            eliminar_producto(id_prod)
            self.cargar_productos()
