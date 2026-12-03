"""
Autor: Profesores de programación. PLG. UC3M
Desde: 2026-11-03
Versión: 1.1

Este es el archivo principal del proyecto. Creará un objeto Tablero, que en
su init inicializará el juego y lo ejecutará. Leerá los datos de un fichero.
"""

from pathlib import Path
from tablero import Tablero

# Cargamos el fichero de configuración de activos desde la carpeta assets.
# La ruta es relativa al archivo main.py
config_path = Path(__file__).parent / "assets" / "config.json"
# Crear el objeto tablero también inicializará pyxel
board = Tablero(str(config_path))