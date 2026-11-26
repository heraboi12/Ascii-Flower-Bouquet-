# H2.4 «Variedad»: benchmark (roses + lavender)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Reference: H2.3 = hera with variety off. Method in tools/benchmark_h24.py.

| Size | Points H2.3 -> H2.4 | Cells H2.3 -> H2.4 | Surface holes | ms H2.3 | ms H2.4 | Cost | p99 | resize | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | 6169 -> 6535 | 451 -> 477 (+5.9%) | 0.34% | 3.2 | 3.6 | +10.6% | 5.1 | 4.2 | yes |
| 120x40 | 6169 -> 6535 | 828 -> 866 (+4.7%) | 0.51% | 3.8 | 4.2 | +9.4% | 5.3 | 4.2 | yes |
| 160x50 | 8894 -> 9362 | 1318 -> 1377 (+4.5%) | 0.52% | 5.5 | 6.0 | +8.7% | 6.8 | 6.2 | yes |
| 200x60 | 8894 -> 9362 | 1907 -> 1982 (+3.9%) | 0.51% | 6.3 | 6.9 | +8.8% | 7.2 | 7.0 | yes |
| 240x70 | 12894 -> 13443 | 2613 -> 2717 (+4.0%) | 0.55% | 8.9 | 9.6 | +7.5% | 13.4 | 9.9 | yes |
| 300x90 | 16744 -> 17374 | 4334 -> 4493 (+3.7%) | 0.67% | 12.7 | 13.7 | +7.4% | 19.8 | 13.7 | yes |

Startup preload (all density steps + intro thresholds, hera with variety): 45.4 ms.
