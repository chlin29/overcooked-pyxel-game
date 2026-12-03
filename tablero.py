"""
Autor: Profesores de programación. PLG. UC3M
Desde: 2026-10-21
Versión: 3.5

Tablero principal completo de Service Rush ajustado a todos los requisitos del proyecto:
- Incluye y garantiza la casilla de retorno en (128, 160) para el ciclo de platos.
- Cumple estrictamente las reglas de zonas, platos únicos por encimera, recetas, tiempos
  y encapsulación mediante atributos privados y propiedades.
- Implementa todos los extras del Sprint 5: efectos de sonido, pantalla de inicio,
  fin de nivel con estrellas (1 a 3, nunca 0), ciclo completo de platos limitados
  (entrega -> retorno -> fregadero Chef 2) y tiempos de corte (bloqueante) y cocción.
"""

import json
import random
import pyxel

from chef import Chef
from ingrediente import Ingrediente
from encimera import Encimera
from estacion import Estacion
from plato import Plato
from pedido import Pedido
from receta import (
    FPS,
    DURACION_SERVICIO,
    MAX_FALLOS,
    MAX_PEDIDOS_ESPERA,
    RETRASO_PRIMER_PEDIDO,
    TIEMPO_LAVADO,
    TIEMPO_RETORNO_PLATO,
    RECETAS,
)

TAM_CASILLA = 16
COLOR_TRANSPARENTE = 3
POSICION_RETORNO = (128, 160)

SPRITES_COCINA = {
    "suelo_arriba": (0, 16, 160, 16, 16),
    "suelo_abajo":  (0, 16, 144, 16, 16),
}

SPRITES_INGREDIENTES_ICONO = {
    "cebolla": (0, 0,  48, 16, 16),
    "tomate":  (0, 16, 48, 16, 16),
    "chorizo": (0, 32, 48, 16, 16),
    "patata":  (0, 48, 48, 16, 16),
    "huevos":  (0, 64, 48, 16, 16),
}

SPRITES_PEDIDOS_ICONO = {
    "Gazpacho":                 (0, 32, 80, 16, 16),
    "Tortilla de patatas":      (0, 16, 80, 16, 16),
    "Huevos rotos con chorizo": (0, 0,  80, 16, 16),
}

# Ajusta (u, v) a las coordenadas donde dibujaste tus dos estrellas en sprites_jzlc.pyxres
SPRITES_ESTRELLAS = {
    "pintada": (0, 0,  240, 16, 16),
    "oscura":  (0, 16, 240, 16, 16),
}


class Tablero:
    """Gestiona el escenario de la cocina, los chefs, los pedidos y el estado del juego."""

    def __init__(self, archivo: str):
        """Inicializa el tablero y arranca el bucle de Pyxel."""
        with open(archivo, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.width = data["board_size"][0]
        self.height = data["board_size"][1]

        chefs_data = data.get("chefs", [])
        self.__pos_inicial_chef1 = tuple(chefs_data[0]["position"])
        self.__pos_inicial_chef2 = tuple(chefs_data[1]["position"])
        self.__chef1 = Chef(*self.__pos_inicial_chef1, chefs_data[0]["name"])
        self.__chef2 = Chef(*self.__pos_inicial_chef2, chefs_data[1]["name"])

        self.__ingredientes = [
            Ingrediente(item["name"], item["position"][0], item["position"][1])
            for item in data.get("drawers", [])
        ]

        self.__encimeras = []
        tiene_retorno = False
        for item in data.get("encimeras", []):
            ex, ey = item["position"][0], item["position"][1]
            tipo_enc = item["name"]
            if (ex, ey) == POSICION_RETORNO:
                tipo_enc = "retorno"
            if tipo_enc.lower() == "retorno":
                tiene_retorno = True
            self.__encimeras.append(Encimera(ex, ey, tipo_enc))

        if not tiene_retorno:
            self.__encimeras.append(Encimera(POSICION_RETORNO[0], POSICION_RETORNO[1], "retorno"))

        self.__estaciones = [
            Estacion(item["position"][0], item["position"][1], item["name"])
            for item in data.get("estaciones", [])
        ]
        self.__suelos = data.get("suelos", [])

        self.__puntuacion = 0
        self.__puntos_nivel = 0
        self.__fallos = 0
        self.__nivel = 1
        self.__temporizador = DURACION_SERVICIO
        self.__pantalla_inicio = True
        self.__game_over = False
        self.__servicio_terminado = False
        self.__pedidos_activos = []
        self.__pedidos_por_generar = 0
        self.__intervalo_generacion = 1
        self.__segundos_transcurridos = 0
        self.__platos_en_retorno = []
        self.__lavado_frames = 0
        self.__lavado_total = TIEMPO_LAVADO * FPS
        self.__configurar_nivel(1)

        pyxel.init(self.width, self.height, title="Service Rush", display_scale=4)
        pyxel.load("assets/sprites_jzlc.pyxres")
        self.__inicializar_sonidos()
        pyxel.run(self.update, self.draw)

    @property
    def width(self) -> int:
        return self.__width

    @width.setter
    def width(self, width: int):
        if not isinstance(width, int) or width < 1:
            raise ValueError("El ancho debe ser un entero positivo")
        self.__width = width

    @property
    def height(self) -> int:
        return self.__height

    @height.setter
    def height(self, height: int):
        if not isinstance(height, int) or height < 1:
            raise ValueError("El alto debe ser un entero positivo")
        self.__height = height

    @property
    def chef1(self) -> Chef:
        return self.__chef1

    @property
    def chef2(self) -> Chef:
        return self.__chef2

    def __inicializar_sonidos(self):
        """Configura efectos de sonido retro en Pyxel."""
        pyxel.sounds[0].set("c3e3g3", "p", "4", "n", 8)        # Coger / dejar
        pyxel.sounds[1].set("c3e3g3c4", "t", "6", "v", 10)     # Plato servido
        pyxel.sounds[2].set("g2d2a1", "n", "6", "f", 14)       # Fallo / pedido perdido
        pyxel.sounds[3].set("e3g3b3e4", "t", "5", "n", 9)      # Preparación lista
        pyxel.sounds[4].set("c3d3c3d3", "p", "4", "n", 10)     # Cortar / lavar

    def __reiniciar_partida(self):
        """Reinicia todos los valores para empezar una partida nueva desde el nivel 1."""
        self.__puntuacion = 0
        self.__fallos = 0
        self.__nivel = 1
        self.__game_over = False
        self.__configurar_nivel(1)

    def __configurar_nivel(self, nivel: int):
        """Limpia la cocina y configura los pedidos y platos limitados para el nivel."""
        total_pedidos = 3 + nivel
        self.__pedidos_por_generar = total_pedidos
        self.__pedidos_activos.clear()
        self.__platos_en_retorno.clear()
        self.__lavado_frames = 0
        self.__segundos_transcurridos = 0
        self.__puntos_nivel = 0
        self.__temporizador = DURACION_SERVICIO
        self.__servicio_terminado = False
        self.__intervalo_generacion = max(
            1, (DURACION_SERVICIO - RETRASO_PRIMER_PEDIDO) // max(1, total_pedidos)
        )

        self.__chef1.x, self.__chef1.y = self.__pos_inicial_chef1
        self.__chef1.direccion = "abajo"
        self.__chef1.plato = None
        self.__chef1.bloquear(0)

        self.__chef2.x, self.__chef2.y = self.__pos_inicial_chef2
        self.__chef2.direccion = "abajo"
        self.__chef2.plato = None
        self.__chef2.bloquear(0)

        for enc in self.__encimeras:
            enc.contenido = [] if enc.tipo == "retorno" else None
        for est in self.__estaciones:
            est.limpiar_estado()

    def __generar_pedido(self):
        """Crea un pedido aleatorio si hay hueco (< 3) y quedan pedidos en el nivel."""
        if self.__pedidos_por_generar > 0 and len(self.__pedidos_activos) < MAX_PEDIDOS_ESPERA:
            receta_aleatoria = random.choice(list(RECETAS.keys()))
            self.__pedidos_activos.append(Pedido(receta_aleatoria))
            self.__pedidos_por_generar -= 1

    def es_transitable(self, x: int, y: int, pos_chef: str) -> bool:
        """Comprueba si una posición en píxeles es suelo válido para el chef."""
        casilla_x = (x // TAM_CASILLA) * TAM_CASILLA
        casilla_y = (y // TAM_CASILLA) * TAM_CASILLA
        suelo_valido = "suelo_arriba" if pos_chef == "arriba" else "suelo_abajo"
        for suelo in self.__suelos:
            if (
                suelo["name"] == suelo_valido
                and suelo["position"][0] == casilla_x
                and suelo["position"][1] == casilla_y
            ):
                return True
        return False

    def __buscar_elemento(self, lista, x: int, y: int):
        """Busca un elemento en la lista cuyas coordenadas coincidan con (x, y)."""
        for elem in lista:
            if elem.x == x and elem.y == y:
                return elem
        return None

    def __obtener_mostrador_retorno(self):
        """Devuelve la encimera de retorno (o entrega como respaldo si no existe)."""
        retorno = None
        entrega = None
        for enc in self.__encimeras:
            if enc.tipo == "retorno":
                retorno = enc
            elif enc.tipo == "entrega":
                entrega = enc
        return retorno if retorno is not None else entrega

    def __sumar_fallo(self, penalizacion: int = 0):
        """Registra un fallo y aplica penalización sin bajar de 0 puntos."""
        self.__fallos += 1
        self.__puntuacion = max(0, self.__puntuacion - penalizacion)
        pyxel.play(3, 2)
        if self.__fallos >= MAX_FALLOS:
            self.__game_over = True

    def __entregar_plato(self, chef: Chef):
        """Sirve el plato en el mostrador; el plato volverá sucio al retorno."""
        if chef.posicion != "arriba" or not chef.tiene_plato:
            return

        plato = chef.plato
        nombre_plato = plato.plato_terminado
        if nombre_plato is None:
            self.__sumar_fallo(0)
        else:
            coincidentes = [p for p in self.__pedidos_activos if p.receta == nombre_plato]
            if coincidentes:
                pedido_completado = min(coincidentes, key=lambda p: p.tiempo_restante)
                self.__pedidos_activos.remove(pedido_completado)
                self.__puntuacion += pedido_completado.puntos
                self.__puntos_nivel += pedido_completado.puntos
                pyxel.play(3, 1)
            else:
                self.__sumar_fallo(0)

        plato.vaciar()
        plato.sucio = True
        chef.plato = None
        self.__platos_en_retorno.append([plato, TIEMPO_RETORNO_PLATO * FPS])

    def __interactuar_estacion(self, chef: Chef, estacion: Estacion):
        """Gestiona la interacción del chef con pila de platos, tablas y aparatos."""
        if estacion.tipo == "platos":
            if chef.posicion != "abajo":
                return
            if not chef.tiene_plato:
                nuevo_plato = estacion.coger_plato_de_pila()
                if nuevo_plato is not None:
                    chef.plato = nuevo_plato
                    pyxel.play(3, 0)
            elif chef.plato.esta_vacio and estacion.devolver_plato_a_pila():
                chef.plato = None
                pyxel.play(3, 0)
            return

        if not chef.tiene_plato or chef.plato.sucio:
            return

        plato = chef.plato
        if len(plato.ingredientes) > 0 and plato.plato_terminado is None:
            frames_bloqueo = estacion.depositar_ingredientes(plato.ingredientes)
            if frames_bloqueo > 0:
                plato.vaciar()
                chef.bloquear(frames_bloqueo)
                pyxel.play(3, 4)
            elif estacion.esta_procesando:
                plato.vaciar()
                pyxel.play(3, 0)
        elif plato.esta_vacio and estacion.esta_lista_para_recoger:
            if estacion.sacar_a_plato(plato):
                pyxel.play(3, 0)

    def __interactuar_encimera(self, chef: Chef, encimera: Encimera):
        """Gestiona la interacción del chef con encimeras, paso, basura, fregadero y entrega."""
        if encimera.tipo == "entrega":
            if chef.tiene_plato and chef.plato.esta_lleno and not chef.plato.sucio:
                self.__entregar_plato(chef)
            return

        if encimera.tipo == "retorno":
            if (
                chef.posicion == "abajo"
                and not chef.tiene_plato
                and isinstance(encimera.contenido, list)
                and len(encimera.contenido) > 0
            ):
                chef.plato = encimera.contenido.pop()
                pyxel.play(3, 0)
            return

        if encimera.tipo == "fregadero":
            if chef.posicion == "abajo" and chef.tiene_plato and chef.plato.sucio:
                chef.bloquear(self.__lavado_total)
                self.__lavado_frames = self.__lavado_total
                pyxel.play(3, 4)
            return

        if encimera.tipo == "basura":
            if chef.tiene_plato and chef.plato.esta_lleno:
                chef.plato.vaciar()
                chef.plato.sucio = True
                pyxel.play(3, 0)
            return

        if encimera.tipo in ("encimera arriba", "encimera abajo", "paso"):
            if not chef.tiene_plato and isinstance(encimera.contenido, Plato):
                chef.plato = encimera.contenido
                encimera.contenido = None
                pyxel.play(3, 0)
            elif chef.tiene_plato:
                if encimera.contenido is None:
                    encimera.contenido = chef.plato
                    chef.plato = None
                    pyxel.play(3, 0)
                elif isinstance(encimera.contenido, Plato) and chef.plato.esta_lleno:
                    if chef.plato.transferir_a(encimera.contenido):
                        pyxel.play(3, 0)

    def __accion_chef(self, chef: Chef):
        """Ejecuta la acción contextual del chef sobre la casilla que tiene delante."""
        if chef.esta_bloqueado:
            return

        chef.actuar()
        tx, ty = chef.casilla_frente(TAM_CASILLA)

        cajon = self.__buscar_elemento(self.__ingredientes, tx, ty)
        if cajon is not None:
            if chef.tiene_plato and chef.plato.agregar_ingrediente(cajon):
                pyxel.play(3, 0)
            return

        estacion = self.__buscar_elemento(self.__estaciones, tx, ty)
        if estacion is not None:
            self.__interactuar_estacion(chef, estacion)
            return

        encimera = self.__buscar_elemento(self.__encimeras, tx, ty)
        if encimera is not None:
            self.__interactuar_encimera(chef, encimera)

    def __calcular_estrellas(self) -> int:
        """Calcula entre 1 y 3 estrellas según los puntos obtenidos (nunca 0)."""
        if self.__game_over:
            return 1
        max_teorico = (3 + self.__nivel) * 11
        if self.__puntos_nivel >= max_teorico * 0.7:
            return 3
        if self.__puntos_nivel >= max_teorico * 0.35:
            return 2
        return 1

    def __dibujar_estrellas(self, estrellas: int, y: int):
        """Dibuja 3 estrellas centradas (pintadas hasta 'estrellas', oscuras el resto)."""
        separacion = 20
        ancho_total = 2 * separacion + 16
        inicio_x = (self.width - ancho_total) // 2
        for idx in range(3):
            sprite = (
                SPRITES_ESTRELLAS["pintada"]
                if idx < estrellas
                else SPRITES_ESTRELLAS["oscura"]
            )
            pyxel.blt(inicio_x + idx * separacion, y, *sprite, colkey=COLOR_TRANSPARENTE)

    def __actualizar_procesos(self):
        """Actualiza bloqueos, lavado, estaciones y retorno diferido de platos."""
        self.__chef1.actualizar_estado()
        self.__chef2.actualizar_estado()

        if self.__lavado_frames > 0:
            self.__lavado_frames -= 1
            if self.__lavado_frames == 0 and self.__chef2.tiene_plato and self.__chef2.plato.sucio:
                self.__chef2.plato.lavar()
                pyxel.play(3, 0)

        for est in self.__estaciones:
            evento = est.actualizar()
            if evento == "coccion_lista":
                pyxel.play(3, 3)
            elif evento == "corte_listo":
                pyxel.play(3, 0)

        if self.__platos_en_retorno:
            mostrador = self.__obtener_mostrador_retorno()
            pendientes = []
            for item in self.__platos_en_retorno:
                item[1] -= 1
                if item[1] <= 0 and mostrador is not None:
                    if not isinstance(mostrador.contenido, list):
                        mostrador.contenido = []
                    mostrador.contenido.append(item[0])
                    pyxel.play(3, 0)
                else:
                    pendientes.append(item)
            self.__platos_en_retorno = pendientes

    def __procesar_controles_chefs(self):
        """Gestiona teclado de movimiento y acción para Chef 1 y Chef 2."""
        if not self.__chef1.esta_bloqueado:
            if pyxel.btn(pyxel.KEY_A):
                self.__chef1.mover("izquierda", self)
            elif pyxel.btn(pyxel.KEY_D):
                self.__chef1.mover("derecha", self)
            elif pyxel.btn(pyxel.KEY_W):
                self.__chef1.mover("arriba", self)
            elif pyxel.btn(pyxel.KEY_S):
                self.__chef1.mover("abajo", self)

            if pyxel.btnp(pyxel.KEY_LSHIFT):
                self.__accion_chef(self.__chef1)
            elif self.__chef1.actuando and pyxel.frame_count % 10 == 0:
                self.__chef1.actuando = False

        if not self.__chef2.esta_bloqueado:
            if pyxel.btn(pyxel.KEY_LEFT):
                self.__chef2.mover("izquierda", self)
            elif pyxel.btn(pyxel.KEY_RIGHT):
                self.__chef2.mover("derecha", self)
            elif pyxel.btn(pyxel.KEY_UP):
                self.__chef2.mover("arriba", self)
            elif pyxel.btn(pyxel.KEY_DOWN):
                self.__chef2.mover("abajo", self)

            if pyxel.btnp(pyxel.KEY_RSHIFT):
                self.__accion_chef(self.__chef2)
            elif self.__chef2.actuando and pyxel.frame_count % 10 == 0:
                self.__chef2.actuando = False

    def update(self):
        """Actualiza el estado del juego en cada fotograma."""
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            pyxel.quit()

        if self.__pantalla_inicio:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self.__pantalla_inicio = False
            return

        if self.__game_over:
            if pyxel.btnp(pyxel.KEY_R) or pyxel.btnp(pyxel.KEY_RETURN):
                self.__reiniciar_partida()
            return

        if self.__servicio_terminado:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_SPACE):
                self.__nivel += 1
                self.__configurar_nivel(self.__nivel)
            return

        self.__actualizar_procesos()
        self.__procesar_controles_chefs()

        if pyxel.frame_count % FPS == 0:
            self.__segundos_transcurridos += 1
            if self.__temporizador > 0:
                self.__temporizador -= 1

            if (
                self.__segundos_transcurridos >= RETRASO_PRIMER_PEDIDO
                and (self.__segundos_transcurridos - RETRASO_PRIMER_PEDIDO) % self.__intervalo_generacion == 0
            ):
                self.__generar_pedido()

            caducados = [p for p in self.__pedidos_activos if p.actualizar_segundo()]
            for ped in caducados:
                self.__pedidos_activos.remove(ped)
                self.__sumar_fallo(ped.penalizacion)
                if self.__game_over:
                    return

            if self.__temporizador <= 0 and not self.__game_over:
                self.__servicio_terminado = True

    def __dibujar_tablero_comandas(self):
        """Dibuja la franja superior de 192x32 con pedidos, puntuación, fallos y reloj."""
        pyxel.rect(0, 0, self.width, 32, 1)
        pyxel.line(0, 31, self.width, 31, 7)

        for idx, ped in enumerate(self.__pedidos_activos):
            px = 2 + idx * 42
            pyxel.rect(px, 2, 40, 28, 0)
            pyxel.rectb(px, 2, 40, 28, 7)

            sprite_pedido = SPRITES_PEDIDOS_ICONO[ped.receta]
            pyxel.blt(px + 1, 3, *sprite_pedido, colkey=COLOR_TRANSPARENTE)

            color_t = 8 if ped.tiempo_restante <= 10 else 10
            pyxel.text(px + 20, 6, f"{ped.tiempo_restante}s", color_t)

            for i_idx, ing_nombre in enumerate(ped.ingredientes):
                sprite_ing = SPRITES_INGREDIENTES_ICONO[ing_nombre]
                pyxel.blt(px + 1 + i_idx * 12, 15, *sprite_ing, colkey=COLOR_TRANSPARENTE)

        minutos = self.__temporizador // 60
        segundos = self.__temporizador % 60
        pyxel.text(132, 3,  f"PTS:{self.__puntuacion}", 7)
        pyxel.text(132, 12, f"FAL:{self.__fallos}/{MAX_FALLOS}", 8)
        pyxel.text(132, 21, f"{minutos:02d}:{segundos:02d}", 10)

    def __dibujar_pantallas_estado(self):
        """Dibuja las ventanas superpuestas de fin de nivel o Game Over."""
        if self.__servicio_terminado and not self.__game_over:
            estrellas = self.__calcular_estrellas()
            pyxel.rect(20, 52, 152, 70, 1)
            pyxel.rectb(20, 52, 152, 70, 11)
            pyxel.text(56, 60, f"FIN NIVEL {self.__nivel}", 11)
            pyxel.text(46, 71, f"PUNTUACION: {self.__puntuacion}", 7)
            self.__dibujar_estrellas(estrellas, 82)
            pyxel.text(26, 106, "ENTER: SIGUIENTE | ESC: SALIR", 7)

        if self.__game_over:
            estrellas = self.__calcular_estrellas()
            pyxel.rect(20, 52, 152, 70, 0)
            pyxel.rectb(20, 52, 152, 70, 8)
            pyxel.text(76, 60, "Game over", 8)
            pyxel.text(46, 71, f"PUNTUACION: {self.__puntuacion}", 7)
            self.__dibujar_estrellas(estrellas, 82)
            pyxel.text(30, 106, "R: REINTENTAR | ESC: SALIR", 7)

    def draw(self):
        """Dibuja todos los elementos del juego en cada fotograma."""
        pyxel.cls(0)

        if self.__pantalla_inicio:
            pyxel.rect(12, 18, 168, 140, 1)
            pyxel.rectb(12, 18, 168, 140, 10)
            pyxel.text(68, 28, "SERVICE RUSH", 10)
            pyxel.text(22, 48, "CHEF 1 (ARRIBA):", 11)
            pyxel.text(22, 58, " Mover: W A S D", 7)
            pyxel.text(22, 66, " Accion: MAYUS IZQ", 7)
            pyxel.text(22, 82, "CHEF 2 (ABAJO):", 9)
            pyxel.text(22, 92, " Mover: FLECHAS", 7)
            pyxel.text(22, 100, " Accion: MAYUS DER", 7)
            pyxel.text(22, 118, "Salir: ESC", 6)
            pyxel.text(32, 138, "PULSA ENTER PARA EMPEZAR", 10)
            return

        self.__dibujar_tablero_comandas()

        for suelo in self.__suelos:
            x, y = suelo["position"]
            pyxel.blt(x, y, *SPRITES_COCINA[suelo["name"]])

        for encimera in self.__encimeras:
            encimera.draw()

        for estacion in self.__estaciones:
            estacion.draw()

        for ingrediente in self.__ingredientes:
            pyxel.blt(ingrediente.x, ingrediente.y, *ingrediente.imagen_cajon, colkey=COLOR_TRANSPARENTE)

        for chef in (self.__chef1, self.__chef2):
            pyxel.blt(chef.x, chef.y, *chef.imagen)
            if chef.tiene_plato:
                chef.plato.draw_en_mano(chef.x, chef.y)

        if self.__lavado_frames > 0 and self.__lavado_total > 0:
            progreso = 1.0 - (self.__lavado_frames / self.__lavado_total)
            ancho = int(14 * progreso)
            pyxel.rect(self.__chef2.x + 1, self.__chef2.y - 4, 14, 2, 0)
            pyxel.rect(self.__chef2.x + 1, self.__chef2.y - 4, ancho, 2, 12)

        self.__dibujar_pantallas_estado()