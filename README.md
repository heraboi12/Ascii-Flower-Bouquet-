# Ascii Flower Bouquet

A spinning 3D flower bouquet that runs right in your terminal. Daisies, roses, tulips and lavender, a paper wrap with a ribbon, baby's breath, sparkles, and floating hearts. All drawn with text characters. It blooms into place when it starts, then turns slowly while a light breeze moves the flowers.

Saw it on TikTok? This is the code. Original by [Alish Sharma](https://github.com/alishsharma17/Ascii-Flower-Bouquet-) ([@alishsharma](https://www.tiktok.com/@alishsharma)); see [Credits](#credits).

<p align="center">
  <img src="screenshot.png" alt="bouquet3d running in a terminal" width="600">
  <br><sub>The classic look (<code>--style classic</code>).</sub>
</p>

## Run it

You just need Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/heraboi12/Ascii-Flower-Bouquet-.git
cd Ascii-Flower-Bouquet-
python3 bouquet3d.py
```

On Windows use `python bouquet3d.py` instead.

Press `Ctrl+C` to stop it.

It opens with a short intro (about 3 seconds) in which the bouquet blooms into place: a little sparkle, the stems and wrap growing upward, the flowers opening, then the message typing itself in. Use `--no-intro` to start straight away with the full bouquet.

### Two styles

- **`hera`** (default): the full look. Surfaces stay solid on big terminals, the back of the bouquet fades softly into the distance, the ribbon is lighter, the flowers sway in a light breeze and gently breathe, and two roses and three lavender spikes join the daisies and tulips.
- **`classic`**: the original look, exactly as first published (only the signature line differs). Run `python3 bouquet3d.py --style classic`.

### macOS (Apple Silicon and Intel)

macOS already ships Python 3.9 with the Xcode Command Line Tools, which is enough:

```bash
xcode-select --install
```

```bash
python3 --version
```

```bash
python3 bouquet3d.py
```

- **Terminal.app** works out of the box (256 colours). **iTerm2**, **Ghostty**, **WezTerm** and **Kitty** work too.
- If the bouquet looks squashed or cut off, make the window bigger or zoom out with `Cmd -`.
- Nothing is compiled, so Apple Silicon and Intel behave the same.

Optional: install a `bouquet` command with [pipx](https://pipx.pypa.io) (`brew install pipx`):

```bash
pipx install .
```

## Make it yours

All settings are available from the command line:

```bash
python3 bouquet3d.py --message "for Ana ♥" --speed 0.4 --hearts 30
```

`python3 -m bouquet` is the same program.

| Option | What it does | Default |
| --- | --- | --- |
| `-m`, `--message` | The text under the bouquet. Put their name in here. | `for you ♥` |
| `--speed` | How fast it spins (radians per second) | `0.6` |
| `--tilt` | How much you look down at it (radians) | `0.30` |
| `--distance` | Lower number = more dramatic perspective (must be > 1.3) | `4.0` |
| `--hearts` | How many hearts float in the background | `18` |
| `--fps` | Frame rate | `24` |
| `--color` | `auto` (honours [`NO_COLOR`](https://no-color.org)), `256` or `none` | `auto` |
| `--style` | `hera` (depth, breeze, roses and lavender) or `classic` (the original look) | `hera` |
| `--no-intro` | Skip the ~3 s blooming intro | intro on |
| `--no-credit` | Hide the on-screen signature (`Hera.Boy`) | shown |
| `--fixes` | Opt-in fixes for the classic look that change a few pixels (see below) | off |
| `--seed` | Seed for the hearts, for a reproducible animation | random |
| `--scene-seed` | Seed for the bouquet layout | `21` |
| `--size COLSxROWS` | Force the drawing size instead of using the window size | window |
| `--once` | Print one frame of the full bouquet and exit (`--time` picks the moment; never shows the intro) | |
| `--frames N` | Stop after N frames (intro frames included) | |
| `--config FILE` | Load settings from a `.json` file (or `.toml` on Python 3.11+) | |
| `--print-config` | Print the effective settings as JSON | |

Settings are applied in this order: built-in defaults, then `--config` file, then command line options. A config file uses the same names as `--print-config` shows:

```json
{
  "message": "for Ana ♥",
  "spin_speed": 0.4,
  "hearts": 30,
  "size": "120x40"
}
```

The colour lists (`PINK`, `RED`, `PURPLE`, ...) are in `bouquet/palette.py`. They're 256-color terminal codes; edit them to change the flowers' colours.

### `--fixes`

With `--style classic` the picture is exactly the original's. `--fixes` turns on two corrections that change a few pixels (`hera` already uses the first one):

- Rounding uses `floor` instead of truncation, so points just past the left or top edge no longer stick to column or row 0.
- Hearts start on screen instead of below it, so they show up right away.

Details are in [docs/phase1/DIFFERENCES.md](docs/phase1/DIFFERENCES.md).

## Tips

- Make your terminal window big, or zoom out a bit (`Ctrl -` / `Cmd -`). More space means a smoother looking bouquet.
- Use a terminal that supports 256 colors. Most do: macOS Terminal, iTerm2, Windows Terminal, VS Code, and pretty much anything on Linux.
- If the hearts show up as weird boxes, switch your terminal font to something with good Unicode support.

## How it works

Every part of the bouquet is a set of 3D points. Each frame the points get rotated, projected onto the screen with perspective, and shaded based on a light direction. A depth buffer makes sure the closest thing wins each character spot. The flower heads are drawn as flat shapes that always face you so the petals stay readable while it spins.

In the `hera` style the surfaces are sampled more finely on big terminals and single-cell holes are filled, brightness fades with depth, and a few pure functions of time move the flower heads and their stems (and the lavender) in a light breeze. Everything is deterministic, so frames can be reproduced exactly.

| Module | Role |
| --- | --- |
| `bouquet/scene.py` | Builds the geometry: stems, leaves, paper wrap, ribbon, lavender, baby's breath, sparkles |
| `bouquet/flowers/` | Flower-head species (`daisy.py`, `tulip.py`, `rose.py`) behind a small registry |
| `bouquet/math3d.py` | Vectors, light direction, camera projection |
| `bouquet/render.py` | Depth buffer, shading, text rows, ANSI output |
| `bouquet/particles.py` | Floating hearts |
| `bouquet/intro.py` | The "Florecer" opening: what is visible, and how big, during the first 3 s |
| `bouquet/style.py` | Visual styles (`hera`, `classic`) and the surface density table |
| `bouquet/motion.py` | The breeze and petal breathing of `hera` |
| `bouquet/config.py`, `cli.py` | Settings, config files, command line |
| `bouquet/terminal.py`, `app.py` | Terminal setup, main loop, clean exit |

To add a flower species, add a module to `bouquet/flowers/` with a function decorated with `@register("name")`, and import it in `bouquet/flowers/__init__.py`.

## Development

Tests use only the standard library:

```bash
python3 -m unittest discover -s tests -v
```

- `tests/test_equivalence.py` checks that `--style classic` writes byte-for-byte the same output as the untouched original in [reference/](reference/) (apart from the signature line), with time, terminal size and randomness pinned.
- `python3 tools/benchmark.py` compares render speed with the original.
- `python3 tools/gallery.py` writes a side-by-side HTML comparison to `docs/phase1/gallery.html`.
- `tests/test_intro.py` checks the intro, including that from 2.8 s on the output is byte-identical to `--no-intro`.
- `python3 tools/intro_docs.py` writes the intro storyboard, comparison gallery and a full-run player to `docs/intro/`; `python3 tools/benchmark_intro.py` measures intro frames. Design notes: [docs/intro/DESIGN.md](docs/intro/DESIGN.md).
- `tests/test_h21.py` covers the `hera` style (density, gap fill, holes, outline, continuity); `python3 tools/benchmark_h21.py` and `python3 tools/h21_docs.py` measure it and write before/after pages to `docs/phase2/h21/` ([notes](docs/phase2/h21/README.md)).
- `tests/test_h22.py` covers the depth fog and lighter ribbon of `hera`; `python3 tools/benchmark_h22.py` and `python3 tools/h22_docs.py` write to `docs/phase2/h22/` ([notes](docs/phase2/h22/README.md)).
- `tests/test_h23.py` covers the breeze and petal breathing of `hera` (`bouquet/motion.py`); `python3 tools/benchmark_h23.py` and `python3 tools/h23_docs.py` write to `docs/phase2/h23/` ([notes](docs/phase2/h23/README.md)).
- `tests/test_h24.py` covers the roses (`bouquet/flowers/rose.py`) and lavender of `hera`; `python3 tools/benchmark_h24.py` and `python3 tools/h24_docs.py` write to `docs/phase2/h24/` ([notes](docs/phase2/h24/README.md)).

Release notes for 1.0: [docs/v1.0/RELEASE-NOTES.md](docs/v1.0/RELEASE-NOTES.md).

To run the original exactly as published:

```bash
python3 reference/bouquet3d_original.py
```

## Credits

Original Ascii Flower Bouquet by **Alish Sharma**, released under the [MIT License](LICENSE). See [NOTICE.md](NOTICE.md).

Follow Alish on TikTok [@alishsharma](https://www.tiktok.com/@alishsharma) for more terminal stuff.
