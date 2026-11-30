"""Algoritmos matemáticos de rasterización, independientes de Pygame."""

from math import hypot
from typing import Iterable, Sequence

Punto = tuple[int, int]


def _punto_entero(punto: Sequence[int | float]) -> Punto:
    if len(punto) != 2:
        raise ValueError("Cada punto debe tener exactamente dos coordenadas.")
    return int(round(punto[0])), int(round(punto[1]))


def _unicos(puntos: Iterable[Punto]) -> list[Punto]:
    resultado = []
    vistos = set()
    for punto in puntos:
        if punto not in vistos:
            vistos.add(punto)
            resultado.append(punto)
    return resultado


def linea_dda(inicio: Sequence[int | float], fin: Sequence[int | float]) -> list[Punto]:
    """Calcula los píxeles de una línea con DDA.

    Args:
        inicio: Coordenadas del primer extremo.
        fin: Coordenadas del segundo extremo.

    Returns:
        Lista ordenada de coordenadas enteras, incluidos ambos extremos.
    """
    x0, y0 = _punto_entero(inicio)
    x1, y1 = _punto_entero(fin)
    dx, dy = x1 - x0, y1 - y0
    pasos = max(abs(dx), abs(dy))
    if pasos == 0:
        return [(x0, y0)]

    incremento_x = dx / pasos
    incremento_y = dy / pasos
    x, y = float(x0), float(y0)
    pixeles = []
    for _ in range(pasos + 1):
        pixeles.append((int(round(x)), int(round(y))))
        x += incremento_x
        y += incremento_y
    return _unicos(pixeles)


def linea_bresenham(inicio: Sequence[int | float], fin: Sequence[int | float]) -> list[Punto]:
    """Calcula una línea en los ocho octantes con Bresenham entero.

    Args:
        inicio: Coordenadas del primer extremo.
        fin: Coordenadas del segundo extremo.

    Returns:
        Lista ordenada de píxeles que conecta ambos extremos.
    """
    x0, y0 = _punto_entero(inicio)
    x1, y1 = _punto_entero(fin)
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    paso_x = 1 if x0 < x1 else -1
    paso_y = 1 if y0 < y1 else -1
    error = dx - dy
    pixeles = []

    while True:
        pixeles.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        doble_error = 2 * error
        if doble_error > -dy:
            error -= dy
            x0 += paso_x
        if doble_error < dx:
            error += dx
            y0 += paso_y
    return pixeles


def circunferencia_bresenham(centro: Sequence[int | float], radio: int | float) -> list[Punto]:
    """Rasteriza una circunferencia mediante punto medio y simetría octal.

    Args:
        centro: Centro de la circunferencia.
        radio: Radio no negativo.

    Returns:
        Lista de píxeles enteros de la circunferencia.
    """
    cx, cy = _punto_entero(centro)
    r = int(round(radio))
    if r < 0:
        raise ValueError("El radio no puede ser negativo.")
    if r == 0:
        return [(cx, cy)]

    x, y = 0, r
    decision = 3 - 2 * r
    pixeles = []
    while x <= y:
        pixeles.extend(
            [
                (cx + x, cy + y), (cx - x, cy + y),
                (cx + x, cy - y), (cx - x, cy - y),
                (cx + y, cy + x), (cx - y, cy + x),
                (cx + y, cy - x), (cx - y, cy - x),
            ]
        )
        if decision < 0:
            decision += 4 * x + 6
        else:
            decision += 4 * (x - y) + 10
            y -= 1
        x += 1
    return _unicos(pixeles)


def elipse_punto_medio(centro: Sequence[int | float], radio_x: int | float,
                       radio_y: int | float) -> list[Punto]:
    """Rasteriza una elipse por regiones usando el algoritmo del punto medio.

    Args:
        centro: Centro de la elipse.
        radio_x: Semieje horizontal no negativo.
        radio_y: Semieje vertical no negativo.

    Returns:
        Lista de píxeles enteros con simetría en los cuatro cuadrantes.
    """
    cx, cy = _punto_entero(centro)
    rx, ry = int(round(radio_x)), int(round(radio_y))
    if rx < 0 or ry < 0:
        raise ValueError("Los semiejes no pueden ser negativos.")
    if rx == 0 and ry == 0:
        return [(cx, cy)]
    if rx == 0:
        return linea_bresenham((cx, cy - ry), (cx, cy + ry))
    if ry == 0:
        return linea_bresenham((cx - rx, cy), (cx + rx, cy))

    rx2, ry2 = rx * rx, ry * ry
    x, y = 0, ry
    dx, dy = 0, 2 * rx2 * y
    pixeles = []

    def agregar_simetria(px: int, py: int) -> None:
        pixeles.extend(
            [(cx + px, cy + py), (cx - px, cy + py),
             (cx + px, cy - py), (cx - px, cy - py)]
        )

    decision_1 = ry2 - rx2 * ry + 0.25 * rx2
    while dx < dy:
        agregar_simetria(x, y)
        x += 1
        dx += 2 * ry2
        if decision_1 < 0:
            decision_1 += dx + ry2
        else:
            y -= 1
            dy -= 2 * rx2
            decision_1 += dx - dy + ry2

    decision_2 = (
        ry2 * (x + 0.5) ** 2
        + rx2 * (y - 1) ** 2
        - rx2 * ry2
    )
    while y >= 0:
        agregar_simetria(x, y)
        y -= 1
        dy -= 2 * rx2
        if decision_2 > 0:
            decision_2 += rx2 - dy
        else:
            x += 1
            dx += 2 * ry2
            decision_2 += dx - dy + rx2
    return _unicos(pixeles)


def triangulo(vertices: Sequence[Sequence[int | float]]) -> list[Punto]:
    """Une tres vértices mediante Bresenham y cierra el triángulo."""
    if len(vertices) != 3:
        raise ValueError("Un triángulo requiere exactamente tres vértices.")
    return poligono(vertices, cerrar=True)


def rectangulo(esquina_1: Sequence[int | float],
               esquina_2: Sequence[int | float]) -> list[Punto]:
    """Rasteriza un rectángulo a partir de dos esquinas opuestas."""
    x1, y1 = _punto_entero(esquina_1)
    x2, y2 = _punto_entero(esquina_2)
    return poligono([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], cerrar=True)


def poligono(vertices: Sequence[Sequence[int | float]], cerrar: bool = True) -> list[Punto]:
    """Rasteriza segmentos consecutivos de un polígono.

    Args:
        vertices: Lista ordenada de vértices.
        cerrar: Conecta el último vértice con el primero si es verdadero.

    Returns:
        Lista de píxeles sin duplicados.
    """
    puntos = [_punto_entero(punto) for punto in vertices]
    if len(puntos) < 2:
        return puntos.copy()
    resultado = []
    cantidad_lados = len(puntos) if cerrar else len(puntos) - 1
    for indice in range(cantidad_lados):
        resultado.extend(linea_bresenham(puntos[indice], puntos[(indice + 1) % len(puntos)]))
    return _unicos(resultado)


def bezier_cubica(controles: Sequence[Sequence[int | float]],
                   pasos: int | None = None) -> list[Punto]:
    """Calcula una Bézier cúbica y conecta muestras consecutivas con Bresenham.

    Args:
        controles: Los cuatro puntos P0, P1, P2 y P3.
        pasos: Cantidad opcional de intervalos del parámetro.

    Returns:
        Lista de píxeles enteros desde P0 hasta P3.
    """
    if len(controles) != 4:
        raise ValueError("Una Bézier cúbica requiere exactamente cuatro puntos.")
    puntos = [_punto_entero(punto) for punto in controles]
    if pasos is None:
        longitud = max(
            hypot(puntos[i + 1][0] - puntos[i][0], puntos[i + 1][1] - puntos[i][1])
            for i in range(3)
        )
        pasos = max(1, int(longitud * 2))
    if pasos < 1:
        raise ValueError("La cantidad de pasos debe ser positiva.")

    p0, p1, p2, p3 = puntos
    muestras = []
    for indice in range(pasos + 1):
        t = indice / pasos
        u = 1 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        muestras.append((int(round(x)), int(round(y))))

    resultado = []
    for indice in range(len(muestras) - 1):
        resultado.extend(linea_bresenham(muestras[indice], muestras[indice + 1]))
    resultado.append(puntos[-1])
    return _unicos(resultado)
