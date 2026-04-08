import os
from database import init_db
from ui.app import RestoAdminApp

def main():
    # 1. Asegurar persistencia e inicializar base de datos
    print("Inicializando base de datos local...")
    init_db()

    # 2. Levantar la aplicación con sus UI animadas
    print("Iniciando aplicación GUI RestoAdmin...")
    app = RestoAdminApp()
    app.mainloop()

if __name__ == "__main__":
    main()
