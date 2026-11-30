"""Modelo de las figuras que el usuario puede almacenar en el lienzo."""

from dataclasses import dataclass

import algoritmos

Color = tuple[int, int, int]
Punto = tuple[int, int]


@dataclass(frozen=True)
class Figura:
    """Datos mínimos para reconstruir una figura confirmada.

    Attributes:
        tipo: Identificador de la herramienta que creó la figura.
        puntos: Puntos de control o vértices expresados en coordenadas del lienzo.
        color: Color RGB inmutable de la figura.
        algoritmo: Nombre legible del algoritmo aplicado.
    """

    tipo: str
    puntos: tuple[Punto, ...]
    color: Color
    algoritmo: str

    def pixeles(self) -> list[Punto]:
        """Genera los píxeles de esta figura a partir de sus datos."""
        if self.tipo == "dda":
            return algoritmos.linea_dda(*self.puntos)
        if self.tipo == "bresenham":
            return algoritmos.linea_bresenham(*self.puntos)
        if self.tipo == "circunferencia":
            centro, borde = self.puntos
            radio = round(((borde[0] - centro[0]) ** 2 + (borde[1] - centro[1]) ** 2) ** 0.5)
            return algoritmos.circunferencia_bresenham(centro, radio)
        if self.tipo == "elipse":
            primero, segundo = self.puntos
            centro = ((primero[0] + segundo[0]) // 2, (primero[1] + segundo[1]) // 2)
            return algoritmos.elipse_punto_medio(
                centro, abs(segundo[0] - primero[0]) // 2, abs(segundo[1] - primero[1]) // 2
            )
        if self.tipo == "triangulo":
            return algoritmos.triangulo(self.puntos)
        if self.tipo == "rectangulo":
            return algoritmos.rectangulo(*self.puntos)
        if self.tipo == "poligono":
            return algoritmos.poligono(self.puntos)
        if self.tipo == "bezier":
            return algoritmos.bezier_cubica(self.puntos)
        raise ValueError("Tipo de figura desconocido: {}".format(self.tipo))
