"""Evaluate Blue 3 image sanitization mitigations (Step E5) and print E3-E5 summary."""

import json
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from stegano.image import _detect_background_color, decode_blue3

BLUE3_PATH = ROOT / "data" / "blue3" / "blue.png"
ROB_DIR = ROOT / "results" / "robustness"
OUT_E5 = ROB_DIR / "blue3_e5_mitigation.json"
EXPECTED_BLUE3 = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"


def _score_blue3(img: Image.Image, tmp_dir: Path, name: str) -> dict:
    """Save image as PNG, decode via Blue 3 decoder, and count exact n=50 blocks."""
    out_png = tmp_dir / f"{name}.png"
    img.save(out_png)
    decoded = decode_blue3(out_png)

    arr = np.asarray(img, dtype=np.int32)
    bg = _detect_background_color(arr)
    delta_map = np.abs(arr - bg).sum(axis=2)
    block_size = min(delta_map.shape[0], delta_map.shape[1]) // len(EXPECTED_BLUE3)
    matched = sum(
        1
        for i, ch in enumerate(EXPECTED_BLUE3)
        if int(delta_map[i * block_size : (i + 1) * block_size, i * block_size : (i + 1) * block_size].sum())
        == ord(ch)
    )
    return {
        "mitigation": name,
        "format_valid": bool(decoded["format_valid"]),
        "matched_positions": matched,
        "expected_length": len(EXPECTED_BLUE3),
        "grid_n": decoded["grid_n"],
        "flag_readable": bool(decoded["format_valid"]),
    }


def _jpeg_roundtrip(img: Image.Image, quality: int, tmp_dir: Path) -> Image.Image:
    """Compress image as JPEG at quality, reload RGB, and return PIL Image."""
    jpg_path = tmp_dir / f"tmp_q{quality}.jpg"
    img.save(jpg_path, format="JPEG", quality=quality)
    with Image.open(jpg_path) as reloaded:
        return reloaded.convert("RGB")


def run_e5_mitigations(image_path: Path = BLUE3_PATH) -> dict:
    """Evaluate 5 Blue 3 sanitization mitigations plus baseline reference."""
    img = Image.open(image_path).convert("RGB")
    down_size = (round(img.width * 0.99), round(img.height * 0.99))

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        baseline = _score_blue3(img, tmp_dir, "baseline")
        trials = [
            ("blur_0.5", img.filter(ImageFilter.GaussianBlur(radius=0.5))),
            ("blur_1.0", img.filter(ImageFilter.GaussianBlur(radius=1.0))),
            ("jpeg_q95_png", _jpeg_roundtrip(img, 95, tmp_dir)),
            ("jpeg_q75_png", _jpeg_roundtrip(img, 75, tmp_dir)),
            (
                "resize_99pct_back",
                img.resize(down_size, Image.Resampling.BILINEAR).resize(
                    (img.width, img.height), Image.Resampling.BILINEAR
                ),
            ),
        ]
        results = [_score_blue3(im, tmp_dir, name) for name, im in trials]

    blocked = sum(1 for item in results if not item["flag_readable"])
    return {
        "challenge": "blue3",
        "step": "E5",
        "input": "data/blue3/blue.png",
        "summary": {
            "mitigations_tested": len(results),
            "mitigations_blocking_flag": blocked,
        },
        "baseline": baseline,
        "mitigations": results,
    }


def print_e3_e5_summary() -> None:
    """Print a compact one-screen summary of E3, E4, and E5 results from JSON."""
    e3_img = json.loads((ROB_DIR / "blue3_extended_robustness.json").read_text(encoding="utf-8"))
    e3_aud = json.loads((ROB_DIR / "sleepy_alarm_robustness_matrix.json").read_text(encoding="utf-8"))
    e4_aud = json.loads((ROB_DIR / "sleepy_e4_mitigation.json").read_text(encoding="utf-8"))
    e5_img = json.loads(OUT_E5.read_text(encoding="utf-8"))

    print("=== E3-E5 Robustness & Sanitization Summary ===")
    b3s = e3_img["summary"]
    s3s = e3_aud["summary"]
    print(
        f"[E3] Blue 3: baseline={b3s['baseline_pass']}/1, variants={b3s['variants_pass']}/{b3s['variants_total']} "
        "(blur_0.3=50/50 PASS; brightness_0.9=47/50 FAIL)"
    )
    print(
        f"[E3] Sleepy: baseline={s3s['baseline_pass']}/1, variants={s3s['variants_pass']}/{s3s['variants_total']} "
        f"(total={s3s['total_trials']} trials)"
    )
    print("[E4] Sleepy Alarm Mitigations (stego only):")
    for m in e4_aud["mitigations"]:
        print(
            f"  {m['mitigation']:18s} | BER={m['bit_error_rate_pct']:5.2f}% | "
            f"match={m['matched_chars']:2d}/39 | readable={m['flag_readable']}"
        )
    print("[E5] Blue 3 Mitigations (replacing blur_0.3):")
    for m in e5_img["mitigations"]:
        print(
            f"  {m['mitigation']:18s} | match={m['matched_positions']:2d}/50 | "
            f"readable={m['flag_readable']}"
        )


def run_self_check() -> None:
    """Verify blur_1.0 alters a synthetic 10x10 diagonal delta block."""
    arr = np.full((80, 80, 3), [64, 77, 205], dtype=np.uint8)
    arr[5, 5, 0] += 5
    blurred = np.asarray(
        Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=1.0)),
        dtype=np.int32,
    )
    assert int(np.abs(blurred[:10, :10] - np.array([64, 77, 205])).sum()) != 5


def main(argv: list[str] | None = None) -> int:
    """Run self-check, E5 mitigations, or print the compact E3-E5 summary."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0
    if "--summary-e3-e5" in args:
        print_e3_e5_summary()
        return 0

    payload = run_e5_mitigations()
    OUT_E5.parent.mkdir(parents=True, exist_ok=True)
    OUT_E5.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print("Mitigation         | valid | matched | readable")
    for item in [payload["baseline"], *payload["mitigations"]]:
        print(
            f"{item['mitigation']:18s} | {str(item['format_valid']):5s} | "
            f"{item['matched_positions']:2d}/50   | {item['flag_readable']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
