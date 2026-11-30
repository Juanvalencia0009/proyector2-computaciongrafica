"""Coordinación de eventos, figuras, lienzo e historial."""

from pathlib import Path

import pygame

import algoritmos
import configuracion as cfg
from figuras import Figura
from interfaz import Interfaz


class Graficador:
    """Aplicación interactiva de rasterización 2D."""

    HERRAMIENTAS_DE_ARASTRE = {"dda", "bresenham", "circunferencia", "elipse", "rectangulo"}

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Graficador 2D")
        self.pantalla = pygame.display.set_mode((cfg.ANCHO_VENTANA, cfg.ALTO_VENTANA))
        self.reloj = pygame.time.Clock()
        self.interfaz = Interfaz(self.pantalla)
        self.lienzo = pygame.Surface((cfg.ANCHO_LIENZO, cfg.ALTO_LIENZO))
        self.lienzo.fill(cfg.COLOR_LIENZO)
        self.vista_previa = pygame.Surface((cfg.ANCHO_LIENZO, cfg.ALTO_LIENZO),
                                            pygame.SRCALPHA)
        self.figuras = []
        self.rehacer_figuras = []
        self.herramienta = "dda"
        self.colores = cfg.COLORES_INICIALES.copy()
        self.puntos_temporales = []
        self.arrastrando = False
        self.inicio_arrastre = None
        self.cursor = None
        self.coordenada_raton = None
        self.animacion_activa = False
        self.animacion_pausada = False
        self.velocidad = 8
        self.figura_animada = None
        self.pixeles_animados = []
        self.indice_animacion = 0
        self.mensaje = ""
        self.tiempo_mensaje = 0
        self.ejecutando = True

    def ejecutar(self):
        """Ejecuta el ciclo de eventos y actualizaciones a 60 FPS."""
        try:
            while self.ejecutando:
                dt = self.reloj.tick(cfg.FPS)
                self._procesar_eventos()
                self._actualizar_animacion()
                self._dibujar()
                if self.tiempo_mensaje > 0:
                    self.tiempo_mensaje -= dt
                elif self.mensaje:
                    self.mensaje = ""
        finally:
            pygame.quit()

    def _procesar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                self._procesar_tecla(evento)
            elif evento.type == pygame.MOUSEMOTION:
                self._procesar_movimiento(evento.pos)
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                self._procesar_clic(evento)
            elif evento.type == pygame.MOUSEBUTTONUP:
                self._procesar_soltado(evento)

    def _procesar_tecla(self, evento):
        rgb_enfocado = self.interfaz.rgb_enfoque is not None
        color_rgb = self.interfaz.procesar_tecla_rgb(evento)
        if color_rgb is not None:
            self.colores[self.herramienta] = color_rgb
        if rgb_enfocado:
            if evento.key == pygame.K_ESCAPE:
                self.interfaz.rgb_enfoque = None
                self._cancelar_construccion()
            return

        if evento.key == pygame.K_ESCAPE:
            self._cancelar_construccion()
            return
        if evento.key == pygame.K_SPACE:
            if self.figura_animada is not None:
                self.animacion_pausada = not self.animacion_pausada
            return
        if evento.mod & pygame.KMOD_CTRL:
            if evento.key == pygame.K_z:
                self._deshacer()
            elif evento.key == pygame.K_y:
                self._rehacer()
            elif evento.key == pygame.K_s:
                self._guardar()
            return
        if evento.key == pygame.K_RETURN and self.herramienta == "poligono":
            self._cerrar_poligono()
            return
        if evento.key == pygame.K_a:
            self.animacion_activa = not self.animacion_activa
            self._notificar("Modo animado " + ("activado." if self.animacion_activa else "desactivado."))
            return
        if evento.key == pygame.K_c:
            self._limpiar()
            return
        if pygame.K_1 <= evento.key <= pygame.K_8:
            self._seleccionar_herramienta(cfg.HERRAMIENTAS[evento.key - pygame.K_1][1])

    def _procesar_movimiento(self, posicion):
        if self.interfaz.rect_lienzo.collidepoint(posicion):
            x, y = self._convertir_coordenada(posicion)
            self.coordenada_raton = (x, y)
            self.cursor = (x, y)
        else:
            self.coordenada_raton = None
            if self.arrastrando:
                self.cursor = self._convertir_coordenada(posicion, limitar=True)

    def _procesar_clic(self, evento):
        accion, consumido = self.interfaz.procesar_clic(
            evento.pos, evento.button
        )
        if accion is not None:
            self._procesar_accion_interfaz(accion)
        if consumido:
            return

        if evento.button == 3:
            if self.herramienta == "poligono":
                self._cerrar_poligono()
            return
        if evento.button != 1 or not self.interfaz.rect_lienzo.collidepoint(evento.pos):
            return

        punto = self._convertir_coordenada(evento.pos)
        if self.herramienta in self.HERRAMIENTAS_DE_ARASTRE:
            self.arrastrando = True
            self.inicio_arrastre = punto
            self.cursor = punto
        elif self.herramienta == "poligono":
            self.puntos_temporales.append(punto)
        else:
            self.puntos_temporales.append(punto)
            cantidad_requerida = 3 if self.herramienta == "triangulo" else 4
            if len(self.puntos_temporales) == cantidad_requerida:
                self._confirmar_figura(tuple(self.puntos_temporales))
                self.puntos_temporales.clear()

    def _procesar_soltado(self, evento):
        if not self.arrastrando or evento.button != 1:
            return
        fin = self._convertir_coordenada(evento.pos, limitar=True)
        inicio = self.inicio_arrastre
        self.arrastrando = False
        self.inicio_arrastre = None
        if inicio is not None:
            self._confirmar_figura((inicio, fin))

    def _procesar_accion_interfaz(self, accion):
        nombre, valor = accion
        if nombre == "herramienta":
            self._seleccionar_herramienta(valor)
        elif nombre == "color":
            self.colores[self.herramienta] = tuple(valor)
        elif nombre == "velocidad":
            self.velocidad = max(1, min(200, self.velocidad + valor * 2))
        elif nombre == "animacion":
            self.animacion_activa = not self.animacion_activa
            self._notificar("Modo animado " + ("activado." if self.animacion_activa else "desactivado."))
        elif nombre == "pausar" and self.figura_animada is not None:
            self.animacion_pausada = not self.animacion_pausada
        elif nombre == "limpiar":
            self._limpiar()
        elif nombre == "deshacer":
            self._deshacer()
        elif nombre == "rehacer":
            self._rehacer()
        elif nombre == "guardar":
            self._guardar()

    def _seleccionar_herramienta(self, herramienta):
        if herramienta != self.herramienta:
            self._cancelar_construccion()
            self.herramienta = herramienta
            self.interfaz.actualizar_rgb(self.colores[herramienta])

    def _convertir_coordenada(self, posicion, limitar=False):
        x = posicion[0] - cfg.ORIGEN_LIENZO[0]
        y = posicion[1] - cfg.ORIGEN_LIENZO[1]
        if limitar:
            x = max(0, min(cfg.ANCHO_LIENZO - 1, x))
            y = max(0, min(cfg.ALTO_LIENZO - 1, y))
        return x, y

    def _confirmar_figura(self, puntos):
        figura = Figura(
            self.herramienta,
            tuple((int(x), int(y)) for x, y in puntos),
            tuple(self.colores[self.herramienta]),
            next(item[2] for item in cfg.HERRAMIENTAS if item[1] == self.herramienta),
        )
        pixeles = figura.pixeles()
        if self.animacion_activa and pixeles:
            self._cancelar_animacion()
            self.figura_animada = figura
            self.pixeles_animados = pixeles
            self.indice_animacion = 0
            self.animacion_pausada = False
        else:
            self.figuras.append(figura)
            self.rehacer_figuras.clear()
            self._pintar_pixeles(self.lienzo, pixeles, figura.color)

    def _pintar_pixeles(self, superficie, pixeles, color, origen=(0, 0)):
        ancho, alto = superficie.get_size()
        ox, oy = origen
        for x, y in pixeles:
            px, py = x + ox, y + oy
            if 0 <= px < ancho and 0 <= py < alto:
                superficie.set_at((px, py), color)

    def _actualizar_animacion(self):
        if self.figura_animada is None or self.animacion_pausada:
            return
        fin = min(self.indice_animacion + self.velocidad, len(self.pixeles_animados))
        self._pintar_pixeles(self.lienzo, self.pixeles_animados[self.indice_animacion:fin],
                            self.figura_animada.color)
        self.indice_animacion = fin
        if self.indice_animacion >= len(self.pixeles_animados):
            self.figuras.append(self.figura_animada)
            self.rehacer_figuras.clear()
            self.figura_animada = None
            self.pixeles_animados = []
            self.indice_animacion = 0
            self.animacion_pausada = False

    def _cancelar_animacion(self):
        if self.figura_animada is not None:
            self.figura_animada = None
            self.pixeles_animados = []
            self.indice_animacion = 0
            self.animacion_pausada = False
            self._redibujar_lienzo()

    def _cancelar_construccion(self):
        self.arrastrando = False
        self.inicio_arrastre = None
        self.puntos_temporales.clear()
        self._cancelar_animacion()

    def _cerrar_poligono(self):
        if len(self.puntos_temporales) >= 3:
            self._confirmar_figura(tuple(self.puntos_temporales))
            self.puntos_temporales.clear()
        elif self.puntos_temporales:
            self._notificar("Se requieren al menos tres vértices para cerrar el polígono.")

    def _limpiar(self):
        self._cancelar_construccion()
        self.figuras.clear()
        self.rehacer_figuras.clear()
        self.lienzo.fill(cfg.COLOR_LIENZO)
        self._notificar("Lienzo limpio.")

    def _deshacer(self):
        self._cancelar_animacion()
        if self.figuras:
            self.rehacer_figuras.append(self.figuras.pop())
            self._redibujar_lienzo()

    def _rehacer(self):
        self._cancelar_animacion()
        if self.rehacer_figuras:
            figura = self.rehacer_figuras.pop()
            self.figuras.append(figura)
            self._redibujar_lienzo()

    def _redibujar_lienzo(self):
        self.lienzo.fill(cfg.COLOR_LIENZO)
        for figura in self.figuras:
            self._pintar_pixeles(self.lienzo, figura.pixeles(), figura.color)

    def _guardar(self):
        ruta = Path(__file__).resolve().parent / "dibujo.png"
        try:
            pygame.image.save(self.lienzo, str(ruta))
        except OSError as error:
            self._notificar("No se pudo guardar el PNG: {}".format(error))
            return
        self._notificar("Imagen guardada en {}".format(ruta.name))

    def _notificar(self, mensaje):
        self.mensaje = mensaje
        self.tiempo_mensaje = 3500

    def _figura_previa(self):
        if self.arrastrando and self.inicio_arrastre is not None and self.cursor is not None:
            return Figura(
                self.herramienta,
                (self.inicio_arrastre, self.cursor),
                cfg.COLOR_PREVISUALIZACION,
                "Previsualización",
            )
        puntos = self.puntos_temporales
        if self.herramienta == "triangulo" and puntos:
            vertices = puntos + ([self.cursor] if self.cursor is not None else [])
            if len(vertices) >= 2:
                return ("lineas", algoritmos.poligono(vertices, cerrar=len(vertices) == 3))
        elif self.herramienta == "poligono" and puntos:
            vertices = puntos + ([self.cursor] if self.cursor is not None else [])
            if len(vertices) >= 2:
                return ("lineas", algoritmos.poligono(vertices, cerrar=False))
        elif self.herramienta == "bezier" and puntos:
            guias = algoritmos.poligono(puntos + ([self.cursor] if self.cursor else []), cerrar=False)
            if len(puntos) >= 3 and self.cursor is not None:
                curva = algoritmos.bezier_cubica(puntos[:3] + [self.cursor])
                return ("bezier", guias, curva, puntos + [self.cursor])
            return ("bezier_incompleto", guias, puntos)
        return None

    def _dibujar(self):
        self.interfaz.dibujar(
            self.herramienta,
            self.colores[self.herramienta],
            self.colores,
            len(self.figuras),
            self.coordenada_raton,
            cfg.INSTRUCCIONES[self.herramienta],
            self.animacion_activa,
            None if self.figura_animada is None else (
                self.indice_animacion, len(self.pixeles_animados)
            ),
            self.velocidad,
            self.animacion_pausada,
        )
        origen = cfg.ORIGEN_LIENZO
        self.pantalla.blit(self.lienzo, origen)
        previa = self._figura_previa()
        self.vista_previa.fill((0, 0, 0, 0))
        if isinstance(previa, Figura):
            self._pintar_pixeles(self.vista_previa, previa.pixeles(),
                                (70, 80, 95, 190))
        elif previa is not None:
            if previa[0] == "lineas":
                self._pintar_pixeles(self.vista_previa, previa[1], (70, 80, 95, 190))
            elif previa[0] == "bezier_incompleto":
                self._pintar_pixeles(self.vista_previa, previa[1], (100, 110, 125, 150))
                for punto in previa[2]:
                    self._pintar_pixeles(
                        self.vista_previa, algoritmos.circunferencia_bresenham(punto, 3),
                        (225, 70, 80, 220),
                    )
            else:
                _, guias, curva, controles = previa
                self._pintar_pixeles(self.vista_previa, guias, (100, 110, 125, 150))
                self._pintar_pixeles(self.vista_previa, curva, (70, 80, 95, 210))
                for punto in controles:
                    self._pintar_pixeles(
                        self.vista_previa, algoritmos.circunferencia_bresenham(punto, 3),
                        (225, 70, 80, 220),
                    )
        self.pantalla.blit(self.vista_previa, origen)
        self._dibujar_borde_lienzo()
        if self.mensaje:
            imagen = self.interfaz.fuente_pequena.render(self.mensaje, True, (255, 220, 100))
            self.pantalla.blit(imagen, (14, cfg.ALTO_VENTANA - 18))
        pygame.display.flip()

    def _dibujar_borde_lienzo(self):
        x, y = cfg.ORIGEN_LIENZO
        ancho, alto = cfg.ANCHO_LIENZO, cfg.ALTO_LIENZO
        esquinas = [(x, y), (x + ancho - 1, y), (x + ancho - 1, y + alto - 1),
                    (x, y + alto - 1)]
        for indice in range(4):
            self._pintar_pixeles(
                self.pantalla,
                algoritmos.linea_bresenham(esquinas[indice], esquinas[(indice + 1) % 4]),
                cfg.COLOR_BORDE,
            )
