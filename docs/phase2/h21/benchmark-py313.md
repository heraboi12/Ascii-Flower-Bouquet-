# H2.1 «Nitidez»: benchmark (style hera vs classic)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Method: 14 instants 0.75 s apart, median of 7 interleaved runs; holes = empty cells with 4 occupied neighbours (surfaces = stems, leaves, paper, ribbon).
- Targets (approved): surface holes <= 0.6 % at every size; every frame under 41.7 ms (24 FPS) on Python 3.9 and 3.13. The % vs classic is informative.

| Size | Density | Points | Surface holes | Total holes | Cells | ms classic | ms hera | vs classic | min-max hera | Rebuild on step change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 80x30 | x1.00 | 6169 -> 6169 | 0.37% -> **0.32%** ok | 1.73% -> 1.70% | 479 -> 480 | 4.2 | 2.7 | **-36%**  | 2.7-5.1 | 3.8 ms |
| 120x40 | x1.00 | 6169 -> 6169 | 0.50% -> **0.30%** ok | 1.40% -> 1.28% | 859 -> 863 | 4.6 | 3.3 | **-29%**  | 3.2-3.3 | 3.8 ms |
| 160x50 | x1.25 | 6169 -> 8894 | 1.59% -> **0.39%** ok | 1.89% -> 1.28% | 1332 -> 1352 | 5.0 | 4.9 | **-3%**  | 4.8-5.0 | 5.6 ms |
| 200x60 | x1.25 | 6169 -> 8894 | 2.50% -> **0.60%** ok | 2.10% -> 1.06% | 1886 -> 1943 | 5.4 | 5.6 | **+3%**  | 5.6-5.7 | 6.4 ms |
| 240x70 | x1.50 | 6169 -> 12894 | 3.49% -> **0.45%** ok | 2.61% -> 0.92% | 2510 -> 2643 | 6.0 | 7.9 | **+32%**  | 7.9-7.9 | 8.1 ms |
| 300x90 | x1.75 | 6169 -> 16744 | 4.32% -> **0.56%** ok | 2.75% -> 0.77% | 3943 -> 4355 | 7.3 | 11.5 | **+57%**  | 11.5-13.2 | 11.7 ms |

## Per-frame budget (24 FPS = 41.7 ms)

Full run: Florecer intro + one turn, 13.5 s at 24 FPS (324 frames), hearts on. Resize frame: scene rebuild + intro thresholds + render (median of 5, max in brackets).

| Size | Style | Median | p95 | p99 | Max frame | Resize frame (app) | Rebuild (no preload) | Steady state under budget |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | classic | 4.4 | 4.9 | 5.0 | 9.7 | 4.6 [8.7] | 9.8 | yes |
| 80x30 | hera | 2.8 | 3.2 | 3.5 | 4.3 | 3.0 [3.1] | 8.3 | yes |
| 120x40 | classic | 5.0 | 9.3 | 16.2 | 33.2 | 4.7 [9.1] | 10.1 | yes |
| 120x40 | hera | 3.4 | 3.9 | 4.2 | 6.4 | 4.1 [8.3] | 24.8 | yes |
| 160x50 | classic | 5.3 | 8.0 | 17.7 | 93.5 | 7.6 [15.9] | 12.7 | yes |
| 160x50 | hera | 5.5 | 10.5 | 17.0 | 41.3 | 5.2 [5.3] | 13.6 | yes |
| 200x60 | classic | 5.6 | 6.9 | 11.2 | 15.4 | 5.7 [9.4] | 11.1 | yes |
| 200x60 | hera | 5.7 | 6.3 | 6.9 | 7.5 | 5.7 [5.7] | 13.3 | yes |
| 240x70 | classic | 6.1 | 6.5 | 6.6 | 7.0 | 6.3 [10.5] | 11.9 | yes |
| 240x70 | hera | 8.1 | 9.0 | 13.2 | 32.0 | 8.0 [8.4] | 19.8 | yes |
| 300x90 | classic | 7.5 | 7.7 | 7.8 | 8.3 | 7.5 [10.9] | 12.5 | yes |
| 300x90 | hera | 11.7 | 12.6 | 12.9 | 15.1 | 11.7 [12.1] | 27.5 | yes |

Startup preload of all density steps + intro thresholds (hera, once, before the first frame): 40.6 ms.
Max frame = single worst frame of the run; isolated outliers appear in both styles and are environmental (OS scheduling / Python's garbage collector), see docs/phase2/h21/README.md.
