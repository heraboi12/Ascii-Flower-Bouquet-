# Ascii Flower Bouquet 1.0.0: notas de versión

Basado en el original de **Alish Sharma** (MIT; ver `LICENSE` y `NOTICE.md`).
Requiere Python 3.9 o superior; sin dependencias.

## Novedades

**Dos estilos.** `hera` es el estilo predeterminado; `classic` reproduce el
aspecto original byte a byte (salvo la firma) con `--style classic`.

**Estilo `hera`:**

- **Nitidez:** las superficies se muestrean con más detalle en terminales
  grandes (×1 a ×1,75 según el tamaño) y se rellenan los huecos de una celda.
  Los tallos y la lavanda conservan su forma.
- **Profundidad:** niebla suave que atenúa la parte trasera del ramo (como
  mucho dos pasos de la rampa); el lazo es más ligero y el nudo conserva su
  `@`.
- **Movimiento:** una brisa ligera mece cada flor con su propio ritmo (menos de
  una celda) y los pétalos «respiran» (±2,8 %). Empieza al terminar la
  introducción.
- **Variedad:** dos rosas y tres espigas de lavanda junto a las margaritas y
  los tulipanes, con los mismos caracteres y colores.

**Para ambos estilos:**

- Introducción «Florecer» (~3 s): el ramo florece en su sitio. `--no-intro`
  la omite.
- Línea de órdenes completa (`python3 bouquet3d.py --help`) y archivo de
  configuración JSON (o TOML con Python 3.11+).
- Firma `Hera.Boy` en pantalla (`--no-credit` la oculta). La atribución al
  autor original está en `LICENSE`, `NOTICE.md` y el README.
- Respeta `NO_COLOR`; restaura la terminal al salir, también con SIGTERM o
  SIGHUP; termina en silencio si la salida va a una tubería que se cierra.
- Instalación opcional como comando con `pipx install .`.

## Compatibilidad

- `python3 bouquet3d.py` sigue funcionando; el original intacto está en
  `reference/`.
- `--style classic --no-intro` es equivalente byte a byte al original,
  excepto la línea de la firma (verificado por los tests).
- Probado en macOS (Apple Silicon) con Python 3.9.6 y 3.13; 128 tests.

## Rendimiento

Tiempo medio por frame (Apple Silicon). Presupuesto a 24 FPS: 41,7 ms.

| Tamaño | classic → hera, Python 3.13 | classic → hera, Python 3.9.6 |
| --- | --- | --- |
| 80×30 | 4,3 → 3,2 ms | 9,4 → 6,0 ms |
| 120×40 | 4,6 → 3,9 ms | 9,9 → 7,2 ms |
| 160×50 | 5,0 → 5,7 ms | 10,5 → 10,6 ms |
| 200×60 | 5,6 → 6,8 ms | 11,3 → 12,3 ms |
| 240×70 | 6,0 → 9,2 ms | 11,7 → 17,2 ms |
| 300×90 | 7,3 → 13,3 ms | 13,9 → 24,7 ms |

## Desviaciones conocidas

- **Huecos a 300×90:** 0,61 % en una vuelta completa (objetivo ≤ 0,6 %); 0,56 %
  con el método original de H2.1. Imperceptible.
- **Coste a 80×30:** H2.4 añadió un +10,6 % (3.13) sobre H2.3; aun así, `hera`
  es un 25–36 % más rápido que `classic` en ese tamaño.
- **Terminales grandes:** a 240×70 y 300×90, `hera` cuesta entre un 47 y un
  81 % más que `classic`, dentro del presupuesto.
- **Contorno:** en un único instante a 120×40, el contorno cambia 2 celdas
  (brisa y respiración coinciden en su máximo).
- **Arranque:** la precarga de escenas tarda entre ~40 y ~180 ms, una vez,
  antes del primer frame.
- **Frames atípicos:** algunos frames sueltos superan los 41,7 ms en ambos
  estilos por causas del sistema operativo y del recolector de Python.
- **CI:** el flujo de GitHub Actions (macOS, Linux, Windows) se ejecutará por
  primera vez con el primer push. Los snapshots de la introducción son exactos
  byte a byte y podrían necesitar tolerancia en otros sistemas.

## Fuera de la 1.0

Truecolor y temas, controles de teclado, exportación de animaciones, escorzo
de las flores, pétalos que caen y más especies.

## Documentación de cada hito

`docs/phase1/`, `docs/intro/` y `docs/phase2/h21` … `h24` (diseño,
mediciones, comparaciones y animaciones).
