@echo off
echo ==================================================
echo   COMPILADOR DE RESTOADMIN A EJECUTABLE (.exe)
echo ==================================================
echo.
echo Paso 1: Instalando PyInstaller (si no existe)...
pip install pyinstaller

echo.
echo Paso 2: Compilando la aplicacion...
cd ..
pyinstaller --noconfirm --windowed --name "RestoAdmin" --add-data "ui;ui" main.py

echo.
echo ==================================================
echo ¡COMPILACION FINALIZADA!
echo El ejecutable (RestoAdmin.exe) se encuentra en la carpeta "dist"
echo ==================================================
pause
