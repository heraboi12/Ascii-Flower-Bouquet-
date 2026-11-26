# H2.3 «Movimiento»: implementación

Estado: **implementado en `feature/phase-2-h23-movimiento` (desde `eb565ec`,
H2.2 aprobado), pendiente de revisión.** El estilo predeterminado sigue siendo
`classic`; H2.3 forma parte de `--style hera`.

## Qué hace

Dos efectos muy sutiles (`bouquet/motion.py`), funciones puras del tiempo:

1. **Balanceo (brisa ligera).** Cada cabeza de flor recorre una pequeña elipse
   horizontal, con su propio periodo (3,2–4,8 s) y su propia fase, así que el
   ramo nunca se mueve al unísono. La amplitud en el mundo se calcula según la
   vista para que el desplazamiento en pantalla no pase de `SWAY_CELLS = 0,85`
   celdas en ningún tamaño; en la práctica, el máximo medido es **0,58 celdas**.
   El tallo acompaña a su flor con un peso que crece hacia la cabeza (curva
   cuadrática); la base, dentro del papel, no se mueve. Hojas, papel, lazo,
   paniculata y destellos no cambian.
2. **Respiración de los pétalos.** El radio de cada cabeza varía como mucho
   **±2,8 %** con un periodo propio de 4,5–6,5 s. Solo cambia el tamaño: la
   forma, la proporción y el número de pétalos son los mismos. Se usa 2,8 % y
   no 3 % porque la brisa acerca y aleja un poco cada flor; con ese margen, el
   tamaño visible nunca cambia más de un 3 %.

Los dos efectos **empiezan al terminar «Florecer» (3 s) y entran suavemente en
2 s**: la introducción es idéntica a la de H2.2 y el movimiento no arranca de
golpe.

## Archivos

| Archivo | Cambio |
| --- | --- |
| `bouquet/motion.py` (nuevo) | Envolvente, brisa, respiración, curvado de tallos |
| `bouquet/style.py` | `Style.sway`, `Style.breathing` (activados en `hera`) |
| `bouquet/render.py` | Aplica la brisa a cabezas y tallos y la respiración al radio (solo `hera`, después de la intro) |
| `tests/test_h23.py` (nuevo) | 12 tests |
| `tests/test_h21.py` | Tres tests de H2.1 sobre el ramo estático (contorno idéntico a `classic`, jitter, cabezas) usan ahora `hera` con el movimiento desactivado: siguen verificando lo que prometió H2.1; el movimiento tiene sus propios tests |
| `tools/benchmark_h23.py`, `tools/h23_docs.py` (nuevos) | Mediciones y páginas |

## Requisitos y resultados

| Requisito | Resultado |
| --- | --- |
| Desplazamiento máximo ±1 celda | Máx. 0,58 celdas en los seis tamaños (cota de diseño 0,85) |
| Periodo 3–5 s, fase distinta por flor | 3,2–4,8 s; 10 periodos y 10 fases distintos |
| Tallos coherentes | La punta se mueve con la cabeza, la base queda fija, curva monótona |
| Respiración ≤ ±3 %, continua, sin deformar | Tamaño visible ≤ 3 % (factor 2,8 %); misma proporción y mismos pétalos |
| Sin vibraciones ni saltos | Cambio máx. 0,044 celdas por frame; aceleración máx. 0,004 |
| Sin parpadeos | Parpadeos de 1 frame iguales a H2.2 (−5 % a +4 % según tamaño) |
| Contorno del ramo | Hasta 1 celda frente a H2.2; 2 celdas en un instante a 120×40 (brisa y respiración coinciden en el máximo) |
| Introducción intacta | Frames antes de 3 s idénticos byte a byte a H2.2; continuidad con `--no-intro` desde 2,8 s |
| `classic` byte a byte | Sí |
| Rendimiento razonable | +1,7 a +5,6 % sobre H2.2; todos los frames por debajo de 41,7 ms |

### Rendimiento (código definitivo)

Detalle en `benchmark-py313.md` y `benchmark-py39.md`
(`python3 tools/benchmark_h23.py`).

| Tamaño | ms H2.2 → H2.3 (3.13) | ms H2.2 → H2.3 (3.9.6) | p99 3.13 / 3.9.6 |
| --- | --- | --- | --- |
| 80×30 | 2,8 → 3,0 (+5,6 %) | 5,4 → 5,6 (+4,0 %) | 3,6 / 6,0 |
| 120×40 | 3,5 → 3,6 (+4,5 %) | 6,2 → 6,4 (+3,4 %) | 3,9 / 6,7 |
| 160×50 | 5,2 → 5,3 (+3,8 %) | 9,2 → 9,5 (+2,7 %) | 5,7 / 10,9 |
| 200×60 | 6,0 → 6,2 (+3,3 %) | 10,7 → 11,0 (+2,3 %) | 7,6 / 11,5 |
| 240×70 | 10,0 → 9,9 (−1,3 %) | 15,1 → 15,4 (+1,9 %) | 15,5 / 16,1 |
| 300×90 | 12,2 → 12,5 (+2,3 %) | 21,8 → 22,1 (+1,7 %) | 14,2 / 22,9 |

El coste viene de curvar los tallos (700–1.220 puntos por frame) y de los senos
de la brisa y la respiración. En una primera pasada de la medición en 3.9.6,
240×70 dio un p99 de 41,2 ms. Al repetirla dio 16,1 ms: era ruido del sistema
(en esa misma pasada H2.2 también salió más lento de lo habitual). Se documenta
la segunda.

## Material de revisión

- `comparison.html`: H2.2 frente a H2.3 en los seis tamaños y dos momentos de
  la brisa, con las celdas distintas resaltadas, y seis frames seguidos que
  muestran lo gradual del cambio. En una imagen fija el movimiento solo se ve
  como celdas sueltas; para juzgarlo, la animación.
- `animation.html`: `classic` / H2.2 / H2.3 sincronizados a 120×40 y 200×60
  (introducción y una vuelta y media, 16 s a 24 FPS). Admite
  `#200x60,t=8,h23` en la URL.
- En la terminal: `python3 bouquet3d.py --style hera`.
