# Manual de usuario

## Instalación e inicio

Desde una terminal de Windows situada en la carpeta `proyecto2`, ejecuta:

```powershell
python -m pip install -r requirements.txt
python main.py
```

## Interfaz

- **Barra superior:** limpiar, deshacer, rehacer, guardar el PNG y activar el
  modo animado.
- **Panel izquierdo:** selecciona una de las ocho herramientas con un clic o
  con las teclas `1` a `8`.
- **Lienzo central:** superficie blanca para dibujar; sus coordenadas empiezan
  en (0, 0) en la esquina superior izquierda.
- **Panel derecho:** paleta, campos RGB y controles de velocidad/pausa.
- **Barra inferior:** herramienta, algoritmo, color, coordenadas, cantidad de
  figuras e instrucciones.

## Dibujar figuras

1. **DDA y Bresenham:** pulsa y arrastra entre los extremos de la línea. Cambia
   de herramienta para comparar los algoritmos.
2. **Circunferencia:** pulsa en el centro y arrastra hasta definir el radio.
3. **Elipse:** arrastra entre dos esquinas opuestas de su rectángulo delimitador.
4. **Triángulo:** haz tres clics para definir sus vértices.
5. **Rectángulo:** arrastra entre dos esquinas opuestas; funciona en cualquier
   dirección.
6. **Polígono:** cada clic izquierdo agrega un vértice. Cierra con clic derecho
   o `Enter`; se necesitan tres puntos como mínimo.
7. **Bézier:** haz cuatro clics para P0, P1, P2 y P3. Durante la construcción se
   muestran los puntos y las líneas auxiliares.

Usa `Esc` para cancelar una construcción incompleta. Cambiar de herramienta
también la cancela sin afectar figuras confirmadas.

## Colores y animación

Selecciona un color de la paleta. Para especificar uno, haz clic en un campo
R, G o B, escribe un número entre 0 y 255 y pulsa `Enter`. Se conserva un color
independiente para cada herramienta.

Activa **Animación** o pulsa `A` antes de dibujar. Los botones `-` y `+` ajustan
los píxeles dibujados por fotograma. Pausa o continúa con el botón **Pausa** o
con la barra espaciadora. `Esc` cancela la animación; no bloquea la ventana.

## Guardado e historial

**Guardar PNG** o `Ctrl+S` escribe `dibujo.png` junto a `main.py` y reemplaza el
archivo si ya existe. **Deshacer**, **Rehacer**, `Ctrl+Z` y `Ctrl+Y` operan sobre
figuras confirmadas. **Limpiar** o `C` elimina todas las figuras y vacía el
historial. El guardado/exportación es del lienzo, sin los controles de la UI.

## Lista de pruebas manuales

- Probar cada herramienta y sus instrucciones, iconos y atajos.
- Dibujar arrastrando de izquierda a derecha y de derecha a izquierda.
- Comprobar el color por paleta y por campos RGB, y cambiar de herramienta.
- Dibujar en modo inmediato y animado; ajustar velocidad, pausar, continuar y
  cancelar.
- Cerrar polígonos con clic derecho y `Enter`; comprobar rechazo con menos de
  tres vértices.
- Cambiar herramienta o pulsar `Esc` durante una construcción.
- Deshacer y rehacer varios trazos, y comprobar que el lienzo se actualiza.
- Limpiar durante una animación y dibujar de nuevo.
- Guardar y abrir el PNG resultante para comprobar sus dimensiones y contenido.
