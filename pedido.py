"""
Autor: Alumnos UC3M
Desde: 2026-11-30
Versión: 1.1

Clase Pedido para representar una comanda activa con su receta, ingredientes
y tiempo restante.
"""

from receta import RECETAS


class Pedido:
    """Representa un pedido de cliente en el tablero de comandas."""

    def __init__(self, receta_nombre: str):
        if receta_nombre not in RECETAS:
            raise ValueError(f"Receta desconocida: {receta_nombre}")
        self.__receta = receta_nombre
        self.__tiempo_restante = RECETAS[receta_nombre]["tiempo"]
        self.__puntos = RECETAS[receta_nombre]["puntos"]
        self.__penalizacion = RECETAS[receta_nombre]["penalizacion"]
        self.__ingredientes = [ing[0] for ing in RECETAS[receta_nombre]["ingredientes"]]

    @property
    def receta(self) -> str:
        return self.__receta

    @property
    def ingredientes(self) -> list:
        return self.__ingredientes

    @property
    def tiempo_restante(self) -> int:
        return self.__tiempo_restante

    @property
    def puntos(self) -> int:
        return self.__puntos

    @property
    def penalizacion(self) -> int:
        return self.__penalizacion

    def actualizar_segundo(self) -> bool:
        """Descuenta un segundo del pedido. Devuelve True si ha caducado."""
        if self.__tiempo_restante > 0:
            self.__tiempo_restante -= 1
        return self.__tiempo_restante <= 0

    def __str__(self) -> str:
        return f"{self.__receta} ({self.__tiempo_restante}s)"

    def __repr__(self) -> str:
        return self.__str__()