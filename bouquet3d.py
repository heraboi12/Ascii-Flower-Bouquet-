"""Compatibility entry point: `python3 bouquet3d.py` keeps working.

The code now lives in the `bouquet` package (`python3 -m bouquet --help`).
The untouched original is kept in reference/bouquet3d_original.py.
"""

from bouquet.app import main

if __name__ == "__main__":
    main()
