# H2.1 «Nitidez»: implementación

Estado: **implementado en `feature/phase-2-h21-nitidez`, pendiente de
aprobación.** El estilo predeterminado sigue siendo `classic`; el nuevo se
prueba con `--style hera`.

## Qué hace

Tres cambios, solo en el estilo `hera`:

1. **Densidad adaptativa.** Tallos, hojas, papel y lazo se muestrean con más
   puntos en terminales grandes (`build_scene(density=k)`). Las cabezas de
   flor, la paniculata y los destellos no se tocan: mismas posiciones, tamaños
   y giros.
2. **Relleno de huecos.** Una celda vacía entre dos celdas de la misma
   superficie (izquierda y derecha, arriba y abajo, o en diagonal), a
   profundidad parecida (< 0,12), toma su aspecto un poco más oscuro (−0,08 de
   brillo). Se aplica antes de dibujar flores, partículas y texto, que nunca se
   tocan. Los tallos tienen su propia lista de color (`STEM_GREENS`, los mismos
   colores) y nunca inician un relleno, así que siguen viéndose separados. Los
   rellenos no se encadenan.
3. **Redondeo con `floor`** al proyectar: la corrección que `--fixes` ya
   ofrecía en `classic`. Los corazones conservan su comportamiento original.

Además, al arrancar, `hera` **precarga los cuatro escalones de densidad** y sus
umbrales de introducción (unos 40 ms en Python 3.13 y 70 ms en 3.9, una sola
vez, antes del primer frame). Así, redimensionar la terminal nunca detiene un
frame para reconstruir el ramo.

`classic` no cambia: los tests anteriores pasan con él, incluida la
equivalencia byte a byte con la Fase 1.5 y con el original.

## Configuración final (aprobada)

| 80×30 | 120×40 | 160×50 | 200×60 | 240×70 | 300×90 | mayor |
| --- | --- | --- | --- | --- | --- | --- |
| ×1 | ×1 | ×1,25 | ×1,25 | ×1,5 | ×1,75 | ×1,75 |

La densidad se elige con umbrales sobre la escala de la vista
(`math3d.Viewport.scale`), situados a medio camino entre los tamaños
evaluados: ×1,25 desde 28,3, ×1,5 desde 42,1 y ×1,75 desde 52,4
(`style.DENSITY_STEPS`). Una regla lineal única no reproducía esta tabla con
margen.

### Criterios aprobados

1. Huecos en superficies ≤ 0,6 % en todos los tamaños.
2. Todos los frames por debajo de 41,7 ms (24 FPS) en Python 3.9 y 3.13. El
   incremento porcentual frente a `classic` puede superar el 30 % si se respeta
   ese presupuesto y no hay pausas perceptibles.
3. Continuidad sin jitter adicional ni cambios perceptibles en el contorno del
   ramo.
4. `classic` idéntico byte a byte a la Fase 1.5.

## Resultados (código definitivo)

Detalle en `benchmark-py313.md` y `benchmark-py39.md`
(`python3 tools/benchmark_h21.py`): 14 instantes a lo largo de más de una
vuelta, mediana de 7 ejecuciones alternadas.

| Tamaño | Densidad | Huecos en superficies | Celdas | ms 3.13 (vs classic) | ms 3.9.6 (vs classic) |
| --- | --- | --- | --- | --- | --- |
| 80×30 | ×1 | 0,37 % → **0,32 %** | 479 → 480 | 4,3 → 2,7 (−36 %) | 9,4 → 5,3 (−43 %) |
| 120×40 | ×1 | 0,50 % → **0,30 %** | 859 → 863 | 4,6 → 3,3 (−28 %) | 10,0 → 6,3 (−36 %) |
| 160×50 | ×1,25 | 1,59 % → **0,39 %** | 1.332 → 1.352 | 5,0 → 4,9 (−2 %) | 10,5 → 9,3 (−12 %) |
| 200×60 | ×1,25 | 2,50 % → **0,60 %** | 1.886 → 1.943 | 5,5 → 5,7 (+4 %) | 13,6 → 12,1 (−11 %) |
| 240×70 | ×1,5 | 3,49 % → **0,45 %** | 2.510 → 2.643 | 6,0 → 7,9 (+32 %) | 11,9 → 15,3 (+29 %) |
| 300×90 | ×1,75 | 4,32 % → **0,56 %** | 3.943 → 4.355 | 7,3 → 11,5 (+57 %) | 14,1 → 22,1 (+57 %) |

Los seis tamaños cumplen el objetivo de huecos. Las celdas ocupadas suben como
mucho un 10,5 % (300×90), sin saturar.

### Presupuesto por frame (24 FPS = 41,7 ms)

Ejecución completa: introducción «Florecer» y una vuelta, 324 frames a 24 FPS,
con corazones. Resultados de `hera`:

| Tamaño | p99 3.13 | p99 3.9.6 | Frame tras redimensionar 3.13 / 3.9.6 |
| --- | --- | --- | --- |
| 80×30 | 3,5 | 6,7 | 3,1 / 5,2 |
| 120×40 | 4,2 | 6,6 | 8,3 / 6,2 |
| 160×50 | 17,0 | 10,3 | 5,3 / 8,9 |
| 200×60 | 6,9 | 11,6 | 5,7 / 10,3 |
| 240×70 | 13,2 | 24,7 | 8,4 / 14,5 |
| 300×90 | 12,9 | 28,6 | 12,1 / 31,3 |

- **Régimen normal:** todo dentro del presupuesto. El peor p99 es 28,6 ms (300×90, Python 3.9.6).
- **Redimensionar:** gracias a la precarga, el frame siguiente solo vuelve a
  dibujar: como mucho 31,3 ms. Sin precarga, la reconstrucción costaba hasta
  67,7 ms a 300×90 en 3.9.6. Esa era la única pausa determinista, y queda
  eliminada.
- **Valores atípicos aislados:** aparecen frames sueltos por encima de 41,7 ms
  en **ambos estilos**, también en `classic` (hasta 74 y 93 ms en algunas
  ejecuciones). Son ambientales: planificación del sistema operativo y, en
  Python 3.9, el recolector de basura. Con el recolector desactivado,
  desaparecen en 3.9, y en 3.13 aparecían igual con él desactivado. Afectan a
  menos del 0,2 % de los frames y no los introduce H2.1. Probé `gc.freeze()` y
  no los reduce de forma consistente, así que no se incluye.

### Compromisos de rendimiento asumidos

- A 240×70 y 300×90 el coste por frame sube un +29–32 % y un +57 % respecto a
  `classic`, a cambio de pasar de 3,5–4,3 % a 0,45–0,56 % de huecos. Se acepta
  porque el tiempo absoluto se mantiene muy por debajo de 41,7 ms.
- Hasta 200×60, `hera` cuesta lo mismo o menos que `classic`, gracias a la
  proyección en línea y al descarte temprano de puntos ocultos.
- Arranque: unos 40–70 ms más de preparación, una vez.

## Archivos

| Archivo | Cambio |
| --- | --- |
| `bouquet/style.py` (nuevo) | Estilos `classic` y `hera`, tabla de densidades |
| `bouquet/scene.py` | Parámetro `density`; con 1,0 la escena es exactamente la original |
| `bouquet/palette.py` | `STEM_GREENS` (copia de `GREENS`) |
| `bouquet/render.py` | Camino `hera`: proyección en línea, descarte temprano, relleno de huecos |
| `bouquet/app.py` | `Scenes`: escena e introducción por escalón, precarga |
| `bouquet/config.py`, `bouquet/cli.py` | `style` / `--style {classic,hera}` (por defecto `classic`) |
| `tests/test_h21.py` (nuevo) | 20 tests |
| `tools/benchmark_h21.py`, `tools/h21_docs.py` (nuevos) | Mediciones y páginas de comparación |

## Verificación

- **Fidelidad al prototipo aprobado:** el render `hera` es byte a byte igual al
  prototipo (comprobado con la regla de densidad anterior, en 336 frames). Hay
  una excepción, a favor de la implementación: el prototipo reconocía los
  tallos por su tono y, durante la introducción, los rellenaba. Las
  optimizaciones posteriores mantienen la salida byte a byte idéntica.
- **Tests:** 94 en total, en Python 3.9.6 y 3.13. Los de H2.1 cubren:
  - la tabla de densidades;
  - que solo se remuestrean las superficies;
  - la regla de relleno, con escenas sintéticas;
  - huecos ≤ 0,6 % en los seis tamaños;
  - que el ramo no se satura;
  - que el contorno no se mueve;
  - que no hay más jitter que en `classic`;
  - que las flores y el texto no cambian;
  - la continuidad con la introducción;
  - el redimensionado y la precarga;
  - `--once`.
- **El ramo no se desplaza:** su contorno es idéntico al de `classic`, celda a
  celda, en todos los tamaños e instantes. El centro de masa sí puede moverse
  hasta ~1 celda a 300×90, porque el relleno añade peso al papel y a las hojas,
  pero el ramo no se mueve: el paso del centro de un frame a otro no es mayor
  que en `classic`.

## Material de revisión

- `comparison.html`: `classic` frente a `hera` en los seis tamaños (huecos en
  rojo, celdas ganadas en verde) y ampliaciones a 200×60 y 300×90.
- `animation.html`: reproductor A/B sincronizado a 200×60 y 300×90
  (introducción y una vuelta a 24 FPS). Admite `#300x90,t=7,b` en la URL.
- En la terminal: `python3 bouquet3d.py --style hera` (y `--style classic`
  para comparar).
