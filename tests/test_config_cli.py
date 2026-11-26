import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from dataclasses import replace

import support  # noqa: F401  (puts the repo root on sys.path)

from bouquet.cli import parse_args
from bouquet.config import Config, ConfigError, build_config, from_mapping, parse_size, use_color


class ConfigDefaults(unittest.TestCase):
    def test_defaults_match_original_constants(self):
        ref = support.load_reference()
        c = Config()
        self.assertEqual((c.fps, c.spin_speed, c.tilt, c.cam_dist, c.message, c.hearts),
                         (ref.FPS, ref.SPIN_SPEED, ref.TILT, ref.CAM_DIST, ref.MESSAGE, ref.NUM_HEARTS))
        self.assertTrue(c.credit)
        self.assertFalse(c.fixes)
        self.assertEqual(c.scene_seed, 21)

    def test_validation(self):
        bad = [dict(fps=0), dict(hearts=-1), dict(cam_dist=1.0), dict(color="rgb"),
               dict(frames=0), dict(size=(10, 40)), dict(message="two\nlines")]
        for kw in bad:
            with self.subTest(kw=kw):
                with self.assertRaises(ConfigError):
                    replace(Config(), **kw).validate()

    def test_parse_size(self):
        self.assertEqual(parse_size("120x40"), (120, 40))
        self.assertEqual(parse_size("120×40"), (120, 40))
        self.assertEqual(parse_size([90, 30]), (90, 30))
        for bad in ("120", "ax40", "1x2x3", [1.5, 2], 7):
            with self.assertRaises(ConfigError):
                parse_size(bad)


class ConfigFiles(unittest.TestCase):
    def _write(self, name, text):
        d = tempfile.mkdtemp()
        path = os.path.join(d, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_json_file(self):
        path = self._write("c.json", json.dumps({"message": "hola ♥", "hearts": 5, "size": "100x30"}))
        cfg = build_config(path)
        self.assertEqual((cfg.message, cfg.hearts, cfg.size), ("hola ♥", 5, (100, 30)))

    @unittest.skipIf(sys.version_info < (3, 11), "tomllib needs Python 3.11+")
    def test_toml_file(self):
        path = self._write("c.toml", 'message = "hi"\nspin_speed = 1\ncredit = false\n')
        cfg = build_config(path)
        self.assertEqual((cfg.message, cfg.spin_speed, cfg.credit), ("hi", 1.0, False))

    @unittest.skipIf(sys.version_info >= (3, 11), "only relevant without tomllib")
    def test_toml_without_tomllib_is_a_clear_error(self):
        path = self._write("c.toml", 'message = "hi"\n')
        with self.assertRaisesRegex(ConfigError, "3.11"):
            build_config(path)

    def test_bad_files(self):
        cases = [("c.json", "{nope"), ("c.json", "[1, 2]"), ("c.yaml", "a: 1"),
                 ("c.json", '{"mesage": "typo"}'), ("c.json", '{"hearts": "many"}'),
                 ("c.json", '{"credit": 1}'), ("c.json", '{"tilt": null}')]
        for name, text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ConfigError):
                    build_config(self._write(name, text))

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            build_config("/nonexistent/bouquet.json")

    def test_precedence_default_file_cli(self):
        path = self._write("c.json", json.dumps({"message": "file", "hearts": 3, "tilt": 0.5}))
        cfg, _ = parse_args(["--config", path, "--hearts", "7"])
        self.assertEqual(cfg.message, "file")     # file beats default
        self.assertEqual(cfg.hearts, 7)           # CLI beats file
        self.assertEqual(cfg.tilt, 0.5)
        self.assertEqual(cfg.spin_speed, 0.6)     # default kept

    def test_from_mapping_keeps_base(self):
        cfg = from_mapping({"hearts": 2}, Config(message="base"))
        self.assertEqual((cfg.message, cfg.hearts), ("base", 2))


class Cli(unittest.TestCase):
    def test_no_args_is_default_config(self):
        cfg, _ = parse_args([])
        self.assertEqual(cfg, Config())

    def test_all_options(self):
        cfg, args = parse_args(["-m", "para ti", "--speed", "1.5", "--tilt", "0.2", "--distance", "3",
                                "--hearts", "9", "--color", "none", "--no-credit", "--fixes",
                                "--fps", "30", "--seed", "4", "--scene-seed", "8", "--size", "90x30",
                                "--frames", "5", "--once", "--time", "2.5"])
        self.assertEqual(cfg, Config(message="para ti", spin_speed=1.5, tilt=0.2, cam_dist=3.0,
                                     hearts=9, color="none", credit=False, fixes=True, fps=30.0,
                                     seed=4, scene_seed=8, size=(90, 30), frames=5, once=True,
                                     time=2.5))

    def test_invalid_values_exit_2(self):
        for argv in (["--distance", "1"], ["--size", "big"], ["--fps", "0"], ["--color", "rgb"]):
            with self.subTest(argv=argv):
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                    parse_args(argv)
                self.assertEqual(cm.exception.code, 2)


class ColorResolution(unittest.TestCase):
    def test_modes(self):
        self.assertTrue(use_color(Config(), {}))
        self.assertFalse(use_color(Config(), {"NO_COLOR": "1"}))
        self.assertTrue(use_color(Config(), {"NO_COLOR": ""}))  # empty = unset (no-color.org)
        self.assertTrue(use_color(Config(color="256"), {"NO_COLOR": "1"}))
        self.assertFalse(use_color(Config(color="none"), {}))


if __name__ == "__main__":
    unittest.main()
