import customtkinter as ctk

# --- Fuentes Globales ---
FONT_TITLE = ("Roboto", 24, "bold")
FONT_SUBTITLE = ("Roboto", 18, "bold")
FONT_NORMAL = ("Roboto", 14)
FONT_SMALL = ("Roboto", 12)

# --- Configuración Base ---
def init_theme():
    """Inicializa la configuración base de CustomTkinter."""
    ctk.set_appearance_mode("Dark")  # Inicial por defecto Dark
    ctk.set_default_color_theme("blue")  # Tema de acento por defecto (azul, verde o darjk-blue)

def toggle_theme():
    """Intercambia entre Light y Dark Mode."""
    current_mode = ctk.get_appearance_mode()
    if current_mode == "Dark":
        ctk.set_appearance_mode("Light")
    else:
        ctk.set_appearance_mode("Dark")
