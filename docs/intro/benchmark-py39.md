# Milestone 1.5 «Florecer»: benchmark

- Machine: arm64, macOS-27.2.1-arm64-arm-64bit
- Python: 3.9.6 (/Library/Developer/CommandLineTools/usr/bin/python3)
- Method: all 72 frames of the intro (0-3 s at 24 FPS), median of 5 interleaved runs.
- Render cost only (no terminal I/O). Budget at 24 FPS: 41.7 ms/frame.

| Step | Normal frame | Intro frame | Change |
| --- | ---: | ---: | ---: |
| Intro setup (once at start) | | 2.52 ms | |
| render 80x30 | 9.28 ms | 6.25 ms | -32.7% |
| render 120x40 | 9.49 ms | 6.28 ms | -33.8% |
| render 200x60 | 10.73 ms | 7.28 ms | -32.2% |
| render 300x90 | 13.81 ms | 9.34 ms | -32.4% |

After the intro (t >= 3 s) frames go through the normal path: no extra cost.
