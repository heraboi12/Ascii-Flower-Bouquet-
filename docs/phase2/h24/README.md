# H2.4 «Variedad»: implementación

Estado: **implementado en `feature/phase-2-h24-variedad` (desde `7581f2f`,
H2.3 aprobado), pendiente de revisión.** El estilo predeterminado sigue siendo
`classic`; H2.4 forma parte de `--style hera`. Es el último hito de desarrollo
antes de la revisión integral de la versión 1.0.

## Composición

| Antes (H2.3) | Ahora (H2.4) |
| --- | --- |
| 8 margaritas, 2 tulipanes | 6 margaritas, **2 rosas**, 2 tulipanes |
| — | **3 espigas de lavanda** |

- **Rosas** (`bouquet/flowers/rose.py`): ocupan el lugar de la margarita roja
  y de la segunda margarita rosa, con la misma posición, tamaño, giro y color.
  Se dibujan como el resto de cabezas, con una espiral de pétalos (bordes con
  los pasos oscuros de `+*#%`), un capullo central `@`/`o` y un contorno
  redondo de cinco lóbulos suaves. Son un 10 % más pequeñas que el hueco que
  ocupan porque, a diferencia de una margarita, no tienen huecos entre pétalos.
  Así se distinguen a simple vista sin dominar.
- **Lavanda** (`bouquet/scene.py`): tres espigas finas repartidas a 120°, que
  salen de entre las flores, se inclinan un poco hacia fuera y asoman
  ligeramente por encima de la cúpula (punta en y = 0,89, frente a 0,85 de la
  flor más alta). Cada espiga tiene un tallo verde y florecillas moradas en
  anillos alternos que se estrechan hacia la punta. Solo se dibuja la parte
  alta del tallo; más abajo queda oculto entre las flores.
- **Sin colores ni caracteres nuevos**: `LAVENDER` y `LAVENDER_STEM` son copias
  de `PURPLE` y `GREENS` (listas separadas para poder distinguirlas). Las rosas
  usan las rampas `RED` y `PINK`.
- La paniculata, los destellos, los corazones, «for you ♥» y `Hera.Boy` no
  cambian. Los tallos de las rosas son los mismos que tenían las margaritas.

## Integración con H2.1–H2.3

- **Rotación**: las rosas son cabezas como las demás; la lavanda son puntos 3D
  que giran con el ramo.
- **Densidad (H2.1)**: la lavanda se muestrea con la misma densidad adaptativa.
  El relleno de huecos no la toca, para que conserve su textura de
  florecillas.
- **Niebla (H2.2)**: la lavanda se atenúa con la distancia como el resto de
  superficies (una espiga al fondo se ve con `=:-` en vez de `+*`).
- **Movimiento (H2.3)**: las rosas se mecen y respiran como las demás cabezas.
  Las espigas se mecen con fase propia, curvándose más cuanto más altas; su
  base no se mueve.
- **Introducción**: rosas y lavanda florecen con el resto (la lavanda, por
  estar más alta, aparece hacia el final del crecimiento). Todo está en su
  estado final a los 2,8 s, y la continuidad con `--no-intro` se mantiene.

## Archivos

| Archivo | Cambio |
| --- | --- |
| `bouquet/flowers/rose.py` (nuevo) | Especie rosa |
| `bouquet/flowers/__init__.py` | Registra la rosa |
| `bouquet/palette.py` | `LAVENDER`, `LAVENDER_STEM`, `ROSE_SLOTS` |
| `bouquet/scene.py` | `build_scene(variety=...)`: rosas en dos huecos y espigas de lavanda (al final de la lista de puntos) |
| `bouquet/style.py` | `Style.variety` (activado en `hera`) |
| `bouquet/app.py` | `Scenes` construye la escena con la variedad del estilo |
| `bouquet/motion.py`, `bouquet/render.py` | Brisa para la lavanda; la lavanda queda fuera del relleno |
| `tests/test_h24.py` (nuevo) | 11 tests |
| `tests/test_engine.py`, `test_h21.py`, `test_h22.py`, `test_h23.py` | Ajustes de alcance (ver abajo) |
| `tools/benchmark_h24.py`, `tools/h24_docs.py` (nuevos) | Mediciones y páginas |

**Ajustes en tests anteriores**, todos para que cada uno siga verificando su
propio hito:

- `test_engine`: el registro de especies incluye ahora `rose`.
- `test_h21`: los tests del ramo estático usan `hera` sin movimiento **ni
  variedad**: el contorno y las cabezas de H2.1 se comparan con `classic`, y la
  lavanda cambia el contorno a propósito.
- `test_h22`: los huecos se miden sobre las superficies de H2.1 (tallos,
  hojas, papel, lazo); los huecos entre las florecillas de lavanda son su
  textura, como los de los pétalos.
- `test_h23`: «solo se mueven cabezas y tallos» admite también la lavanda.

## Resultados

| Requisito | Resultado |
| --- | --- |
| Rosas y lavanda; margaritas y tulipanes se mantienen | 6 margaritas + 2 rosas + 2 tulipanes + 3 espigas |
| Variedad sin saturar | Celdas del ramo +3,7 a +5,9 % frente a H2.3; puntos +6 % |
| Misma identidad: caracteres y paleta | Solo caracteres y códigos de color existentes |
| Integración con rotación, niebla y movimiento | Verificado en los tests (niebla en la lavanda, brisa con base fija, intro) |
| `classic` byte a byte | Sí |
| Rendimiento | +5,8 a +10,6 % frente a H2.3; todos los frames por debajo de 41,7 ms |

### Rendimiento (código definitivo)

Detalle en `benchmark-py313.md` y `benchmark-py39.md`
(`python3 tools/benchmark_h24.py`).

| Tamaño | Celdas H2.3 → H2.4 | ms H2.3 → H2.4 (3.13) | ms H2.3 → H2.4 (3.9.6) | p99 3.13 / 3.9.6 |
| --- | --- | --- | --- | --- |
| 80×30 | 451 → 477 (+5,9 %) | 3,2 → 3,6 (+10,6 %) | 5,7 → 6,2 (+8,5 %) | 5,1 / 9,7 |
| 120×40 | 828 → 866 (+4,7 %) | 3,8 → 4,2 (+9,4 %) | 7,2 → 7,8 (+8,2 %) | 5,3 / 7,9 |
| 160×50 | 1.318 → 1.377 (+4,5 %) | 5,5 → 6,0 (+8,7 %) | 9,6 → 10,4 (+8,6 %) | 6,8 / 12,2 |
| 200×60 | 1.907 → 1.982 (+3,9 %) | 6,3 → 6,9 (+8,8 %) | 11,1 → 12,0 (+8,1 %) | 7,2 / 13,0 |
| 240×70 | 2.613 → 2.717 (+4,0 %) | 8,9 → 9,6 (+7,5 %) | 15,9 → 16,9 (+5,8 %) | 13,4 / 25,6 |
| 300×90 | 4.334 → 4.493 (+3,7 %) | 12,7 → 13,7 (+7,4 %) | 23,6 → 25,1 (+6,6 %) | 19,8 / 31,2 |

Precarga al arrancar: 45 ms (3.13) y 78 ms (3.9.6), una vez. El coste viene de
los ~400–630 puntos de lavanda y de su curvado con la brisa; las rosas cuestan
lo mismo que las margaritas a las que sustituyen.

### Hallazgo para la revisión 1.0: huecos a 300×90

Al medir los huecos en superficies en otros instantes, 300×90 dio 0,67 %. Lo
investigué: **no lo causa H2.4 ni H2.3**. H2.2, H2.3 y H2.4 dan exactamente
las mismas cifras en los mismos instantes. Es una sensibilidad de la medición
de H2.1 al ángulo muestreado: con los 14 instantes originales sale 0,56 %, y
en una vuelta completa y densa (84 ángulos) sale **0,61 %**, una centésima por
encima del objetivo. Los demás tamaños quedan entre 0,27 y 0,56 %. H2.1 está
aprobado y congelado, así que no se toca aquí; queda anotado para la revisión
integral.

## Material de revisión

- `comparison.html`: rosa frente a margarita (dibujadas solas), ampliaciones
  de la parte superior del ramo, y `classic` / H2.3 / H2.4 en los seis tamaños.
- `animation.html`: las tres variantes sincronizadas a 120×40 y 200×60
  (introducción y una vuelta y media, 16 s a 24 FPS). Admite
  `#200x60,t=8,h24` en la URL.
- En la terminal: `python3 bouquet3d.py --style hera`.
