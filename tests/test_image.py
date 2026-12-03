"""Unit tests for the Blue 3 image decoder."""

from pathlib import Path
import tempfile
import unittest

import numpy as np
from PIL import Image

from stegano.image import decode_blue3

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_FLAG = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"


class TestBlue3Decoder(unittest.TestCase):
    """Test cases for Blue 3 diagonal RGB-delta decoding."""

    def test_decode_blue3_real_artifact(self):
        result = decode_blue3(ROOT / "data" / "blue3" / "blue.png")
        self.assertTrue(result["format_valid"])
        self.assertEqual(result["grid_n"], 50)
        self.assertEqual(result["block_size"], 10)
        self.assertEqual(result["background_rgb"], [64, 77, 205])
        self.assertEqual(result["length"], 50)
        self.assertEqual(result["flag"], EXPECTED_FLAG)

    def test_decode_blue3_synthetic_image(self):
        flag = "byuctf{test_123}"
        grid_n = len(flag)
        block_size = 8
        side = grid_n * block_size
        bg = (10, 20, 30)

        arr = np.full((side, side, 3), bg, dtype=np.uint8)
        for idx, ch in enumerate(flag):
            remaining = ord(ch)
            row0 = idx * block_size
            col0 = idx * block_size
            for r in range(row0, row0 + block_size):
                for c in range(col0, col0 + block_size):
                    for channel in range(3):
                        if remaining == 0:
                            break
                        arr[r, c, channel] += 1
                        remaining -= 1
                    if remaining == 0:
                        break
                if remaining == 0:
                    break

        with tempfile.TemporaryDirectory() as tmp_dir:
            img_path = Path(tmp_dir) / "synthetic.png"
            Image.fromarray(arr, mode="RGB").save(img_path)
            result = decode_blue3(img_path)

        self.assertTrue(result["format_valid"])
        self.assertEqual(result["grid_n"], grid_n)
        self.assertEqual(result["block_size"], block_size)
        self.assertEqual(result["flag"], flag)

    def test_decode_blue3_blank_image_fails(self):
        arr = np.full((64, 64, 3), (64, 77, 205), dtype=np.uint8)
        with tempfile.TemporaryDirectory() as tmp_dir:
            img_path = Path(tmp_dir) / "blank.png"
            Image.fromarray(arr, mode="RGB").save(img_path)
            result = decode_blue3(img_path)

        self.assertFalse(result["format_valid"])
        self.assertIsNone(result["flag"])
        self.assertEqual(result["length"], 0)


if __name__ == "__main__":
    unittest.main()
