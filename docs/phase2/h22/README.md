# H2.2 «Profundidad»: implementación

Estado: **implementado en `feature/phase-2-h22-profundidad` (desde `c7414cd`,
H2.1 aprobado), pendiente de revisión visual.** El estilo predeterminado sigue
siendo `classic`; H2.2 forma parte de `--style hera`.

## Alcance aprobado

Solo dos efectos, sobre H2.1:

1. **Niebla de profundidad suave.** Tallos, hojas, papel y lazo pierden brillo
   con la distancia: como mucho `FOG_MAX = 0,20` (menos de 2 pasos de la rampa
   de 8 caracteres; el color baja dentro de su propia paleta, nunca hacia
   grises), con una curva *smoothstep* desde `FOG_NEAR = 0,28` (el cuarto
   delantero del rango de profundidad −0,50 … 0,54 queda intacto) hasta
   `FOG_FAR = −0,50`. El carácter más tenue sigue siendo `.`: nada desaparece.
   Las celdas rellenadas por H2.1 heredan la niebla de sus vecinas.
2. **Lazo más ligero.** Los puntos del lazo bajan su tono (−0,08) y su brillo
   se limita a `0,86`, de modo que el carácter más intenso es `%`. El nudo
   conserva su `@` fijo.

Fuera de esta fase: el escorzo de las flores (descartado tras el prototipo) y
cualquier otro efecto.

Los parámetros son exactamente los del prototipo aprobado: la implementación
es byte a byte igual al prototipo con niebla y lazo activados (392 frames, 7
tamaños, con introducción y corazones).

## Archivos

| Archivo | Cambio |
| --- | --- |
| `bouquet/style.py` | `Style.depth_fog`, `Style.light_ribbon` (activados en `hera`, desactivados en `classic`) |
| `bouquet/render.py` | Constantes y `fog_amount()`; niebla y lazo en el camino de superficies de `hera` |
| `tests/test_h22.py` (nuevo) | 10 tests |
| `tools/benchmark_h22.py`, `tools/h22_docs.py` (nuevos) | Mediciones y páginas de comparación |

## Criterios de aceptación y resultados

| Criterio | Resultado |
| --- | --- |
| `classic` idéntico byte a byte a la Fase 1.5 | Sí (tests de equivalencia sin cambios) |
| Huecos en superficies ≤ 0,6 % | 0,30–0,60 % en los seis tamaños (igual que H2.1) |
| Niebla: como mucho 2 pasos, cuarto delantero intacto | Máximo 2 pasos; oscurece el 37–43 % de las celdas de superficie, media 0,40–0,47 pasos |
| Mismas celdas que H2.1 | Sí: la niebla y el lazo solo cambian brillo; contorno, centro, jitter y parpadeo son los de H2.1 |
| `@` solo en el nudo | Sí, en los seis tamaños y 14 instantes; el lazo ocupa las mismas celdas |
| Solo caracteres y colores existentes | Sí |
| Continuidad con la introducción | Idéntica a `--no-intro` desde 2,8 s (121×41 y 201×61) |
| Coste ≤ +10 % sobre H2.1 | +4,6 – +5,8 % en Python 3.13 y 3.9.6 |
| Todos los frames < 41,7 ms | p99 ≤ 13,4 ms (3.13) y ≤ 25,6 ms (3.9.6); tras redimensionar ≤ 22,1 ms |

### Rendimiento (código definitivo)

Detalle en `benchmark-py313.md` y `benchmark-py39.md`
(`python3 tools/benchmark_h22.py`).

| Tamaño | ms H2.1 → H2.2 (3.13) | ms H2.1 → H2.2 (3.9.6) | H2.2 vs classic 3.13 / 3.9.6 |
| --- | --- | --- | --- |
| 80×30 | 2,7 → 2,9 (+4,8 %) | 5,3 → 5,5 (+4,9 %) | −32 % / −41 % |
| 120×40 | 3,3 → 3,5 (+5,3 %) | 6,3 → 6,6 (+5,3 %) | −24 % / −33 % |
| 160×50 | 4,9 → 5,2 (+5,4 %) | 9,0 → 9,4 (+5,2 %) | +4 % / −7 % |
| 200×60 | 5,7 → 6,0 (+5,3 %) | 10,4 → 11,0 (+5,8 %) | +11 % / +1 % |
| 240×70 | 8,1 → 8,5 (+5,4 %) | 14,8 → 15,6 (+5,1 %) | +41 % / +31 % |
| 300×90 | 11,8 → 12,3 (+4,6 %) | 21,2 → 22,3 (+5,2 %) | +68 % / +58 % |

El coste se debe sobre todo a la niebla (unas pocas operaciones por punto, con
la curva calculada en línea). El lazo apenas cuesta. Los incrementos frente a
`classic` en 240×70 y 300×90 vienen de la densidad de H2.1 (aceptados en esa
fase); el tiempo absoluto sigue muy por debajo de 41,7 ms. Los valores atípicos
aislados por encima del presupuesto, como en H2.1, son ambientales (sistema
operativo y recolector de basura de Python) y afectan también a `classic`.

## Material de revisión

- `comparison.html`: `classic` / H2.1 / H2.2 en los seis tamaños y ampliaciones
  (superficies traseras, lazo, papel a 300×90, flores sin cambios).
- `animation.html`: las tres variantes sincronizadas a 120×40 y 200×60
  (introducción y una vuelta a 24 FPS). Admite `#200x60,t=7,h22` en la URL.
- En la terminal: `python3 bouquet3d.py --style hera`.
