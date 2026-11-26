# Reference: original behaviour

`bouquet3d_original.py` is a byte-for-byte copy of `bouquet3d.py` as published
upstream by Alish Sharma (commit `0eed225`, SHA-256
`61608ab75c429b66485114982b6c282cbf9f469e46692869fe09f37bfd4e47dd`).

It is kept **unmodified** so the new `bouquet` package can be compared against
it at any time:

```bash
python3 reference/bouquet3d_original.py
```

The equivalence tests (`tests/test_equivalence.py`) load it through
`reference/loader.py` and check its hash before comparing frames.
