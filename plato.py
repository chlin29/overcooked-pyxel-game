"""
Autor: Alumnos UC3M
Desde: 2026-11-30
Versión: 2.6

Clase Plato: admite estado limpio o sucio, hasta 5 ingredientes distintos
(sin repetir el mismo ingrediente) y recetas terminadas, dibujando
siempre el plato base debajo con colkey=3.
"""

import pyxel
from ingrediente import Ingrediente


class Plato:
    """Representa un plato que puede estar vacío, sucio, contener hasta
    5 ingredientes distintos o una receta terminada."""

    COLOR_TRANSPARENTE = 3
    MAX_INGREDIENTES = 5

    SPRITES_PLATO = {
        "vacio": (0, 0, 176, 16, 16),
        "sucio": (0, 16, 176, 16, 16),
        "Gazpacho": (0, 32, 96, 16, 16),
        "Tortilla de patatas": (0, 16, 96, 16, 16),
        "Huevos rotos con chorizo": (0, 0, 96, 16, 16),
        "Malo": (0, 48, 96, 16, 16),
    }

    POSICIONES_POR_CANTIDAD = {
        1: [(0, 0)],
        2: [(-2, -1), (2, 1)],
        3: [(-3, 1), (3, 1), (0, -2)],
        4: [(-3, -2), (3, -2), (-3, 2), (3, 2)],
        5: [(-3, -2), (3, -2), (-3, 2), (3, 2), (0, 0)],
    }

    def __init__(self):
        """Inicializa un plato vacío y limpio."""
        self.__ingredientes = []
        self.__plato_terminado = None
        self.__sucio = False

    @property
    def ingredientes(self) -> list:
        """Devuelve la lista de ingredientes actuales del plato."""
        return self.__ingredientes

    @property
    def plato_terminado(self):
        """Devuelve el nombre de la preparación/receta si el plato está lleno."""
        return self.__plato_terminado

    @plato_terminado.setter
    def plato_terminado(self, valor):
        self.__plato_terminado = valor

    @property
    def sucio(self) -> bool:
        """Indica si el plato está sucio."""
        return self.__sucio

    @sucio.setter
    def sucio(self, valor: bool):
        self.__sucio = bool(valor)
        if self.__sucio:
            self.__ingredientes.clear()
            self.__plato_terminado = None

    def lavar(self):
        """Lava el plato dejándolo limpio y vacío."""
        self.__sucio = False
        self.__ingredientes.clear()
        self.__plato_terminado = None

    @property
    def esta_vacio(self) -> bool:
        """Indica si el plato está limpio y sin ingredientes ni preparación terminada."""
        return (
            not self.__sucio
            and len(self.__ingredientes) == 0
            and self.__plato_terminado is None
        )

    @property
    def esta_lleno(self) -> bool:
        """Indica si el plato tiene algún contenido."""
        return len(self.__ingredientes) > 0 or self.__plato_terminado is not None

    @property
    def imagen(self) -> tuple:
        """Devuelve el sprite base del plato."""
        if self.__sucio:
            return self.SPRITES_PLATO["sucio"]
        if self.__plato_terminado in self.SPRITES_PLATO:
            return self.SPRITES_PLATO[self.__plato_terminado]
        return self.SPRITES_PLATO["vacio"]

    def tiene_ingrediente(self, nombre: str) -> bool:
        """Comprueba si el plato ya contiene un ingrediente con ese nombre."""
        return any(ing.nombre == nombre for ing in self.__ingredientes)

    def agregar_ingrediente(self, ingrediente: Ingrediente) -> bool:
        """Añade una copia del ingrediente al plato si está limpio, no terminado
        y no contiene ya ese mismo ingrediente."""
        if (
            self.__sucio
            or self.__plato_terminado is not None
            or len(self.__ingredientes) >= self.MAX_INGREDIENTES
            or self.tiene_ingrediente(ingrediente.nombre)
        ):
            return False
        nuevo = Ingrediente(ingrediente.nombre, ingrediente.x, ingrediente.y)
        nuevo.cortado = ingrediente.cortado
        self.__ingredientes.append(nuevo)
        return True

    def vaciar(self):
        """Vacía el contenido y el estado terminado del plato."""
        self.__ingredientes.clear()
        self.__plato_terminado = None

    def transferir_a(self, otro_plato: "Plato") -> bool:
        """Combina los ingredientes de este plato dentro de otro_plato
        si no hay ingredientes repetidos entre ambos."""
        if (
            self.__sucio
            or otro_plato.sucio
            or self.__plato_terminado is not None
            or otro_plato.plato_terminado is not None
        ):
            return False
        if len(self.__ingredientes) == 0:
            return False
        if len(self.__ingredientes) + len(otro_plato.ingredientes) > self.MAX_INGREDIENTES:
            return False
        if any(otro_plato.tiene_ingrediente(ing.nombre) for ing in self.__ingredientes):
            return False
        for ing in self.__ingredientes:
            otro_plato.agregar_ingrediente(ing)
        self.vaciar()
        return True

    def draw(self, x: int, y: int):
        """Dibuja el plato (limpio o sucio) y superpone su contenido encima."""
        if self.__sucio:
            pyxel.blt(x, y, *self.SPRITES_PLATO["sucio"], colkey=self.COLOR_TRANSPARENTE)
            return

        pyxel.blt(x, y, *self.SPRITES_PLATO["vacio"], colkey=self.COLOR_TRANSPARENTE)

        if self.__plato_terminado is not None:
            sprite_contenido = self.SPRITES_PLATO.get(
                self.__plato_terminado, self.SPRITES_PLATO["Malo"]
            )
            pyxel.blt(x, y, *sprite_contenido, colkey=self.COLOR_TRANSPARENTE)
        elif len(self.__ingredientes) > 0:
            offsets = self.POSICIONES_POR_CANTIDAD[len(self.__ingredientes)]
            for idx, ing in enumerate(self.__ingredientes):
                ox, oy = offsets[idx]
                pyxel.blt(x + ox, y + oy, *ing.imagen, colkey=self.COLOR_TRANSPARENTE)

    def draw_en_mano(self, chef_x: int, chef_y: int):
        """Dibuja el plato en manos del chef y superpone su contenido encima."""
        self.draw(chef_x, chef_y + 5)

    def __str__(self) -> str:
        if self.__sucio:
            return "Plato (sucio)"
        if self.__plato_terminado:
            return f"Plato ({self.__plato_terminado})"
        nombres = [i.nombre for i in self.__ingredientes]
        return f"Plato ({len(nombres)} ing: {nombres})"

    def __repr__(self) -> str:
        return self.__str__()