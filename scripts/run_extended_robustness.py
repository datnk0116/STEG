"""Run extended robustness matrices for Blue 3 (9 variants) and Sleepy Alarm (23 trials)."""

import json
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy.signal import butter, resample_poly, sosfiltfilt
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from stegano.audio import (
    FLAG_PATTERN as AUDIO_FLAG_PATTERN,
    _decode_symbols,
    align_and_subtract,
    kmeans_1d_three,
    project_iq_amplitudes,
)
from stegano.image import _detect_background_color, decode_blue3

BLUE3_PATH = ROOT / "data" / "blue3" / "blue.png"
STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUT_BLUE3 = ROOT / "results" / "robustness" / "blue3_extended_robustness.json"
OUT_SLEEPY = ROOT / "results" / "robustness" / "sleepy_alarm_robustness_matrix.json"

EXPECTED_BLUE3 = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"
EXPECTED_SLEEPY = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"
GAINS = (0.25, 0.5, 0.75, 1.25, 1.5, 1.75)


def _score_blue3_image(img: Image.Image, tmp_dir: Path, name: str) -> dict:
    """Decode one Blue 3 image variant and count matching n=50 diagonal blocks."""
    out_png = tmp_dir / f"{name}.png"
    img.save(out_png)
    decoded = decode_blue3(out_png)

    arr = np.asarray(img, dtype=np.int32)
    bg = _detect_background_color(arr)
    delta_map = np.abs(arr - bg).sum(axis=2)
    block_size = min(delta_map.shape[0], delta_map.shape[1]) // len(EXPECTED_BLUE3)
    matched_positions = 0
    if block_size >= 1:
        for i, ch in enumerate(EXPECTED_BLUE3):
            start = i * block_size
            end = start + block_size
            if int(delta_map[start:end, start:end].sum()) == ord(ch):
                matched_positions += 1

    return {
        "name": name,
        "format_valid": bool(decoded["format_valid"]),
        "matched_positions": matched_positions,
        "expected_length": len(EXPECTED_BLUE3),
        "grid_n": decoded["grid_n"],
        "flag": decoded["flag"],
    }


def evaluate_blue3_matrix(image_path: Path = BLUE3_PATH) -> dict:
    """Evaluate Blue 3 baseline separately plus 9 image transforms."""
    img = Image.open(image_path).convert("RGB")
    arr0 = np.asarray(img, dtype=np.float64)
    rng = np.random.default_rng(42)

    def add_noise(sigma: float) -> Image.Image:
        noisy = np.clip(np.rint(arr0 + rng.normal(0.0, sigma, arr0.shape)), 0, 255)
        return Image.fromarray(noisy.astype(np.uint8), mode="RGB")

    variant_images = [
        ("brightness_0.9", ImageEnhance.Brightness(img).enhance(0.9)),
        ("brightness_1.1", ImageEnhance.Brightness(img).enhance(1.1)),
        ("contrast_0.9", ImageEnhance.Contrast(img).enhance(0.9)),
        ("contrast_1.1", ImageEnhance.Contrast(img).enhance(1.1)),
        ("blur_0.3", img.filter(ImageFilter.GaussianBlur(radius=0.3))),
        ("crop_16px", img.crop((16, 16, img.width, img.height))),
        ("noise_sigma_0.5", add_noise(0.5)),
        ("noise_sigma_1.0", add_noise(1.0)),
        ("noise_sigma_2.0", add_noise(2.0)),
    ]

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        baseline = _score_blue3_image(img, tmp_dir, "baseline")
        variants = [_score_blue3_image(im, tmp_dir, name) for name, im in variant_images]

    variants_pass = sum(1 for item in variants if item["format_valid"])
    return {
        "challenge": "blue3",
        "step": "E3",
        "input": "data/blue3/blue.png",
        "summary": {
            "baseline_pass": int(baseline["format_valid"]),
            "variants_pass": variants_pass,
            "variants_total": len(variants),
        },
        "baseline": baseline,
        "variants": variants,
    }


def _add_awgn(signal: np.ndarray, snr_db: float, seed: int) -> np.ndarray:
    """Add deterministic white Gaussian noise at the requested SNR in dB."""
    rng = np.random.default_rng(seed)
    sig_power = float(np.mean(signal ** 2))
    noise_std = np.sqrt(sig_power / (10.0 ** (snr_db / 10.0)))
    return np.clip(signal + rng.normal(0.0, noise_std, signal.shape), -1.0, 1.0)


def _resample_roundtrip(signal: np.ndarray, factor: int = 2) -> np.ndarray:
    """Downsample by factor and upsample back to original length."""
    down = resample_poly(signal, 1, factor, axis=0)
    up = resample_poly(down, factor, 1, axis=0)
    return np.clip(up[: len(signal)], -1.0, 1.0)


def _score_sleepy_pair(
    stego: np.ndarray,
    orig: np.ndarray,
    sample_rate: int,
    side: str,
    transform: str,
) -> dict:
    """Align, subtract, demodulate, and score one Sleepy Alarm trial."""
    lag, corr, residual = align_and_subtract(stego, orig)
    amps = project_iq_amplitudes(residual, sample_rate)
    _, labels = kmeans_1d_three(amps)
    decoded_text, separators, invalid_groups = _decode_symbols(labels)
    format_valid = bool(
        invalid_groups == 0 and AUDIO_FLAG_PATTERN.match(decoded_text) is not None
    )
    matched_chars = sum(a == b for a, b in zip(decoded_text, EXPECTED_SLEEPY))
    return {
        "side": side,
        "transform": transform,
        "format_valid": format_valid,
        "matched_chars": matched_chars,
        "expected_length": len(EXPECTED_SLEEPY),
        "invalid_groups": invalid_groups,
        "separators": separators,
        "lag_samples": lag,
        "correlation": round(corr, 6),
    }


def evaluate_sleepy_matrix(
    stego_path: Path = STEGO_PATH,
    orig_path: Path = ORIG_PATH,
) -> dict:
    """Evaluate Sleepy Alarm baseline separately plus 22 variants (23 trials)."""
    stego, sr = sf.read(stego_path)
    orig, _ = sf.read(orig_path)
    sos_bp = butter(4, [7500.0, 8500.0], btype="bandpass", fs=sr, output="sos")

    baseline = _score_sleepy_pair(stego, orig, sr, "none", "baseline")
    variants: list[dict] = []
    for side in ("stego", "reference"):
        src = stego if side == "stego" else orig
        transforms = [
            *[(f"gain_{g}", np.clip(src * g, -1.0, 1.0)) for g in GAINS],
            ("noise_30dB", _add_awgn(src, 30.0, 101)),
            ("noise_20dB", _add_awgn(src, 20.0, 102)),
            ("noise_10dB", _add_awgn(src, 10.0, 103)),
            ("bandpass_7.5_8.5k", sosfiltfilt(sos_bp, src, axis=0)),
            ("resample_22050", _resample_roundtrip(src, 2)),
        ]
        for tname, mod in transforms:
            s_in = mod if side == "stego" else stego
            r_in = mod if side == "reference" else orig
            variants.append(_score_sleepy_pair(s_in, r_in, sr, side, tname))

    variants_pass = sum(1 for item in variants if item["format_valid"])
    return {
        "challenge": "sleepy-alarm",
        "step": "E3",
        "stego_input": "data/sleepy_alarm/morning_n_breakfast.mp3",
        "reference_input": "data/sleepy_alarm/morning_n_breakfast_original.mp3",
        "summary": {
            "baseline_pass": int(baseline["format_valid"]),
            "variants_pass": variants_pass,
            "variants_total": len(variants),
            "total_trials": 1 + len(variants),
        },
        "baseline": baseline,
        "variants": variants,
    }


def run_self_check() -> None:
    """Verify blur_0.3 preserves diagonal block deltas and resample preserves 8 kHz."""
    arr = np.full((80, 80, 3), [64, 77, 205], dtype=np.uint8)
    arr[2, 2, 0] += 10
    blurred = np.asarray(
        Image.fromarray(arr, mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.3)),
        dtype=np.int32,
    )
    assert int(np.abs(blurred[:10, :10] - np.array([64, 77, 205])).sum()) == 10

    sr = 44100
    t = np.arange(sr // 10, dtype=np.float64) / sr
    tone = 0.005 * np.sin(2.0 * np.pi * 8000.0 * t)[:, None]
    rt = _resample_roundtrip(tone, 2)[:, 0]
    amps = project_iq_amplitudes(rt, sr, duration_sec=0.1)
    assert abs(float(np.mean(amps)) - 0.005) < 0.0005


def main(argv: list[str] | None = None) -> int:
    """Run self-check or execute both E3 robustness matrices."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    blue3 = evaluate_blue3_matrix()
    sleepy = evaluate_sleepy_matrix()
    OUT_BLUE3.parent.mkdir(parents=True, exist_ok=True)
    OUT_BLUE3.write_text(json.dumps(blue3, indent=2) + "\n", encoding="utf-8")
    OUT_SLEEPY.write_text(json.dumps(sleepy, indent=2) + "\n", encoding="utf-8")

    b_sum = blue3["summary"]
    s_sum = sleepy["summary"]
    print(
        f"Blue 3: baseline={b_sum['baseline_pass']}/1, "
        f"variants={b_sum['variants_pass']}/{b_sum['variants_total']}"
    )
    b0 = blue3["baseline"]
    print(f"  baseline         | valid={str(b0['format_valid']):5s} | {b0['matched_positions']:2d}/50")
    for item in blue3["variants"]:
        print(
            f"  {item['name']:16s} | valid={str(item['format_valid']):5s} | "
            f"{item['matched_positions']:2d}/50"
        )

    print(
        f"Sleepy Alarm: baseline={s_sum['baseline_pass']}/1, "
        f"variants={s_sum['variants_pass']}/{s_sum['variants_total']} "
        f"(total={s_sum['total_trials']} trials)"
    )
    s0 = sleepy["baseline"]
    print(
        f"  baseline                   | valid={str(s0['format_valid']):5s} | "
        f"{s0['matched_chars']:2d}/39 | inv={s0['invalid_groups']:3d} | corr={s0['correlation']:.4f}"
    )
    for item in sleepy["variants"]:
        print(
            f"  {item['side']:9s} {item['transform']:17s} | valid={str(item['format_valid']):5s} | "
            f"{item['matched_chars']:2d}/39 | inv={item['invalid_groups']:3d} | corr={item['correlation']:.4f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
