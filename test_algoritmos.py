"""Pruebas unitarias de rasterización sin dependencias externas."""

import unittest

import algoritmos


class PruebasLineas(unittest.TestCase):
    def test_extremos_y_punto_degenerado(self):
        for algoritmo in (algoritmos.linea_dda, algoritmos.linea_bresenham):
            self.assertEqual(algoritmo((2, 4), (2, 4)), [(2, 4)])
            resultado = algoritmo((1, 2), (9, 6))
            self.assertEqual(resultado[0], (1, 2))
            self.assertEqual(resultado[-1], (9, 6))

    def test_lineas_en_ocho_octantes_y_continuidad(self):
        inicio = (0, 0)
        finales = [(6, 2), (2, 6), (-2, 6), (-6, 2),
                   (-6, -2), (-2, -6), (2, -6), (6, -2)]
        for algoritmo in (algoritmos.linea_dda, algoritmos.linea_bresenham):
            for fin in finales:
                puntos = algoritmo(inicio, fin)
                self.assertEqual(puntos[0], inicio)
                self.assertEqual(puntos[-1], fin)
                for primero, segundo in zip(puntos, puntos[1:]):
                    self.assertLessEqual(max(abs(primero[0] - segundo[0]),
                                             abs(primero[1] - segundo[1])), 1)

    def test_lineas_vertical_horizontal_y_direccion_inversa(self):
        self.assertEqual(algoritmos.linea_bresenham((3, 0), (3, 4)),
                         [(3, y) for y in range(5)])
        self.assertEqual(algoritmos.linea_dda((4, 2), (0, 2)),
                         [(4, 2), (3, 2), (2, 2), (1, 2), (0, 2)])


class PruebasFiguras(unittest.TestCase):
    def test_simetria_circunferencia_y_radio_cero(self):
        centro = (10, 12)
        puntos = set(algoritmos.circunferencia_bresenham(centro, 7))
        for x, y in puntos:
            dx, dy = x - centro[0], y - centro[1]
            self.assertIn((centro[0] - dx, y), puntos)
            self.assertIn((x, centro[1] - dy), puntos)
            self.assertIn((centro[0] + dy, centro[1] + dx), puntos)
        self.assertEqual(algoritmos.circunferencia_bresenham(centro, 0), [centro])

    def test_simetria_y_casos_degenerados_de_elipse(self):
        centro = (20, 15)
        puntos = set(algoritmos.elipse_punto_medio(centro, 8, 4))
        for x, y in puntos:
            self.assertIn((2 * centro[0] - x, y), puntos)
            self.assertIn((x, 2 * centro[1] - y), puntos)
        self.assertEqual(algoritmos.elipse_punto_medio(centro, 0, 2),
                         [(20, 13), (20, 14), (20, 15), (20, 16), (20, 17)])
        self.assertEqual(algoritmos.elipse_punto_medio(centro, 0, 0), [centro])

    def test_poligono_cerrado_y_rectangulo(self):
        vertices = [(0, 0), (4, 0), (4, 3)]
        pixeles = set(algoritmos.poligono(vertices))
        self.assertIn((0, 0), pixeles)
        self.assertIn((2, 2), pixeles)
        self.assertIn((4, 3), pixeles)
        rect = set(algoritmos.rectangulo((5, 6), (1, 2)))
        for punto in ((1, 2), (5, 2), (5, 6), (1, 6)):
            self.assertIn(punto, rect)
        with self.assertRaises(ValueError):
            algoritmos.triangulo(vertices[:2])

    def test_bezier_extremos_degenerados_e_interos(self):
        controles = [(2, 3), (2, 3), (8, 9), (12, 4)]
        puntos = algoritmos.bezier_cubica(controles)
        self.assertEqual(puntos[0], controles[0])
        self.assertEqual(puntos[-1], controles[-1])
        self.assertTrue(all(isinstance(valor, int) for p in puntos for valor in p))
        self.assertEqual(algoritmos.bezier_cubica([(1, 1)] * 4), [(1, 1)])

    def test_validacion_de_radio(self):
        with self.assertRaises(ValueError):
            algoritmos.circunferencia_bresenham((0, 0), -1)
        with self.assertRaises(ValueError):
            algoritmos.elipse_punto_medio((0, 0), 2, -1)

    def test_todos_los_algoritmos_devuelven_coordenadas_enteras(self):
        listas = [
            algoritmos.linea_dda((1, 2), (8, 6)),
            algoritmos.linea_bresenham((1, 2), (8, 6)),
            algoritmos.circunferencia_bresenham((5, 5), 3),
            algoritmos.elipse_punto_medio((5, 5), 4, 2),
            algoritmos.triangulo([(0, 0), (3, 0), (2, 4)]),
            algoritmos.rectangulo((1, 1), (5, 4)),
            algoritmos.poligono([(0, 0), (2, 1), (1, 4)]),
            algoritmos.bezier_cubica([(0, 0), (1, 4), (5, 3), (6, 0)]),
        ]
        for puntos in listas:
            self.assertTrue(all(isinstance(coordenada, int)
                                for punto in puntos for coordenada in punto))


if __name__ == "__main__":
    unittest.main()
