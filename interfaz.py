"""Dibujo de los controles y tratamiento de clics de la interfaz."""

import pygame

import algoritmos
import configuracion as cfg


def _pintar_pixeles(superficie, puntos, color, origen=(0, 0)):
    """Coloca puntos individuales respetando los límites de la superficie."""
    ancho, alto = superficie.get_size()
    ox, oy = origen
    for x, y in puntos:
        px, py = x + ox, y + oy
        if 0 <= px < ancho and 0 <= py < alto:
            superficie.set_at((px, py), color)


def _borde(superficie, rectangulo, color):
    """Traza el borde de un rectángulo con segmentos Bresenham."""
    x, y, ancho, alto = rectangulo
    esquinas = [(x, y), (x + ancho - 1, y), (x + ancho - 1, y + alto - 1), (x, y + alto - 1)]
    for indice in range(4):
        _pintar_pixeles(superficie, algoritmos.linea_bresenham(
            esquinas[indice], esquinas[(indice + 1) % 4]
        ), color)


class Interfaz:
    """Presenta botones, herramientas, paleta y barra de estado."""

    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.fuente = pygame.font.SysFont("segoeui", 16)
        self.fuente_pequena = pygame.font.SysFont("segoeui", 13)
        self.fuente_titulo = pygame.font.SysFont("segoeui", 22, bold=True)
        self.rect_lienzo = pygame.Rect(
            cfg.ORIGEN_LIENZO[0], cfg.ORIGEN_LIENZO[1], cfg.ANCHO_LIENZO, cfg.ALTO_LIENZO
        )
        self.rgb_texto = [str(valor) for valor in cfg.COLORES_INICIALES["dda"]]
        self.rgb_enfoque = None

    def actualizar_rgb(self, color):
        """Sincroniza los campos RGB con el color guardado para la herramienta."""
        self.rgb_texto = [str(componente) for componente in color]
        self.rgb_enfoque = None

    def _texto(self, texto, posicion, color=cfg.COLOR_TEXTO, fuente=None):
        imagen = (fuente or self.fuente).render(str(texto), True, color)
        self.pantalla.blit(imagen, posicion)

    def _boton(self, rectangulo, texto, seleccionado=False, pequeno=False):
        rect = pygame.Rect(rectangulo)
        fondo = cfg.COLOR_ACENTO if seleccionado else cfg.COLOR_PANEL_SECUNDARIO
        self.pantalla.fill(fondo, rect)
        _borde(self.pantalla, rect, cfg.COLOR_BORDE)
        imagen = (self.fuente_pequena if pequeno else self.fuente).render(
            texto, True, cfg.COLOR_TEXTO
        )
        self.pantalla.blit(imagen, imagen.get_rect(center=rect.center))

    def _icono(self, tipo, x, y, color):
        centro = (x + 15, y + 15)
        if tipo in ("dda", "bresenham"):
            pixeles = algoritmos.linea_bresenham((x + 5, y + 24), (x + 25, y + 5))
        elif tipo == "circunferencia":
            pixeles = algoritmos.circunferencia_bresenham(centro, 10)
        elif tipo == "elipse":
            pixeles = algoritmos.elipse_punto_medio(centro, 12, 8)
        elif tipo == "triangulo":
            pixeles = algoritmos.triangulo([(x + 4, y + 25), (x + 15, y + 4), (x + 27, y + 25)])
        elif tipo == "rectangulo":
            pixeles = algoritmos.rectangulo((x + 4, y + 6), (x + 27, y + 25))
        elif tipo == "poligono":
            pixeles = algoritmos.poligono([(x + 4, y + 24), (x + 8, y + 6), (x + 25, y + 4),
                                           (x + 27, y + 22), (x + 15, y + 27)])
        else:
            pixeles = algoritmos.bezier_cubica(
                [(x + 3, y + 23), (x + 7, y + 3), (x + 23, y + 27), (x + 28, y + 6)], 40
            )
        _pintar_pixeles(self.pantalla, pixeles, color)

    def procesar_clic(self, posicion, boton):
        """Devuelve una acción de control o indica si el clic pertenece a la interfaz."""
        x = posicion[0]
        if self.rect_lienzo.collidepoint(posicion):
            return None, False
        if boton != 1:
            return None, True

        botones_superiores = [
            (pygame.Rect(690, 10, 78, 38), ("limpiar", None)),
            (pygame.Rect(776, 10, 78, 38), ("deshacer", None)),
            (pygame.Rect(862, 10, 78, 38), ("rehacer", None)),
            (pygame.Rect(948, 10, 100, 38), ("guardar", None)),
            (pygame.Rect(1056, 10, 132, 38), ("animacion", None)),
        ]
        for rect, accion in botones_superiores:
            if rect.collidepoint(posicion):
                return accion, True

        for indice, (_, tipo, _) in enumerate(cfg.HERRAMIENTAS):
            rect = pygame.Rect(10, 78 + indice * 51, 150, 44)
            if rect.collidepoint(posicion):
                return ("herramienta", tipo), True

        for indice, (_, color) in enumerate(cfg.COLORES_PALETA):
            fila, columna = divmod(indice, 3)
            rect = pygame.Rect(1005 + columna * 59, 113 + fila * 42, 48, 32)
            if rect.collidepoint(posicion):
                self.rgb_texto = [str(componente) for componente in color]
                self.rgb_enfoque = None
                return ("color", color), True

        for indice in range(3):
            rect = pygame.Rect(1005 + indice * 59, 300, 48, 32)
            if rect.collidepoint(posicion):
                self.rgb_enfoque = indice
                self.rgb_texto[indice] = ""
                return None, True

        if pygame.Rect(1008, 413, 54, 34).collidepoint(posicion):
            return ("velocidad", -1), True
        if pygame.Rect(1132, 413, 54, 34).collidepoint(posicion):
            return ("velocidad", 1), True
        if pygame.Rect(1068, 413, 58, 34).collidepoint(posicion):
            return ("pausar", None), True
        if x < cfg.ANCHO_PANEL_IZQUIERDO or x >= self.rect_lienzo.right:
            return None, True
        return None, True

    def procesar_tecla_rgb(self, evento):
        """Edita el componente RGB enfocado y devuelve un color válido al confirmar."""
        if self.rgb_enfoque is None:
            return None
        indice = self.rgb_enfoque
        if evento.key == pygame.K_BACKSPACE:
            self.rgb_texto[indice] = self.rgb_texto[indice][:-1]
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            valores = []
            for texto in self.rgb_texto:
                try:
                    valor = int(texto or "0")
                except ValueError:
                    valor = 0
                valores.append(max(0, min(255, valor)))
            self.rgb_texto = [str(valor) for valor in valores]
            self.rgb_enfoque = None
            return tuple(valores)
        elif evento.unicode.isdigit() and len(self.rgb_texto[indice]) < 3:
            self.rgb_texto[indice] += evento.unicode
            valor = min(255, int(self.rgb_texto[indice]))
            self.rgb_texto[indice] = str(valor)
            valores = []
            for texto in self.rgb_texto:
                try:
                    valores.append(max(0, min(255, int(texto or "0"))))
                except ValueError:
                    valores.append(0)
            return tuple(valores)
        return None

    def dibujar(self, herramienta, color, colores_herramientas, cantidad_figuras,
                coordenadas, instruccion, animacion_activa, progreso, velocidad, pausada):
        """Dibuja los componentes de la interfaz, sin generar formas con primitivas."""
        pantalla = self.pantalla
        pantalla.fill(cfg.COLOR_FONDO)
        pantalla.fill(cfg.COLOR_PANEL, (0, 0, cfg.ANCHO_VENTANA, cfg.ALTO_BARRA_SUPERIOR))
        self._texto("Graficador 2D", (18, 15), fuente=self.fuente_titulo)
        self._boton((690, 10, 78, 38), "Limpiar")
        self._boton((776, 10, 78, 38), "Deshacer")
        self._boton((862, 10, 78, 38), "Rehacer")
        self._boton((948, 10, 100, 38), "Guardar PNG")
        self._boton((1056, 10, 132, 38), "Animación: {}".format(
            "ON" if animacion_activa else "OFF"
        ), seleccionado=animacion_activa, pequeno=True)

        pantalla.fill(cfg.COLOR_PANEL, (0, cfg.ALTO_BARRA_SUPERIOR,
                                        cfg.ANCHO_PANEL_IZQUIERDO, cfg.ALTO_LIENZO))
        self._texto("HERRAMIENTAS", (14, 63), cfg.COLOR_TEXTO_SUAVE, self.fuente_pequena)
        for indice, (nombre, tipo, _) in enumerate(cfg.HERRAMIENTAS):
            rect = pygame.Rect(10, 78 + indice * 51, 150, 44)
            seleccionado = tipo == herramienta
            pantalla.fill(cfg.COLOR_ACENTO if seleccionado else cfg.COLOR_PANEL_SECUNDARIO, rect)
            _borde(pantalla, rect, cfg.COLOR_BORDE)
            self._icono(tipo, rect.x + 3, rect.y + 7, colores_herramientas[tipo])
            self._texto("{} {}".format(indice + 1, nombre), (rect.x + 39, rect.y + 13),
                        fuente=self.fuente_pequena)

        pantalla.fill(cfg.COLOR_PANEL, (self.rect_lienzo.right, cfg.ALTO_BARRA_SUPERIOR,
                                        cfg.ANCHO_PANEL_DERECHO, cfg.ALTO_LIENZO))
        self._texto("COLORES", (1005, 68), cfg.COLOR_TEXTO_SUAVE, self.fuente_pequena)
        for indice, (nombre, color_paleta) in enumerate(cfg.COLORES_PALETA):
            fila, columna = divmod(indice, 3)
            rect = pygame.Rect(1005 + columna * 59, 113 + fila * 42, 48, 32)
            pantalla.fill(color_paleta, rect)
            _borde(pantalla, rect, cfg.COLOR_ACENTO if tuple(color) == color_paleta
                   else cfg.COLOR_BORDE)
            if nombre == "Blanco":
                _borde(pantalla, rect, cfg.COLOR_BORDE)

        self._texto("Color RGB (0-255)", (1005, 275), cfg.COLOR_TEXTO_SUAVE,
                    self.fuente_pequena)
        for indice, letra in enumerate(("R", "G", "B")):
            rect = pygame.Rect(1005 + indice * 59, 300, 48, 32)
            enfocado = self.rgb_enfoque == indice
            pantalla.fill(cfg.COLOR_PANEL_SECUNDARIO, rect)
            _borde(pantalla, rect, cfg.COLOR_ACENTO if enfocado else cfg.COLOR_BORDE)
            self._texto("{}:{}".format(letra, self.rgb_texto[indice]), (rect.x + 4, rect.y + 7),
                        fuente=self.fuente_pequena)
        self._texto("Clic en un campo y escribe.", (1005, 337), cfg.COLOR_TEXTO_SUAVE,
                    self.fuente_pequena)
        self._texto("Color seleccionado", (1005, 365), cfg.COLOR_TEXTO_SUAVE,
                    self.fuente_pequena)
        muestra = pygame.Rect(1005, 385, 180, 15)
        pantalla.fill(color, muestra)
        _borde(pantalla, muestra, cfg.COLOR_BORDE)

        self._texto("Animación", (1005, 458), cfg.COLOR_TEXTO_SUAVE, self.fuente_pequena)
        self._boton((1008, 413, 54, 34), "-", pequeno=True)
        self._boton((1068, 413, 58, 34), "Pausa" if not pausada else "Seguir",
                    seleccionado=pausada, pequeno=True)
        self._boton((1132, 413, 54, 34), "+", pequeno=True)
        self._texto("Velocidad: {} px/fotograma".format(velocidad), (1005, 481),
                    fuente=self.fuente_pequena)
        if progreso is None:
            estado_animacion = "Listo para dibujar"
        else:
            dibujados, total = progreso
            estado_animacion = "Píxeles: {} / {}".format(dibujados, total)
        self._texto(estado_animacion, (1005, 504), fuente=self.fuente_pequena)
        self._texto("Espacio: pausa", (1005, 531), cfg.COLOR_TEXTO_SUAVE, self.fuente_pequena)
        self._texto("Esc: cancelar", (1005, 551), cfg.COLOR_TEXTO_SUAVE, self.fuente_pequena)

        estado_y = cfg.ALTO_VENTANA - cfg.ALTO_BARRA_ESTADO
        pantalla.fill(cfg.COLOR_PANEL, (0, estado_y, cfg.ANCHO_VENTANA, cfg.ALTO_BARRA_ESTADO))
        nombre_herramienta, _, nombre_algoritmo = next(
            item for item in cfg.HERRAMIENTAS if item[1] == herramienta
        )
        coordenadas_texto = "X: --  Y: --" if coordenadas is None else (
            "X: {}  Y: {}".format(coordenadas[0], coordenadas[1])
        )
        self._texto("{}  |  Algoritmo: {}  |  RGB: {}  |  Figuras: {}".format(
            nombre_herramienta, nombre_algoritmo, tuple(color), cantidad_figuras
        ), (14, estado_y + 10), fuente=self.fuente_pequena)
        self._texto(coordenadas_texto, (cfg.ANCHO_VENTANA - 130, estado_y + 10),
                    fuente=self.fuente_pequena)
        self._texto(instruccion, (14, estado_y + 36), cfg.COLOR_TEXTO_SUAVE,
                    self.fuente_pequena)
