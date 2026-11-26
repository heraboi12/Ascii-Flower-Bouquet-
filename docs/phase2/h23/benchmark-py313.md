# H2.3 «Movimiento»: benchmark (breeze + breathing)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Reference: H2.2 = hera with motion off. Method in tools/benchmark_h23.py.

| Size | Head offset max (cells) | Step max / accel max | Outline vs H2.2 | Changed cells/frame H2.2 -> H2.3 | 1-frame blinks/frame H2.2 -> H2.3 | ms H2.2 | ms H2.3 | Cost | p99 | resize | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | 0.58 | 0.044 / 0.0039 | 1 | 108 -> 108 | 1.7 -> 1.7 (+4%) | 2.8 | 3.0 | +5.6% | 3.6 | 3.1 | yes |
| 120x40 | 0.58 | 0.044 / 0.0038 | 2 | 214 -> 214 | 3.8 -> 3.6 (-5%) | 3.5 | 3.6 | +4.5% | 3.9 | 3.7 | yes |
| 160x50 | 0.58 | 0.044 / 0.0038 | 1 | 354 -> 355 | 6.3 -> 6.2 (-1%) | 5.2 | 5.3 | +3.8% | 5.7 | 5.3 | yes |
| 200x60 | 0.58 | 0.044 / 0.0038 | 1 | 554 -> 553 | 11.9 -> 11.9 (-0%) | 6.0 | 6.2 | +3.3% | 7.6 | 6.2 | yes |
| 240x70 | 0.58 | 0.044 / 0.0038 | 1 | 1235 -> 1233 | 49.4 -> 48.7 (-1%) | 10.0 | 9.9 | -1.3% | 15.5 | 8.8 | yes |
| 300x90 | 0.58 | 0.044 / 0.0038 | 1 | 2114 -> 2115 | 92.0 -> 92.4 (+0%) | 12.2 | 12.5 | +2.3% | 14.2 | 12.5 | yes |
