import customtkinter as ctk
from tkinter import messagebox
import datetime
from database import obtener_productos, registrar_venta
from ui.styles import FONT_TITLE, FONT_SUBTITLE, FONT_NORMAL, FONT_SMALL

class VentasPOSView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=6) # Lista de productos un poco más ancha
        self.grid_columnconfigure(1, weight=4) # Ticket
        
        self.lbl_titulo = ctk.CTkLabel(self, text="Punto de Venta (POS)", font=FONT_TITLE)
        self.lbl_titulo.grid(row=0, column=0, columnspan=2, padx=20, pady=10, sticky="w")

        # Estado del carrito
        # Elemento: { 'producto': obj_producto, 'cantidad': int, 'subtotal': float }
        self.carrito = []

        # --- Panel Izquierdo: Lista de Productos Disponibles ---
        self.frame_productos = ctk.CTkFrame(self, corner_radius=10)
        self.frame_productos.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.frame_productos.grid_rowconfigure(1, weight=1)
        self.frame_productos.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.frame_productos, text="Productos Disponibles", font=FONT_SUBTITLE).grid(row=0, column=0, pady=10)
        
        self.scroll_productos = ctk.CTkScrollableFrame(self.frame_productos, fg_color="transparent")
        self.scroll_productos.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # --- Panel Derecho: Ticket / Cuenta Actual ---
        self.frame_ticket = ctk.CTkFrame(self, corner_radius=10)
        self.frame_ticket.grid(row=1, column=1, padx=(0, 20), pady=10, sticky="nsew")
        self.frame_ticket.grid_rowconfigure(1, weight=1)
        self.frame_ticket.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.frame_ticket, text="Ticket de Venta", font=FONT_SUBTITLE).grid(row=0, column=0, pady=10)

        self.scroll_ticket = ctk.CTkScrollableFrame(self.frame_ticket, fg_color="transparent")
        self.scroll_ticket.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Totales y Pago
        self.frame_pago = ctk.CTkFrame(self.frame_ticket, fg_color="transparent")
        self.frame_pago.grid(row=2, column=0, sticky="ew", padx=10, pady=10)

        self.lbl_total = ctk.CTkLabel(self.frame_pago, text="Total: 0.00 Bs.", font=("Roboto", 24, "bold"), text_color="#1fcf54")
        self.lbl_total.pack(pady=10)

        self.metodo_pago_var = ctk.StringVar(value="Efectivo")
        self.radio_efectivo = ctk.CTkRadioButton(self.frame_pago, text="Efectivo", variable=self.metodo_pago_var, value="Efectivo")
        self.radio_efectivo.pack(side="left", padx=20)
        self.radio_qr = ctk.CTkRadioButton(self.frame_pago, text="QR / Transferencia", variable=self.metodo_pago_var, value="QR")
        self.radio_qr.pack(side="left", padx=20)

        self.btn_cobrar = ctk.CTkButton(self.frame_pago, text="CONFIRMAR VENTA", font=FONT_SUBTITLE, height=50, fg_color="#1fcf54", hover_color="#15a641", command=self.procesar_venta)
        self.btn_cobrar.pack(fill="x", pady=20)

    def on_mount(self):
        self.cargar_productos_disponibles()

    def cargar_productos_disponibles(self):
        for widget in self.scroll_productos.winfo_children():
            widget.destroy()

        productos = obtener_productos()
        
        # Grid para productos (2 columnas)
        self.scroll_productos.grid_columnconfigure((0, 1), weight=1)
        
        row = 0
        col = 0
        for p in productos:
            # Solo mostrar si hay stock
            if p['stock'] <= 0:
                continue

            card = ctk.CTkFrame(self.scroll_productos, corner_radius=8, cursor="hand2")
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
            # Hacer el contenido clickeable
            lbl_nom = ctk.CTkLabel(card, text=p['nombre'], font=FONT_NORMAL)
            lbl_nom.pack(pady=(10,0))
            lbl_precio = ctk.CTkLabel(card, text=f"{p['precio']:.2f} Bs.", font=FONT_SMALL)
            lbl_precio.pack()
            lbl_stock = ctk.CTkLabel(card, text=f"Stock: {p['stock']}", text_color="gray")
            lbl_stock.pack(pady=(0, 10))

            # Bind events (emulando un botón grande)
            for widget in [card, lbl_nom, lbl_precio, lbl_stock]:
                widget.bind("<Button-1>", lambda event, prod=p: self.agregar_al_carrito(prod))

            col += 1
            if col > 1:
                col = 0
                row += 1

    def agregar_al_carrito(self, producto):
        # Buscar si ya está en el carrito
        encontrado = None
        for item in self.carrito:
            if item['producto']['id'] == producto['id']:
                encontrado = item
                break
        
        if encontrado:
            # Validar stock máximo
            if encontrado['cantidad'] < producto['stock']:
                encontrado['cantidad'] += 1
                encontrado['subtotal'] = encontrado['cantidad'] * producto['precio']
            else:
                messagebox.showwarning("Stock Insuficiente", f"No hay más stock de {producto['nombre']}")
        else:
            self.carrito.append({
                'producto': producto,
                'cantidad': 1,
                'subtotal': producto['precio']
            })
        
        self.refrescar_ticket()

    def quitar_del_carrito(self, indice):
        # Disminuir cantidad o eliminar
        item = self.carrito[indice]
        if item['cantidad'] > 1:
            item['cantidad'] -= 1
            item['subtotal'] = item['cantidad'] * item['producto']['precio']
        else:
            self.carrito.pop(indice)
        
        self.refrescar_ticket()

    def refrescar_ticket(self):
        for widget in self.scroll_ticket.winfo_children():
            widget.destroy()

        total = 0.0
        for i, item in enumerate(self.carrito):
            row = ctk.CTkFrame(self.scroll_ticket, fg_color=("gray85", "gray25"))
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row, text=f"{item['cantidad']}x {item['producto']['nombre']}", anchor="w").pack(side="left", padx=10, pady=5)
            ctk.CTkLabel(row, text=f"{item['subtotal']:.2f}").pack(side="right", padx=10)
            
            btn_minus = ctk.CTkButton(row, text="-", width=30, height=24, fg_color="#e34d4d", command=lambda idx=i: self.quitar_del_carrito(idx))
            btn_minus.pack(side="right", padx=5)

            total += item['subtotal']

        self.lbl_total.configure(text=f"Total: {total:.2f} Bs.")

    def procesar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Advertencia", "El ticket está vacío.")
            return

        total = sum(item['subtotal'] for item in self.carrito)
        fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        metodo = self.metodo_pago_var.get()

        if messagebox.askyesno("Confirmar Venta", f"¿Cobrar {total:.2f} Bs. en {metodo}?"):
            # Preparar formato para DB
            productos_vendidos = []
            for item in self.carrito:
                productos_vendidos.append({
                    'id_producto': item['producto']['id'],
                    'cantidad': item['cantidad'],
                    'subtotal': item['subtotal']
                })
            
            try:
                registrar_venta(fecha_hora, total, metodo, productos_vendidos)
                messagebox.showinfo("Éxito", "Venta registrada correctamente.")
                self.carrito.clear()
                self.refrescar_ticket()
                self.cargar_productos_disponibles() # Actualiza los stocks en pantalla
            except Exception as e:
                messagebox.showerror("Error", f"Fallo al registrar la venta: {e}")
