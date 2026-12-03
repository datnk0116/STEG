"""Decoder for the Blue 3 diagonal RGB-delta steganography challenge."""

from pathlib import Path
import re

import numpy as np
from PIL import Image

FLAG_PATTERN = re.compile(r"^byuctf\{[0-9a-zA-Z_]*\}$")


def _detect_background_color(arr: np.ndarray) -> np.ndarray:
    """Return the most frequent RGB pixel color in an image array."""
    pixels = arr.reshape(-1, 3)
    colors, counts = np.unique(pixels, axis=0, return_counts=True)
    return colors[int(np.argmax(counts))]


def decode_diagonal_grid(delta_map: np.ndarray, grid_n: int) -> str | None:
    """Decode ASCII characters from main-diagonal blocks of an n x n grid."""
    side = min(delta_map.shape[0], delta_map.shape[1])
    block_size = side // grid_n
    if block_size < 1:
        return None

    chars = []
    for i in range(grid_n):
        start = i * block_size
        end = start + block_size
        code = int(delta_map[start:end, start:end].sum())
        if code < 32 or code > 126:
            return None
        chars.append(chr(code))
    return "".join(chars)


def decode_blue3(
    image_path: str | Path,
    min_n: int = 2,
    max_n: int = 512,
) -> dict:
    """Scan grid sizes n in [min_n, max_n] and return the decoded Blue 3 flag."""
    path = Path(image_path)
    with Image.open(path) as img:
        rgb_img = img.convert("RGB")
        width, height = rgb_img.size
        arr = np.asarray(rgb_img, dtype=np.int32)

    background = _detect_background_color(arr)
    delta_map = np.abs(arr - background).sum(axis=2)
    background_rgb = [int(background[0]), int(background[1]), int(background[2])]

    upper_n = min(max_n, min(height, width))
    lower_n = max(2, min_n)

    for grid_n in range(lower_n, upper_n + 1):
        candidate = decode_diagonal_grid(delta_map, grid_n)
        if candidate is not None and FLAG_PATTERN.match(candidate):
            return {
                "challenge": "blue3",
                "input": str(image_path),
                "image_size": [width, height],
                "background_rgb": background_rgb,
                "grid_n": grid_n,
                "block_size": min(height, width) // grid_n,
                "flag": candidate,
                "length": len(candidate),
                "format_valid": True,
            }

    return {
        "challenge": "blue3",
        "input": str(image_path),
        "image_size": [width, height],
        "background_rgb": background_rgb,
        "grid_n": None,
        "block_size": None,
        "flag": None,
        "length": 0,
        "format_valid": False,
    }
