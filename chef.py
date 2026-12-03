"""
Autor: Angel Garcia Olaya. PLG. UC3M
Desde: 2026-10-21
Versión: 1.6

Gestión del plato en mano, dirección y bloqueo temporal del chef mientras
realiza acciones como cortar o lavar.
"""


class Chef:
    """Representa a uno de los chefs en su zona de la cocina."""

    def __init__(self, x: int, y: int, pos: str):
        """Inicializa el chef en (x, y) y su zona ('arriba' o 'abajo')."""
        self.x = x
        self.y = y
        self.__plato = None
        self.actuando = False
        self.bloqueo_frames = 0
        POSITIONS = ("arriba", "abajo")
        if not isinstance(pos, str):
            raise TypeError("La posición del Chef debe ser un str")
        elif pos.lower() not in POSITIONS:
            raise ValueError("Las posiciones válidas son " + str(POSITIONS))
        else:
            self.__POSITION = pos.lower()
        self.direccion = "abajo"

    @property
    def posicion(self) -> str:
        """Devuelve la zona asignada al chef ('arriba' o 'abajo')."""
        return self.__POSITION

    @property
    def x(self) -> int:
        return self.__x

    @property
    def y(self) -> int:
        return self.__y

    @property
    def plato(self):
        """Devuelve el objeto Plato que lleva el chef o None si tiene las manos vacías."""
        return self.__plato

    @plato.setter
    def plato(self, nuevo_plato):
        self.__plato = nuevo_plato

    @property
    def tiene_plato(self) -> bool:
        """Indica si el chef lleva un plato en la mano."""
        return self.__plato is not None

    @property
    def esta_bloqueado(self) -> bool:
        """Indica si el chef está bloqueado realizando una acción con tiempo."""
        return self.bloqueo_frames > 0

    def bloquear(self, frames: int):
        """Bloquea el movimiento y acciones del chef durante los fotogramas indicados."""
        self.bloqueo_frames = max(0, int(frames))
        self.actuando = self.bloqueo_frames > 0

    def actualizar_estado(self):
        """Descuenta el tiempo de bloqueo en cada fotograma."""
        if self.bloqueo_frames > 0:
            self.bloqueo_frames -= 1
            if self.bloqueo_frames == 0:
                self.actuando = False

    @property
    def imagen(self) -> tuple:
        """Sprite del chef según zona, si lleva plato y dirección."""
        SPRITES_CHEF = {
            "arriba": {
                False: {
                    "abajo":     (0, 0, 16, 16, 16, 3),
                    "arriba":    (0, 48, 16, 16, 16, 3),
                    "izquierda": (0, 32, 16, 16, 16, 3),
                    "derecha":   (0, 16, 16, 16, 16, 3),
                },
                True: {
                    "abajo":     (0, 64, 16, 16, 16, 3),
                    "arriba":    (0, 112, 16, 16, 16, 3),
                    "izquierda": (0, 96, 16, 16, 16, 3),
                    "derecha":   (0, 80, 16, 16, 16, 3),
                },
            },
            "abajo": {
                False: {
                    "abajo":     (0, 0,  0, 16, 16, 3),
                    "arriba":    (0, 48, 0, 16, 16, 3),
                    "izquierda": (0, 32, 0, 16, 16, 3),
                    "derecha":   (0, 16, 0, 16, 16, 3),
                },
                True: {
                    "abajo":     (0, 64, 0, 16, 16, 3),
                    "arriba":    (0, 112, 0, 16, 16, 3),
                    "izquierda": (0, 96, 0, 16, 16, 3),
                    "derecha":   (0, 80, 0, 16, 16, 3),
                },
            },
        }
        return SPRITES_CHEF[self.__POSITION][self.tiene_plato][self.direccion]

    @x.setter
    def x(self, x: int):
        if not isinstance(x, int):
            raise TypeError("La posición x debe ser un int")
        elif x < 0:
            raise ValueError("La x no puede ser negativa")
        else:
            self.__x = x

    @y.setter
    def y(self, y: int):
        if not isinstance(y, int):
            raise TypeError("La posición y debe ser un int")
        elif y < 0:
            raise ValueError("La y no puede ser negativa")
        else:
            self.__y = y

    def casilla_frente(self, tam_casilla: int = 16) -> tuple:
        """Devuelve la casilla (x, y) en píxeles justo delante del chef."""
        cx = ((self.x + tam_casilla // 2) // tam_casilla) * tam_casilla
        cy = ((self.y + tam_casilla // 2) // tam_casilla) * tam_casilla
        if self.direccion == "izquierda":
            cx -= tam_casilla
        elif self.direccion == "derecha":
            cx += tam_casilla
        elif self.direccion == "arriba":
            cy -= tam_casilla
        elif self.direccion == "abajo":
            cy += tam_casilla
        return (cx, cy)

    def mover(self, direccion: str, board):
        """Mueve al chef si no está bloqueado y el destino es transitable."""
        if self.esta_bloqueado:
            return

        DIRECCIONES = ("izquierda", "derecha", "arriba", "abajo")
        board_x_size = board.width
        board_y_size = board.height
        if not isinstance(direccion, str):
            raise TypeError("La dirección debe ser un string")
        elif direccion.lower() not in DIRECCIONES:
            raise ValueError("La dirección debe estar en " + str(DIRECCIONES))

        direccion = direccion.lower()
        self.direccion = direccion
        nuevo_x = self.x
        nuevo_y = self.y

        if direccion == "derecha" and self.x + self.imagen[3] < board_x_size:
            nuevo_x += 1
        elif direccion == "izquierda" and self.x > 0:
            nuevo_x -= 1
        elif direccion == "arriba" and self.y > 0:
            nuevo_y -= 1
        elif direccion == "abajo" and self.y + self.imagen[4] < board_y_size:
            nuevo_y += 1

        w = self.imagen[3] - 1
        h = self.imagen[4] - 1
        if (board.es_transitable(nuevo_x, nuevo_y, self.__POSITION)
                and board.es_transitable(nuevo_x + w, nuevo_y, self.__POSITION)
                and board.es_transitable(nuevo_x, nuevo_y + h, self.__POSITION)
                and board.es_transitable(nuevo_x + w, nuevo_y + h, self.__POSITION)):
            self.x = nuevo_x
            self.y = nuevo_y

    def actuar(self):
        """Activa el indicador visual de acción."""
        self.actuando = True

    def __str__(self):
        return (
            f"Chef: posición: ({self.x}, {self.y}), "
            f"posición sprite: {self.__POSITION}, "
            f"tiene plato: {self.tiene_plato}, actua: {self.actuando}"
        )

    def __repr__(self):
        return self.__str__()