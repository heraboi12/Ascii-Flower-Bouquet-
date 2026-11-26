# Milestone 1.5 «Florecer»: benchmark

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit-Mach-O
- Python: 3.13.0 (/Library/Frameworks/Python.framework/Versions/3.13/bin/python3)
- Method: all 72 frames of the intro (0-3 s at 24 FPS), median of 5 interleaved runs.
- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.

| Step | Normal frame | Intro frame | Change |
| --- | ---: | ---: | ---: |
| Intro setup (once at start) | | 1.40 ms | |
| render 80x30 | 4.25 ms | 3.00 ms | -29.4% |
| render 120x40 | 4.59 ms | 3.23 ms | -29.6% |
| render 200x60 | 5.45 ms | 3.81 ms | -30.0% |
| render 300x90 | 7.64 ms | 5.06 ms | -33.7% |

After the intro (t >= 3 s) frames go through the normal path: no extra cost.
