"""Load the untouched original script as a module, without starting its loop.

``bouquet3d_original.py`` is a byte-for-byte copy of ``bouquet3d.py`` from
commit 0eed225 (the upstream original by Alish Sharma). It calls ``main()`` at
import time, so it is executed here with that last call stripped. The file is
never edited; ``ORIGINAL_SHA256`` lets tests prove it.
"""

import hashlib
import os
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_PATH = os.path.join(HERE, "bouquet3d_original.py")
ORIGINAL_SHA256 = "61608ab75c429b66485114982b6c282cbf9f469e46692869fe09f37bfd4e47dd"


def original_sha256():
    with open(ORIGINAL_PATH, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load_reference():
    """Return the original script as a fresh module object (main() not run)."""
    with open(ORIGINAL_PATH, encoding="utf-8") as fh:
        source = fh.read()
    body, sep, tail = source.rpartition("\nmain()")
    if not sep or tail.strip():
        raise RuntimeError("reference script no longer ends with a bare main() call")
    module = types.ModuleType("bouquet3d_original")
    module.__file__ = ORIGINAL_PATH
    exec(compile(body + "\n", ORIGINAL_PATH, "exec"), module.__dict__)
    return module
