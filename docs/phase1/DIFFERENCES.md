# Fase 1: diferencias respecto al original

> **Nota (Hito 1.5).** Desde el hito «Florecer», la ejecución por defecto
> empieza con una introducción de unos 3 s que el original no tenía. Todo lo
> que sigue en este documento se refiere a `--no-intro`, el modo que se compara
> con el original. Desde 2,8 s, la salida con introducción es idéntica a la de
> `--no-intro` (ver [docs/intro/DESIGN.md](../intro/DESIGN.md)).

## Con la configuración por defecto: solo la firma

### Firma en pantalla: `Hera.Boy` (cambio solicitado)

La fila inferior mostraba `@alishsharma on tiktok!`; ahora muestra `Hera.Boy`.

| | Original | Ahora |
| --- | --- | --- |
| Texto | `@alishsharma on tiktok!` (23 caracteres) | `Hera.Boy` (8 caracteres) |
| Posición | Última fila, centrada | Igual |
| Color | 238 (gris oscuro discreto) | Igual |
| Tamaño del frame en bytes | | Igual: la fila se rellena con espacios hasta el ancho completo |
| Terminales estrechas | Se recortaba a partir de 23 columnas | Cabe entera desde el mínimo de 20 columnas |
| `--no-credit` | | Oculta la firma, igual que antes ocultaba el crédito |

Las celdas que cambian son solo las de esa fila, donde los dos textos no
coinciden: 19 celdas a 20 columnas y 22 a 80 o 120 columnas. La galería las
resalta.

La atribución al autor original se mantiene en `LICENSE`, `NOTICE.md`, el
README y el docstring del paquete. Esos archivos no se han tocado por este
cambio.

### Resto del frame: idéntico byte a byte

Fuera de la fila de la firma, `python3 bouquet3d.py` y `python3 -m bouquet`
escriben en stdout **exactamente los mismos bytes** que el script original. Lo
verifican `tests/test_equivalence.py` (frames a 5 tamaños, 24 FPS, ~3 minutos de
corazones, ajustes personalizados, bucle completo con redimensionados) y
`tools/gallery.py`. Los tests pasan la salida del original por `swap_signature`,
que reescribe solo la fila de la firma y falla si esa fila no tiene el aspecto
esperado. Además, `test_only_the_bottom_row_differs` comprueba sin ninguna
transformación que todas las demás filas coinciden.

Cambios de comportamiento que no alteran los frames por defecto:

| Cambio | Cuándo se nota | Motivo |
| --- | --- | --- |
| `import bouquet3d` ya no arranca la animación | Solo al importar el archivo desde otro código | Guardia `if __name__ == "__main__"`, necesaria para tests y reutilización |
| Aviso en **stderr** si stdout no es una terminal | `python3 bouquet3d.py > archivo` | Antes llenaba el archivo sin avisar; stdout sigue igual |
| `NO_COLOR` (variable de entorno) desactiva el color | Solo si tienes `NO_COLOR` definida | Estándar <https://no-color.org>; `--color 256` lo ignora |
| SIGTERM/SIGHUP restauran la terminal | `kill` o cerrar la ventana | Antes el cursor podía quedar oculto |
| Argumentos inválidos dan error (código 2) | p. ej. `--distance 1` | Con valores ≤ 1,3 la cámara queda dentro del ramo y la perspectiva se invierte |
| Mensajes con caracteres anchos (CJK, emoji) se centran por ancho real | Solo con mensajes así | Antes se descentraban y podían desbordar la línea |
| Se eliminó la rama `override == "P"` | Nunca: ningún punto la usaba | Código muerto |

## Con `--fixes` (opcional, desactivado por defecto)

Estas correcciones **sí cambian píxeles**, así que van detrás de un flag. La idea
es activarlas por defecto en la Fase 2, con tu aprobación.

1. **Redondeo con `floor` en vez de `int`** al proyectar puntos. `int()` trunca
   hacia cero, así que un punto en x = -0,5 caía en la columna 0 aunque está
   fuera de pantalla. Efecto medido sobre una vuelta completa (210 frames):

   | Tamaño | Frames con cambios | Celdas cambiadas en total |
   | --- | ---: | ---: |
   | 20x12 | 96 / 210 | 112 |
   | 40x14 | 0 / 210 | 0 |
   | 80x30 | 0 / 210 | 0 |
   | 120x40 | 25 / 210 | 25 |

   Todas las celdas cambiadas están en la **fila 0 o la columna 0** (lo
   comprueba `test_fixes_only_change_edge_cells`). Son destellos o puntos que
   antes "se pegaban" al borde.

2. **Corazones visibles desde el inicio.** En el original nacen con `y` en
   [1, 2), por debajo de la pantalla, así que los primeros tardan varios
   segundos en aparecer. Con `--fixes` nacen repartidos dentro de la pantalla.

La galería (`docs/phase1/gallery.html`, sección 2) resalta cada celda distinta.

## Diferencia de rendimiento

`build_scene()` tarda entre 1,3 y 1,8 ms más (se ejecuta **una vez** al arrancar),
porque los puntos ahora son `NamedTuple` con nombre en vez de tuplas anónimas.
El render por frame queda igual o ligeramente más rápido. Ver `benchmark-py313.md`
y `benchmark-py39.md`.
