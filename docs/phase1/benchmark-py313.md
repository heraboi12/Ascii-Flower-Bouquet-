# Phase 1 benchmark: original vs `bouquet` package

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Method: 48 frames per run, 0.25 s apart, hearts seeded; median of 7 interleaved runs.
- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.

| Step | Original | New | Change |
| --- | ---: | ---: | ---: |
| build_scene (once at start) | 2.87 ms | 3.95 ms | +37.3% |
| render 80x30 | 4.51 ms | 4.49 ms | -0.4% |
| render 120x40 | 4.70 ms | 4.83 ms | +2.9% |
| render 200x60 | 5.60 ms | 5.59 ms | -0.2% |
| render 300x90 | 7.52 ms | 7.38 ms | -1.9% |

Frames are identical except the bottom signature row (`Hera.Boy` instead of `@alishsharma on tiktok!`); the row is padded to full width, so frame size in bytes is unchanged.
