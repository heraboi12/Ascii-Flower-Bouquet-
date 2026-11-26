# H2.3 «Movimiento»: benchmark (breeze + breathing)

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Reference: H2.2 = hera with motion off. Method in tools/benchmark_h23.py.

| Size | Head offset max (cells) | Step max / accel max | Outline vs H2.2 | Changed cells/frame H2.2 -> H2.3 | 1-frame blinks/frame H2.2 -> H2.3 | ms H2.2 | ms H2.3 | Cost | p99 | resize | Under budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 80x30 | 0.58 | 0.044 / 0.0039 | 1 | 108 -> 108 | 1.7 -> 1.7 (+4%) | 5.4 | 5.6 | +4.0% | 6.0 | 5.5 | yes |
| 120x40 | 0.58 | 0.044 / 0.0038 | 2 | 214 -> 214 | 3.8 -> 3.6 (-5%) | 6.2 | 6.4 | +3.4% | 6.7 | 6.4 | yes |
| 160x50 | 0.58 | 0.044 / 0.0038 | 1 | 354 -> 355 | 6.3 -> 6.2 (-1%) | 9.2 | 9.5 | +2.7% | 10.9 | 9.5 | yes |
| 200x60 | 0.58 | 0.044 / 0.0038 | 1 | 554 -> 553 | 11.9 -> 11.9 (-0%) | 10.7 | 11.0 | +2.3% | 11.5 | 10.9 | yes |
| 240x70 | 0.58 | 0.044 / 0.0038 | 1 | 1235 -> 1233 | 49.4 -> 48.7 (-1%) | 15.1 | 15.4 | +1.9% | 16.1 | 15.4 | yes |
| 300x90 | 0.58 | 0.044 / 0.0038 | 1 | 2114 -> 2115 | 92.0 -> 92.4 (+0%) | 21.8 | 22.1 | +1.7% | 22.9 | 21.9 | yes |
