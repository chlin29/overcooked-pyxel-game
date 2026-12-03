"""
Autor: Alumnos UC3M
Desde: 2026-12-01
Versión: 1.4

Definición de constantes, tiempos de acción y recetas válidas para Service Rush.
"""

FPS = 30
DURACION_SERVICIO = 180          # 3 minutos en segundos
MAX_FALLOS = 3
MAX_PEDIDOS_ESPERA = 3
RETRASO_PRIMER_PEDIDO = 3        # Segundos tras iniciar el servicio

# Tiempos de acciones y ciclo de platos (en segundos)
TIEMPO_CORTE = 2                 # Bloquea al chef mientras corta
TIEMPO_COCCION = 4               # No bloquea al chef (batidora y sartén)
TIEMPO_LAVADO = 2                # Tiempo de lavado en el fregadero
TIEMPO_RETORNO_PLATO = 4         # Tiempo que tarda un plato servido en volver sucio

# Definición de recetas:
# ingredientes: lista de tuplas (nombre_ingrediente, requiere_cortado)
RECETAS = {
    "Gazpacho": {
        "ingredientes": [("tomate", True), ("cebolla", True)],
        "aparato": "batidora",
        "puntos": 10,
        "tiempo": 48,
        "penalizacion": 5,
    },
    "Tortilla de patatas": {
        "ingredientes": [("patata", True), ("cebolla", True), ("huevos", False)],
        "aparato": "sarten",
        "puntos": 12,
        "tiempo": 60,
        "penalizacion": 6,
    },
    "Huevos rotos con chorizo": {
        "ingredientes": [("patata", True), ("huevos", False), ("chorizo", True)],
        "aparato": "sarten",
        "puntos": 12,
        "tiempo": 60,
        "penalizacion": 6,
    },
}