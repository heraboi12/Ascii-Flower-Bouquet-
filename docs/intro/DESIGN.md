# Hito 1.5 «Florecer»: diseño de la introducción

## Objetivo

Una apertura de unos 3 segundos en la que el ramo **florece** en su sitio:
sutil, coherente con la estética ASCII/8-bit del original y sin elementos
nuevos. Está activada por defecto y se desactiva con `--no-intro` (o con
`"intro": false` en el archivo de configuración).

## Principios

1. **Nada nuevo en pantalla.** Se usan los mismos puntos, flores, caracteres
   (`.:-=+*%@#o·♥`) y colores. La introducción solo decide *qué se ve y con
   qué tamaño* en cada instante.
2. **Giro continuo.** El ramo gira a velocidad normal desde el primer frame.
   No hay arranque suave ni ajuste final, así que no puede haber saltos.
3. **Crecimiento orgánico, no diapositivas.** El frente de crecimiento sube
   desde los tallos con un desfase pequeño y distinto en cada punto, de modo que
   el borde es irregular. Los puntos recién aparecidos se dibujan con los pasos
   más oscuros de la rampa de sombreado ya existente y se aclaran al consolidarse.
4. **Discreción.** El mensaje se escribe sin cursor y la firma aparece en tres
   grises (235 → 236 → 238), sin pasar nunca del gris final.
5. **Determinista.** Todo es función pura del tiempo: mismos frames en cada
   ejecución, y por tanto tests y documentos reproducibles.

## Línea de tiempo

| Tiempo (s) | Qué ocurre |
| --- | --- |
| 0,00–0,80 | Un destello «semilla» parpadea al pie de los tallos: `·` `+` `*` `+` `·` (colores de los destellos actuales) |
| 0,35–2,15 | El ramo crece de abajo arriba (curva *smoothstep*). Banda de aparición atenuada: `EDGE_BAND = 0,10`, `EDGE_DIM = 0,6`; desfase por punto `±0,05` |
| ~0,9–2,0 | Cada flor se abre cuando el frente la alcanza, de abajo arriba, con un rebote del ~2–5 % (*ease-out-back*, intensidad 1,25) |
| ~1,0–2,0 | La paniculata se enciende a medida que el frente atraviesa la cúpula |
| 1,50–2,50 | El halo de destellos se enciende de uno en uno |
| 1,70–2,50 | «for you ♥» se escribe letra a letra, centrado desde el principio (no se desplaza) |
| 2,40–2,80 | `Hera.Boy` aparece en 235 → 236 → 238 |
| 2,80 | **Todo está en su estado final** (`SETTLED`) |
| 3,00 | Fin de la introducción (`DURATION`): el render vuelve al camino normal |

Las constantes están documentadas al principio de `bouquet/intro.py`.

## Arquitectura

| Archivo | Cambio |
| --- | --- |
| `bouquet/intro.py` (nuevo) | `Intro(scene)` calcula una vez los umbrales de cada elemento. `Intro.frame(t, len(message))` devuelve un `IntroFrame` (puntos visibles, escala de cada flor, paniculata y destellos encendidos, semilla, caracteres escritos, color de la firma), o `None` cuando la introducción ha terminado |
| `bouquet/render.py` | Parámetro opcional `intro=None`. Con `None`, el render es exactamente el de la Fase 1 (lo comprueban los tests de equivalencia) |
| `bouquet/app.py` | El bucle pide el `IntroFrame` de cada instante; al terminar la introducción deja de evaluarla. `--once` nunca la usa |
| `bouquet/config.py`, `bouquet/cli.py` | `intro: bool = True` y `--no-intro` |

`--frames N` cuenta los frames de la introducción. Ctrl+C, SIGTERM y los
redimensionados funcionan igual durante la introducción.

## Garantías verificadas (`tests/test_intro.py`)

- **Continuidad.** Desde 2,8 s, una ejecución completa con introducción escribe
  exactamente los mismos frames que con `--no-intro`, también con
  redimensionados durante la introducción. Además, cualquier instante entre
  2,8 y 3 s coincide con el ramo completo en varios tamaños.
- **Solo añade.** Muestreando cada 1/96 s: ningún punto desaparece; las flores
  se abren una vez, de abajo arriba, y el rebote máximo es ≤ 6 %; la paniculata
  y los destellos no se apagan; el mensaje crece letra a letra; la firma sigue
  exactamente la secuencia oculta → 235 → 236 → 238.
- **Estética.** Solo aparecen caracteres que ya existían; el mensaje no se
  desplaza al escribirse; `--no-credit` sigue ocultando la firma; el primer
  frame es solo la semilla.
- **Snapshots.** Frames clave (0,3, 1,2 y 2,2 s a 80×30) se comparan byte a byte
  con `tests/snapshots/`.
- **App/CLI.** Activada por defecto; `--no-intro` y `"intro": false`
  funcionan; `--once` es idéntico con o sin introducción; `--frames` la
  incluye; Ctrl+C durante la introducción restaura la terminal.

### Actualizar los snapshots tras un cambio visual intencionado

```bash
BOUQUET_UPDATE_SNAPSHOTS=1 python3 -m unittest discover -s tests -p test_intro.py
```

```bash
python3 tools/intro_docs.py
```

Revisa `docs/intro/storyboard.html` antes de confirmar. La Fase 2 hará esto a
propósito, porque cambiará la imagen.

## Material de revisión

| Archivo | Contenido |
| --- | --- |
| `docs/intro/storyboard.html` | Frames reales cada 0,25 s de 0 a 3 s |
| `docs/intro/gallery.html` | Con y sin introducción en los mismos instantes; veredicto de continuidad |
| `docs/intro/preview.html` | Reproductor de la salida exacta del programa, del arranque al cierre (admite `#t=1.5` y `#t=exit`) |
| `docs/intro/benchmark-py39.md`, `benchmark-py313.md` | Coste de los frames de la introducción |

Todo se regenera con `python3 tools/intro_docs.py` y
`python3 tools/benchmark_intro.py --out …`.

## Rendimiento

Un frame de la introducción cuesta alrededor de un 30 % **menos** que uno
normal (se dibujan menos puntos). La preparación (`Intro(scene)`) tarda 1–3 ms,
una sola vez. Después de 3 s no hay ningún coste añadido.

## Implicaciones para fases posteriores

- **Fase 2 (motor visual).** El nuevo rasterizador debe aceptar `IntroFrame`
  (puntos visibles, escala de flores). Los grises de la firma y del borde
  saldrán del tema, y el fundido seguirá siendo escalonado, aunque haya
  truecolor, para conservar el estilo 8-bit. Los snapshots se regenerarán y se
  revisarán.
- **Fase 3 (animación).** La introducción es la primera entrada de una línea
  de tiempo; `animation.py` generalizará sus curvas (*smoothstep*,
  *ease-out-back*).
- **Fase 4 (experiencia).** Saltar la introducción con una tecla, incluirla en
  las exportaciones y en los presets.
