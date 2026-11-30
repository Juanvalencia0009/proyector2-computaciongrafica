# Diseño de la interfaz

La ventana de 1200 × 800 píxeles mantiene una composición constante: barra
superior de 58 px, barra de estado de 72 px y, entre ellas, panel de herramientas
de 170 px, lienzo blanco de 820 × 670 px y panel de color de 210 px.

```text
┌────────────────────────────── Barra superior ────────────────────────────┐
├──────────────┬──────────────────────────────────────────┬─────────────────┤
│ Herramientas │                                          │ Paleta RGB      │
│ 1. DDA       │                                          │ Muestra color   │
│ 2. Bresenham │                Lienzo                    │ Velocidad       │
│ 3. Círculo   │              820 × 670                   │ Pausa / seguir  │
│ 4. Elipse    │                                          │ Progreso        │
│ 5. Triángulo │                                          │                 │
│ 6. Rectángulo│                                          │                 │
│ 7. Polígono  │                                          │                 │
│ 8. Bézier    │                                          │                 │
├──────────────┴──────────────────────────────────────────┴─────────────────┤
│ Estado: herramienta, algoritmo, color, coordenadas, figuras e instrucciones│
└───────────────────────────────────────────────────────────────────────────┘
```

La barra superior contiene limpiar, deshacer, rehacer, guardar y el interruptor
de animación. La selección de herramienta se resalta en el lateral izquierdo.
Los controles del panel derecho actualizan únicamente el color de la herramienta
activa y no modifican figuras ya almacenadas.

El lienzo y la interfaz son regiones independientes: los clics sobre controles
no crean figuras. La previsualización se compone sobre una capa temporal y no
altera el contenido permanente hasta confirmar la figura.
