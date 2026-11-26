# H2.2 «Profundidad»: benchmark (fog + lighter ribbon)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Method: 14 instants 0.75 s apart, median of 7 interleaved runs; full run = intro + one turn, 324 frames at 24 FPS, hearts on; resize frame = cached scene + render (scenes preloaded).
- Criteria (approved): H2.2 <= +10 % over H2.1; every steady-state frame under 41.7 ms.

| Size | Density | Surface holes | Fog: cells darker / mean steps / max | ms classic | ms H2.1 | ms H2.2 | H2.2 vs H2.1 | H2.2 vs classic | p99 | max frame | resize frame | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | x1.00 | 0.32% | 37% / 0.40 / 2 | 4.3 | 2.7 | 2.9 | **+4.8%** ok | -32% | 3.3 | 4.3 | 2.9 | yes |
| 120x40 | x1.00 | 0.30% | 40% / 0.43 / 2 | 4.6 | 3.3 | 3.5 | **+5.3%** ok | -24% | 4.0 | 6.0 | 3.5 | yes |
| 160x50 | x1.25 | 0.39% | 41% / 0.44 / 2 | 5.0 | 4.9 | 5.2 | **+5.4%** ok | +4% | 5.8 | 7.2 | 5.2 | yes |
| 200x60 | x1.25 | 0.60% | 42% / 0.46 / 2 | 5.5 | 5.7 | 6.0 | **+5.3%** ok | +11% | 6.8 | 15.6 | 6.5 | yes |
| 240x70 | x1.50 | 0.45% | 42% / 0.46 / 2 | 6.0 | 8.1 | 8.5 | **+5.4%** ok | +41% | 9.4 | 12.2 | 8.6 | yes |
| 300x90 | x1.75 | 0.56% | 43% / 0.47 / 2 | 7.4 | 11.8 | 12.3 | **+4.6%** ok | +68% | 13.4 | 15.5 | 12.4 | yes |

Max frame = single worst frame of the run; isolated outliers are environmental (OS scheduling / Python's garbage collector), as documented for H2.1.
