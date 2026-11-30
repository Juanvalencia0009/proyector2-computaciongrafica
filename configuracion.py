"""Constantes de configuración del graficador 2D."""

ANCHO_VENTANA = 1200
ALTO_VENTANA = 800
FPS = 60

ALTO_BARRA_SUPERIOR = 58
ALTO_BARRA_ESTADO = 72
ANCHO_PANEL_IZQUIERDO = 170
ANCHO_PANEL_DERECHO = 210

ANCHO_LIENZO = ANCHO_VENTANA - ANCHO_PANEL_IZQUIERDO - ANCHO_PANEL_DERECHO
ALTO_LIENZO = ALTO_VENTANA - ALTO_BARRA_SUPERIOR - ALTO_BARRA_ESTADO
ORIGEN_LIENZO = (ANCHO_PANEL_IZQUIERDO, ALTO_BARRA_SUPERIOR)

COLOR_FONDO = (30, 35, 44)
COLOR_PANEL = (39, 45, 56)
COLOR_PANEL_SECUNDARIO = (48, 55, 68)
COLOR_BORDE = (75, 86, 103)
COLOR_TEXTO = (235, 239, 245)
COLOR_TEXTO_SUAVE = (169, 180, 196)
COLOR_ACENTO = (72, 145, 255)
COLOR_LIENZO = (255, 255, 255)
COLOR_PREVISUALIZACION = (100, 110, 125)

COLORES_PALETA = [
    ("Negro", (0, 0, 0)),
    ("Blanco", (255, 255, 255)),
    ("Rojo", (225, 60, 65)),
    ("Azul", (45, 105, 220)),
    ("Verde", (45, 165, 90)),
    ("Amarillo", (245, 205, 55)),
    ("Naranja", (245, 135, 45)),
    ("Morado", (145, 85, 200)),
    ("Cian", (45, 190, 205)),
    ("Gris", (130, 138, 150)),
    ("Rosado", (235, 120, 165)),
    ("Marrón", (135, 85, 55)),
]

HERRAMIENTAS = [
    ("Línea DDA", "dda", "DDA"),
    ("Línea Bresenham", "bresenham", "Bresenham"),
    ("Circunferencia", "circunferencia", "Bresenham"),
    ("Elipse", "elipse", "Punto medio"),
    ("Triángulo", "triangulo", "Bresenham"),
    ("Rectángulo", "rectangulo", "Bresenham"),
    ("Polígono", "poligono", "Bresenham"),
    ("Curva Bézier", "bezier", "Bézier cúbica + Bresenham"),
]

COLORES_INICIALES = {
    "dda": (25, 25, 35),
    "bresenham": (45, 105, 220),
    "circunferencia": (225, 60, 65),
    "elipse": (145, 85, 200),
    "triangulo": (45, 165, 90),
    "rectangulo": (245, 135, 45),
    "poligono": (45, 190, 205),
    "bezier": (235, 120, 165),
}

INSTRUCCIONES = {
    "dda": "Arrastra desde el inicio hasta el final.",
    "bresenham": "Arrastra desde el inicio hasta el final.",
    "circunferencia": "Arrastra desde el centro para definir el radio.",
    "elipse": "Arrastra entre las esquinas opuestas.",
    "triangulo": "Haz tres clics para ubicar los vértices.",
    "rectangulo": "Arrastra entre las esquinas opuestas.",
    "poligono": "Agrega vértices; clic derecho o Enter para cerrar.",
    "bezier": "Haz cuatro clics para ubicar P0, P1, P2 y P3.",
}
