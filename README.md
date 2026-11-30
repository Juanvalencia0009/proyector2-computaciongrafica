# Graficador 2D

Aplicación educativa de escritorio hecha con Python y Pygame. Permite crear y
manipular figuras en un lienzo mediante algoritmos clásicos implementados con
cálculos matemáticos y píxeles individuales.

## Objetivos y características

- Comparar las rasterizaciones de línea DDA y Bresenham.
- Dibujar circunferencias con Bresenham y elipses con punto medio.
- Construir triángulos, rectángulos y polígonos a partir de clics.
- Generar curvas Bézier cúbicas con cuatro puntos de control.
- Elegir colores por herramienta, utilizar una paleta y editar valores RGB.
- Deshacer, rehacer, limpiar y guardar el contenido del lienzo como PNG.
- Visualizar las figuras progresivamente, ajustar la velocidad y pausar o
  cancelar la animación.

Los algoritmos están en `algoritmos.py` y no dependen de Pygame. La aplicación
usa `Surface.set_at()` para pintar sus píxeles; no usa `pygame.draw`, `gfxdraw`
ni una biblioteca externa de rasterización.

## Estructura

```text
proyecto2/
├── algoritmos.py
├── configuracion.py
├── figuras.py
├── graficador.py
├── interfaz.py
├── main.py
├── proyecto2.py
├── requirements.txt
├── tests/
│   └── test_algoritmos.py
└── docs/
    ├── diseno_interfaz.md
    ├── manual_usuario.md
    ├── documentacion_tecnica.md
    └── guion_video.md
```

## Instalación y ejecución

Abra una terminal en esta carpeta y ejecute:

```powershell
python -m pip install -r requirements.txt
python main.py
```

`proyecto2.py` también se mantiene como entrada alternativa. Al pulsar
**Guardar PNG**, se crea o reemplaza `dibujo.png` en esta carpeta.

## Herramientas y controles

| Tecla | Herramienta |
|---|---|
| `1` | Línea DDA |
| `2` | Línea Bresenham |
| `3` | Circunferencia |
| `4` | Elipse |
| `5` | Triángulo |
| `6` | Rectángulo |
| `7` | Polígono |
| `8` | Curva Bézier |
| `Clic y arrastre` | Línea, circunferencia, elipse y rectángulo |
| `Clic` (3 veces) | Triángulo |
| `Clic` (4 veces) | Bézier: P0, P1, P2, P3 |
| `Clic` / `clic derecho` | Añadir / cerrar polígono |
| `Enter` | Cerrar polígono |
| `Esc` | Cancelar la construcción actual o animación |
| `A` | Activar o desactivar el dibujo animado |
| `Espacio` | Pausar o continuar una animación |
| `C` | Limpiar el lienzo |
| `Ctrl+Z` / `Ctrl+Y` | Deshacer / rehacer |
| `Ctrl+S` | Guardar PNG |

El panel derecho permite elegir un color para la herramienta activa. Para un
color personalizado, pulsa uno de los campos R, G o B, escribe un valor entre
0 y 255 y confirma con `Enter`. Cada herramienta conserva su color para los
siguientes trazos; los ya confirmados no cambian.

## Pruebas

Ejecuta las pruebas de algoritmos con la biblioteca estándar:

```powershell
python -m unittest discover -s tests
```

Las pruebas manuales de interfaz y los detalles de instalación están en
[`docs/manual_usuario.md`](docs/manual_usuario.md).
