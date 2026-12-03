
from pathlib import Path
from tablero import Tablero

# Cargamos el fichero de configuración de activos desde la carpeta assets.
# La ruta es relativa al archivo main.py
config_path = Path(__file__).parent / "assets" / "config.json"
# Crear el objeto tablero también inicializará pyxel
board = Tablero(str(config_path))
