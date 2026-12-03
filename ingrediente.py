"""
Autor: Angel Garcia Olaya. PLG. UC3M
Desde: 2026-10-21
Versión: 1.3

Diferencia el sprite del cajón en la cocina del sprite del ingrediente
suelto (entero y cortado). Los huevos no se pueden cortar.
"""


class Ingrediente:
    """Representa un cajón o un ingrediente con estado entero o cortado."""

    def __init__(self, nombre: str, x: int, y: int):
        self.nombre = nombre
        self.x = x
        self.y = y
        self.cortado = False

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, value: str):
        NAMES = ('chorizo', 'patata', 'cebolla', 'tomate', 'huevos', 'huevo')
        if not isinstance(value, str):
            raise TypeError("El nombre del ingrediente debe ser un str")
        elif value.lower() not in NAMES:
            raise ValueError("Los nombres válidos son " + str(NAMES))
        else:
            self.__nombre = "huevos" if value.lower() == "huevo" else value.lower()

    @property
    def x(self) -> int:
        return self.__x

    @x.setter
    def x(self, value: int):
        if not isinstance(value, int):
            raise TypeError("La coordenada x debe ser un entero")
        elif value < 0:
            raise ValueError("La coordenada x debe ser un entero positivo")
        else:
            self.__x = value

    @property
    def y(self) -> int:
        return self.__y

    @y.setter
    def y(self, value: int):
        if not isinstance(value, int):
            raise TypeError("La coordenada y debe ser un entero")
        elif value < 0:
            raise ValueError("La coordenada y debe ser un entero positivo")
        else:
            self.__y = value

    @property
    def imagen_cajon(self) -> tuple:
        """Sprite del cajón fijo en la cocina."""
        IMAGES_DRAWER = {
            "cebolla": (0, 0,  32, 16, 16),
            "tomate":  (0, 16, 32, 16, 16),
            "chorizo": (0, 32, 32, 16, 16),
            "patata":  (0, 48, 32, 16, 16),
            "huevos":  (0, 64, 32, 16, 16),
        }
        return IMAGES_DRAWER[self.nombre]

    @property
    def imagen(self) -> tuple:
        """Sprite del ingrediente suelto (entero o cortado)."""
        IMAGES_RAW = {
            "cebolla": (0, 0, 48, 16, 16),
            "tomate":  (0, 16, 48, 16, 16),
            "chorizo": (0, 32, 48, 16, 16),
            "patata":  (0, 48, 48, 16, 16),
            "huevos":  (0, 64, 48, 16, 16),
        }
        IMAGES_CUT = {
            "cebolla": (0, 0,  64, 16, 16),
            "tomate":  (0, 16, 64, 16, 16),
            "chorizo": (0, 32, 64, 16, 16),
            "patata":  (0, 48, 64, 16, 16),
        }
        if self.cortado and self.nombre in IMAGES_CUT:
            return IMAGES_CUT[self.nombre]
        return IMAGES_RAW[self.nombre]

    def cortar(self):
        """Marca el ingrediente como cortado (los huevos no se cortan)."""
        if self.nombre != "huevos":
            self.cortado = True

    def __str__(self):
        return f"Ingrediente: {self.nombre}, posición: ({self.x}, {self.y})"

    def __repr__(self):
        return self.__str__()