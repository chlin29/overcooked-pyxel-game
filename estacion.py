"""
Autor: Alumnos UC3M
Desde: 2026-12-01
Versión: 2.3

Clase Estacion para gestionar las estaciones interactivas de la cocina:
- Tablas de cortar con tiempo de corte que bloquea al chef.
- Batidora y sartén con tiempo de cocción/batido sin bloquear al chef.
- Pila dinámica de platos limitados.
"""

import pyxel
from plato import Plato
from receta import FPS, TIEMPO_CORTE, TIEMPO_COCCION, RECETAS


class Estacion:
    """Representa una estación fija de cocina con tiempos de procesado
    o una pila dinámica de platos limpios."""

    COLOR_TRANSPARENTE = 3
    MAX_PLATOS_PILA = 4

    SPRITES_ESTACION = {
        "tabla_arriba": (0, 32, 160, 16, 16),
        "tabla_abajo":  (0, 32, 144, 16, 16),
        "batidora":     (0, 0,  112, 16, 16),
        "sarten":       (0, 0,  128, 16, 16),
        "platos":       (0, 0,  144, 16, 16),
    }

    SPRITES_CONTENIDO_ESTACION = {
        "batidora": {
            "Gazpacho": (0, 16, 112, 16, 16),
            "Malo":     (0, 32, 112, 16, 16),
        },
        "sarten": {
            "Tortilla de patatas":      (0, 16, 128, 16, 16),
            "Huevos rotos con chorizo": (0, 32, 128, 16, 16),
            "Malo":                     (0, 48, 128, 16, 16),
        },
    }

    def __init__(self, x: int, y: int, tipo: str):
        """Inicializa una estación en la posición (x, y) de tipo dado."""
        self.x = x
        self.y = y
        self.tipo = tipo
        self.__contenido = self.MAX_PLATOS_PILA if tipo == "platos" else None
        self.__frames_restantes = 0
        self.__frames_totales = 0
        self.__resultado_pendiente = None

    @property
    def x(self) -> int:
        return self.__x

    @x.setter
    def x(self, value: int):
        if not isinstance(value, int) or value < 0:
            raise ValueError("La coordenada x debe ser un entero no negativo")
        self.__x = value

    @property
    def y(self) -> int:
        return self.__y

    @y.setter
    def y(self, value: int):
        if not isinstance(value, int) or value < 0:
            raise ValueError("La coordenada y debe ser un entero no negativo")
        self.__y = value

    @property
    def tipo(self) -> str:
        return self.__tipo

    @tipo.setter
    def tipo(self, value: str):
        if value not in self.SPRITES_ESTACION:
            raise ValueError(f"Tipo de estación no válido: {value}")
        self.__tipo = value

    @property
    def contenido(self):
        return self.__contenido

    @contenido.setter
    def contenido(self, valor):
        self.__contenido = valor

    @property
    def frames_restantes(self) -> int:
        return self.__frames_restantes

    @property
    def frames_totales(self) -> int:
        return self.__frames_totales

    @property
    def esta_procesando(self) -> bool:
        """Indica si la estación está actualmente cortando, batiendo o cocinando."""
        return self.__frames_restantes > 0

    @property
    def esta_vacia(self) -> bool:
        if self.__tipo == "platos":
            return (self.__contenido or 0) <= 0
        return self.__contenido is None and not self.esta_procesando

    @property
    def esta_lista_para_recoger(self) -> bool:
        """Indica si el alimento ya terminó de cortarse o cocinarse."""
        return self.__contenido is not None and not self.esta_procesando

    @property
    def imagen(self) -> tuple:
        return self.SPRITES_ESTACION[self.__tipo]

    def limpiar_estado(self):
        """Reinicia la estación al comenzar o reiniciar un nivel."""
        if self.__tipo == "platos":
            self.__contenido = self.MAX_PLATOS_PILA
        else:
            self.__contenido = None
        self.__frames_restantes = 0
        self.__frames_totales = 0
        self.__resultado_pendiente = None

    def coger_plato_de_pila(self):
        """Extrae un plato limpio de la pila si queda al menos uno."""
        if self.__tipo != "platos" or self.esta_vacia:
            return None
        self.__contenido -= 1
        return Plato()

    def devolver_plato_a_pila(self) -> bool:
        """Devuelve un plato limpio vacío a la pila si no está llena."""
        if self.__tipo != "platos":
            return False
        actual = self.__contenido or 0
        if actual >= self.MAX_PLATOS_PILA:
            return False
        self.__contenido = actual + 1
        return True

    def depositar_ingredientes(self, ingredientes: list) -> int:
        """Inicia el procesado (corte o cocción) y devuelve los frames de bloqueo
        para el chef (0 si no bloquea o si no se pudo depositar)."""
        if not self.esta_vacia or len(ingredientes) == 0:
            return 0

        if self.__tipo in ("tabla_arriba", "tabla_abajo"):
            cortables = [ing for ing in ingredientes if ing.nombre != "huevos" and not ing.cortado]
            if len(cortables) == 0:
                return 0
            self.__contenido = list(ingredientes)
            self.__frames_totales = TIEMPO_CORTE * FPS
            self.__frames_restantes = self.__frames_totales
            self.__resultado_pendiente = "cortar"
            return self.__frames_totales

        if self.__tipo in ("batidora", "sarten"):
            firma_actual = sorted((ing.nombre, ing.cortado) for ing in ingredientes)
            resultado = "Malo"
            for nombre_receta, datos in RECETAS.items():
                if datos["aparato"] == self.__tipo:
                    if firma_actual == sorted(datos["ingredientes"]):
                        resultado = nombre_receta
                        break
            self.__contenido = list(ingredientes)
            self.__frames_totales = TIEMPO_COCCION * FPS
            self.__frames_restantes = self.__frames_totales
            self.__resultado_pendiente = resultado
            return 0

        return 0

    def actualizar(self) -> str:
        """Actualiza el temporizador de la estación en cada fotograma.
        Devuelve 'corte_listo' o 'coccion_lista' en el instante en que termina."""
        if self.__frames_restantes <= 0:
            return ""

        self.__frames_restantes -= 1
        if self.__frames_restantes == 0:
            if self.__resultado_pendiente == "cortar":
                if isinstance(self.__contenido, list):
                    for ing in self.__contenido:
                        ing.cortar()
                self.__resultado_pendiente = None
                return "corte_listo"
            elif self.__resultado_pendiente is not None:
                self.__contenido = self.__resultado_pendiente
                self.__resultado_pendiente = None
                return "coccion_lista"
        return ""

    def sacar_a_plato(self, plato: Plato) -> bool:
        """Saca el contenido ya terminado al plato limpio y vacío del chef."""
        if not self.esta_lista_para_recoger or not plato.esta_vacio:
            return False

        if isinstance(self.__contenido, list):
            for ing in self.__contenido:
                plato.agregar_ingrediente(ing)
            self.__contenido = None
            return True

        if isinstance(self.__contenido, str):
            plato.plato_terminado = self.__contenido
            self.__contenido = None
            return True

        return False

    def draw(self):
        """Dibuja la estación, su contenido y la barra de progreso si está procesando."""
        if self.__tipo == "platos":
            pyxel.blt(self.x, self.y, *self.imagen, colkey=self.COLOR_TRANSPARENTE)
            cantidad = self.__contenido or 0
            for idx in range(cantidad):
                pyxel.blt(
                    self.x,
                    self.y - idx * 2,
                    *Plato.SPRITES_PLATO["vacio"],
                    colkey=self.COLOR_TRANSPARENTE,
                )
            return

        pyxel.blt(self.x, self.y, *self.imagen, colkey=self.COLOR_TRANSPARENTE)

        if isinstance(self.__contenido, list) and len(self.__contenido) > 0:
            offsets = Plato.POSICIONES_POR_CANTIDAD[len(self.__contenido)]
            for idx, ing in enumerate(self.__contenido):
                ox, oy = offsets[idx]
                pyxel.blt(self.x + ox, self.y + oy, *ing.imagen, colkey=self.COLOR_TRANSPARENTE)
        elif isinstance(self.__contenido, str):
            sprites_aparato = self.SPRITES_CONTENIDO_ESTACION.get(self.__tipo, {})
            sprite_contenido = sprites_aparato.get(
                self.__contenido,
                Plato.SPRITES_PLATO.get(self.__contenido, Plato.SPRITES_PLATO["Malo"]),
            )
            pyxel.blt(self.x, self.y, *sprite_contenido, colkey=self.COLOR_TRANSPARENTE)

        if self.esta_procesando and self.__frames_totales > 0:
            progreso = 1.0 - (self.__frames_restantes / self.__frames_totales)
            ancho = int(14 * progreso)
            pyxel.rect(self.x + 1, self.y - 3, 14, 2, 0)
            pyxel.rect(self.x + 1, self.y - 3, ancho, 2, 11)