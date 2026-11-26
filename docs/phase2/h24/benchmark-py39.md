# H2.4 «Variedad»: benchmark (roses + lavender)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Reference: H2.3 = hera with variety off. Method in tools/benchmark_h24.py.

| Size | Points H2.3 -> H2.4 | Cells H2.3 -> H2.4 | Surface holes | ms H2.3 | ms H2.4 | Cost | p99 | resize | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | 6169 -> 6535 | 451 -> 477 (+5.9%) | 0.34% | 5.7 | 6.2 | +8.5% | 9.7 | 6.6 | yes |
| 120x40 | 6169 -> 6535 | 828 -> 866 (+4.7%) | 0.51% | 7.2 | 7.8 | +8.2% | 7.9 | 7.1 | yes |
| 160x50 | 8894 -> 9362 | 1318 -> 1377 (+4.5%) | 0.52% | 9.6 | 10.4 | +8.6% | 12.2 | 10.3 | yes |
| 200x60 | 8894 -> 9362 | 1907 -> 1982 (+3.9%) | 0.51% | 11.1 | 12.0 | +8.1% | 13.0 | 12.9 | yes |
| 240x70 | 12894 -> 13443 | 2613 -> 2717 (+4.0%) | 0.55% | 15.9 | 16.9 | +5.8% | 25.6 | 18.5 | yes |
| 300x90 | 16744 -> 17374 | 4334 -> 4493 (+3.7%) | 0.67% | 23.6 | 25.1 | +6.6% | 31.2 | 25.6 | yes |

Startup preload (all density steps + intro thresholds, hera with variety): 78.0 ms.
