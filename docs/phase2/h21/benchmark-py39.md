# H2.1 «Nitidez»: benchmark (style hera vs classic)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Method: 14 instants 0.75 s apart, median of 7 interleaved runs; holes = empty cells with 4 occupied neighbours (surfaces = stems, leaves, paper, ribbon).
- Targets (approved): surface holes <= 0.6 % at every size; every frame under 41.7 ms (24 FPS) on Python 3.9 and 3.13. The % vs classic is informative.

| Size | Density | Points | Surface holes | Total holes | Cells | ms classic | ms hera | vs classic | min-max hera | Rebuild on step change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 80x30 | x1.00 | 6169 -> 6169 | 0.37% -> **0.32%** ok | 1.73% -> 1.70% | 479 -> 480 | 9.5 | 5.3 | **-44%**  | 5.2-7.4 | 6.8 ms |
| 120x40 | x1.00 | 6169 -> 6169 | 0.50% -> **0.30%** ok | 1.40% -> 1.28% | 859 -> 863 | 10.0 | 6.3 | **-37%**  | 6.3-6.6 | 7.0 ms |
| 160x50 | x1.25 | 6169 -> 8894 | 1.59% -> **0.39%** ok | 1.89% -> 1.28% | 1332 -> 1352 | 10.6 | 9.4 | **-12%**  | 9.3-9.5 | 9.7 ms |
| 200x60 | x1.25 | 6169 -> 8894 | 2.50% -> **0.60%** ok | 2.10% -> 1.06% | 1886 -> 1943 | 11.4 | 10.9 | **-5%**  | 10.8-11.7 | 10.0 ms |
| 240x70 | x1.50 | 6169 -> 12894 | 3.49% -> **0.45%** ok | 2.61% -> 0.92% | 2510 -> 2643 | 11.9 | 15.3 | **+29%**  | 15.2-15.8 | 14.0 ms |
| 300x90 | x1.75 | 6169 -> 16744 | 4.32% -> **0.56%** ok | 2.75% -> 0.77% | 3943 -> 4355 | 14.1 | 22.1 | **+57%**  | 22.0-22.2 | 19.2 ms |

## Per-frame budget (24 FPS = 41.7 ms)

Full run: Florecer intro + one turn, 13.5 s at 24 FPS (324 frames), hearts on. Resize frame: scene rebuild + intro thresholds + render (median of 5, max in brackets).

| Size | Style | Median | p95 | p99 | Max frame | Resize frame (app) | Rebuild (no preload) | Steady state under budget |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | classic | 9.0 | 9.4 | 9.7 | 11.0 | 9.0 [15.4] | 18.3 | yes |
| 80x30 | hera | 5.3 | 5.9 | 6.7 | 13.5 | 5.0 [5.2] | 14.4 | yes |
| 120x40 | classic | 9.5 | 10.2 | 12.9 | 74.1 | 9.3 [15.6] | 19.0 | yes |
| 120x40 | hera | 6.0 | 6.5 | 6.6 | 7.4 | 6.0 [6.2] | 15.5 | yes |
| 160x50 | classic | 10.2 | 10.7 | 14.0 | 29.3 | 10.8 [17.8] | 20.4 | yes |
| 160x50 | hera | 8.9 | 9.6 | 10.3 | 32.2 | 8.7 [8.9] | 22.1 | yes |
| 200x60 | classic | 10.8 | 11.3 | 11.7 | 15.0 | 10.7 [16.9] | 19.9 | yes |
| 200x60 | hera | 10.3 | 11.0 | 11.6 | 30.5 | 10.1 [10.3] | 23.8 | yes |
| 240x70 | classic | 11.8 | 12.2 | 12.4 | 13.5 | 11.8 [17.8] | 20.8 | yes |
| 240x70 | hera | 14.5 | 15.6 | 24.7 | 42.9 | 14.4 [14.5] | 33.9 | yes |
| 300x90 | classic | 13.9 | 14.3 | 14.5 | 17.4 | 13.8 [19.8] | 23.0 | yes |
| 300x90 | hera | 20.9 | 22.3 | 28.6 | 53.3 | 30.7 [31.3] | 67.7 | yes |

Startup preload of all density steps + intro thresholds (hera, once, before the first frame): 70.9 ms.
Max frame = single worst frame of the run; isolated outliers appear in both styles and are environmental (OS scheduling / Python's garbage collector), see docs/phase2/h21/README.md.
