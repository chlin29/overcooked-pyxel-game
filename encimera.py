"""
Autor: Alumnos UC3M
Desde: 2026-12-01
Versión: 1.6

Clase Encimera para gestionar las superficies fijas de la cocina:
- Cada encimera libre o superficie de paso contiene como máximo un plato.
- El mostrador de retorno recibe los platos sucios tras servir un pedido.
"""

import pyxel
from plato import Plato


class Encimera:
    """Representa una casilla fija de la cocina (encimera libre, pared,
    superficie de paso, cubo de basura, fregadero, entrega o retorno)."""

    COLOR_TRANSPARENTE = 3

    def __init__(self, x: int, y: int, tipo: str):
        self.x = x
        self.y = y
        self.tipo = tipo
        self.__contenido = [] if self.tipo == "retorno" else None

    @property
    def x(self) -> int:
        return self.__x

    @property
    def y(self) -> int:
        return self.__y

    @property
    def tipo(self) -> str:
        return self.__tipo

    @property
    def contenido(self):
        return self.__contenido

    @contenido.setter
    def contenido(self, valor):
        self.__contenido = valor

    @property
    def imagen(self) -> tuple:
        # Ajusta la coordenada de "retorno" si tienes un sprite específico en tu .pyxres
        SPRITES_ENCIMERA = {
            "encimera abajo":  (0, 0,  144, 16, 16),
            "encimera arriba": (0, 0,  160, 16, 16),
            "pared":           (0, 32, 224, 16, 16),
            "paso":            (0, 48, 224, 16, 16),
            "basura":          (0, 16, 224, 16, 16),
            "entrega":         (0, 64, 224, 16, 16),
            "fregadero":       (0, 0,  224, 16, 16),
            "retorno":         (0, 0,  144, 16, 16),
        }
        return SPRITES_ENCIMERA[self.tipo]

    @x.setter
    def x(self, value: int):
        if not isinstance(value, int):
            raise TypeError("La coordenada x debe ser un entero")
        elif value < 0:
            raise ValueError("La coordenada x debe ser un entero positivo")
        self.__x = value

    @y.setter
    def y(self, value: int):
        if not isinstance(value, int):
            raise TypeError("La coordenada y debe ser un entero")
        elif value < 0:
            raise ValueError("La coordenada y debe ser un entero positivo")
        self.__y = value

    @tipo.setter
    def tipo(self, value: str):
        TIPOS = (
            "encimera arriba",
            "encimera abajo",
            "pared",
            "paso",
            "basura",
            "entrega",
            "fregadero",
            "retorno",
        )
        if not isinstance(value, str):
            raise TypeError("El tipo de encimera debe ser un str")
        elif value.lower() not in TIPOS:
            raise ValueError("Los tipos válidos son " + str(TIPOS))
        self.__tipo = value.lower()

    def draw(self):
        """Dibuja el sprite de la encimera y su plato (o pila de retorno)."""
        pyxel.blt(self.x, self.y, *self.imagen, colkey=self.COLOR_TRANSPARENTE)

        if isinstance(self.__contenido, list):
            for idx, plato in enumerate(self.__contenido):
                plato.draw(self.x, self.y - idx * 2)
        elif isinstance(self.__contenido, Plato):
            self.__contenido.draw(self.x, self.y)