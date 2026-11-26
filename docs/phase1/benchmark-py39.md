# Phase 1 benchmark: original vs `bouquet` package

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Method: 48 frames per run, 0.25 s apart, hearts seeded; median of 7 interleaved runs.
- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.

| Step | Original | New | Change |
| --- | ---: | ---: | ---: |
| build_scene (once at start) | 5.11 ms | 6.40 ms | +25.4% |
| render 80x30 | 9.29 ms | 9.22 ms | -0.7% |
| render 120x40 | 9.86 ms | 9.77 ms | -0.9% |
| render 200x60 | 11.51 ms | 11.24 ms | -2.3% |
| render 300x90 | 14.87 ms | 14.20 ms | -4.5% |

Frames are identical except the bottom signature row (`Hera.Boy` instead of `@alishsharma on tiktok!`); the row is padded to full width, so frame size in bytes is unchanged.
