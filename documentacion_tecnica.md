# Documentación técnica

## Arquitectura

- `main.py`: inicializa y ejecuta `Graficador`.
- `configuracion.py`: dimensiones, paleta, colores iniciales, nombres e
  instrucciones de las herramientas.
- `algoritmos.py`: cálculos de rasterización y devuelve coordenadas de píxeles;
  no importa Pygame.
- `figuras.py`: dataclass inmutable que conserva tipo, puntos, color y algoritmo
  para reconstruir una figura.
- `interfaz.py`: controles, iconos de píxeles, interacción con botones, paleta,
  edición RGB y barra de estado.
- `graficador.py`: ciclo de eventos, coordenadas, capas, historial, animación y
  guardado.

## Algoritmos

- **DDA:** calcula `pasos = max(|dx|, |dy|)`, incrementa x/y de forma constante
  y redondea cada muestra.
- **Bresenham para líneas:** mantiene un error entero y corrige x, y o ambos;
  la variante de dos ejes maneja los ocho octantes y cualquier orientación.
- **Circunferencia de Bresenham:** usa una decisión de punto medio, avanza por
  un octante y refleja cada punto en los ocho octantes.
- **Elipse de punto medio:** calcula dos regiones según las derivadas, actualiza
  la decisión de cada región y refleja puntos en cuatro cuadrantes. Los ejes
  nulos se resuelven como líneas o un único píxel.
- **Triángulo, rectángulo y polígono:** conectan vértices con la línea Bresenham;
  el último vértice se conecta con el primero para cerrar la figura.
- **Bézier cúbica:** muestrea la ecuación paramétrica en `[0, 1]` con más pasos
  según la distancia de control y rasteriza cada tramo entre muestras con
  Bresenham.

La aplicación pinta cada coordenada válida usando `Surface.set_at()`. No usa
funciones de rasterización gráficas predefinidas.

## Eventos, memoria e historial

Los clics se separan por regiones: los controles se procesan primero y solo los
eventos dentro del lienzo pueden comenzar figuras. Los puntos se almacenan en
coordenadas locales del lienzo, que se limitan antes de escribir en la superficie.

El lienzo permanente es una sola `Surface`. La previsualización usa una capa
temporal transparente, descartada en cada fotograma. Se guardan los parámetros
de cada figura, no una copia del lienzo por operación. En deshacer/rehacer se
reconstruye el lienzo recorriendo las figuras confirmadas.

La animación avanza desde el ciclo principal con el reloj de Pygame; dibuja un
número configurable de píxeles por fotograma y continúa procesando eventos. Una
figura se incorpora al historial al completar la animación. Cancelarla restaura
el lienzo desde las figuras confirmadas.

## Pruebas y limitaciones

`tests/test_algoritmos.py` prueba extremos, octantes, continuidad, simetría,
casos degenerados, cierre y extremos Bézier con `unittest`. Ejecuta
`python -m unittest discover -s tests` para obtener los resultados reales.

La exportación está configurada a una ruta fija `dibujo.png` en la carpeta del
proyecto; la aplicación no incluye selector de archivos. No se incluyen
capturas de pantalla ni resultados de pruebas no ejecutadas. El lienzo tiene
dimensiones fijas y recorta coordenadas que queden fuera de sus límites.
