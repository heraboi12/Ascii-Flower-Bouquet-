# H2.2 «Profundidad»: benchmark (fog + lighter ribbon)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Method: 14 instants 0.75 s apart, median of 7 interleaved runs; full run = intro + one turn, 324 frames at 24 FPS, hearts on; resize frame = cached scene + render (scenes preloaded).
- Criteria (approved): H2.2 <= +10 % over H2.1; every steady-state frame under 41.7 ms.

| Size | Density | Surface holes | Fog: cells darker / mean steps / max | ms classic | ms H2.1 | ms H2.2 | H2.2 vs H2.1 | H2.2 vs classic | p99 | max frame | resize frame | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | x1.00 | 0.32% | 37% / 0.40 / 2 | 9.3 | 5.3 | 5.5 | **+4.9%** ok | -41% | 6.9 | 18.2 | 5.6 | yes |
| 120x40 | x1.00 | 0.30% | 40% / 0.43 / 2 | 9.9 | 6.3 | 6.6 | **+5.3%** ok | -33% | 7.3 | 8.2 | 6.3 | yes |
| 160x50 | x1.25 | 0.39% | 41% / 0.44 / 2 | 10.1 | 9.0 | 9.4 | **+5.2%** ok | -7% | 14.3 | 25.2 | 9.5 | yes |
| 200x60 | x1.25 | 0.60% | 42% / 0.46 / 2 | 10.9 | 10.4 | 11.0 | **+5.8%** ok | +1% | 11.8 | 12.3 | 11.3 | yes |
| 240x70 | x1.50 | 0.45% | 42% / 0.46 / 2 | 11.9 | 14.8 | 15.6 | **+5.1%** ok | +31% | 16.7 | 27.0 | 16.4 | yes |
| 300x90 | x1.75 | 0.56% | 43% / 0.47 / 2 | 14.1 | 21.2 | 22.3 | **+5.2%** ok | +58% | 25.6 | 31.8 | 22.1 | yes |

Max frame = single worst frame of the run; isolated outliers are environmental (OS scheduling / Python's garbage collector), as documented for H2.1.
