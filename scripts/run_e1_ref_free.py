"""Evaluate reference-free decoding variants for Sleepy Alarm (Step E1)."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from stegano.audio import (
    FLAG_PATTERN,
    _decode_symbols,
    decode_sleepy_alarm,
    kmeans_1d_three,
    project_iq_amplitudes,
)

STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUTPUT_PATH = ROOT / "results" / "e1_ref_free.json"


def evaluate_signal(
    name: str,
    signal: np.ndarray,
    sample_rate: int,
    expected_flag: str,
) -> dict:
    """Demodulate a 1D signal with the S7 I/Q + k-means pipeline."""
    amps = project_iq_amplitudes(signal, sample_rate)
    centers, labels = kmeans_1d_three(amps)
    decoded_text, separators, invalid_groups = _decode_symbols(labels)
    format_valid = bool(
        invalid_groups == 0 and FLAG_PATTERN.match(decoded_text) is not None
    )
    matched_chars = sum(a == b for a, b in zip(decoded_text, expected_flag))
    return {
        "variant": name,
        "symbols": int(len(amps)),
        "separators": separators,
        "invalid_groups": invalid_groups,
        "centroids": [round(float(c), 6) for c in centers],
        "matched_chars": matched_chars,
        "expected_length": len(expected_flag),
        "format_valid": format_valid,
        "exit_code": 0 if format_valid else 2,
        "decoded_text": decoded_text,
    }


def run_e1_variants(
    stego_path: Path = STEGO_PATH,
    reference_path: Path = ORIG_PATH,
) -> dict:
    """Compare reference baseline against 3 reference-free signal strategies."""
    ref_res = decode_sleepy_alarm(stego_path, reference_path=reference_path)
    expected_flag = ref_res["flag"] or ""

    stego, sr = sf.read(stego_path)
    left = stego[:, 0]
    right = stego[:, 1]
    lr_diff = left - right
    sos = butter(4, [7500.0, 8500.0], btype="bandpass", fs=sr, output="sos")

    variants = [
        evaluate_signal("lr_only", lr_diff, sr, expected_flag),
        evaluate_signal("bandpass_7500_8500", sosfiltfilt(sos, left), sr, expected_flag),
        evaluate_signal(
            "lr_plus_bandpass_7500_8500",
            sosfiltfilt(sos, lr_diff),
            sr,
            expected_flag,
        ),
    ]
    return {
        "challenge": "sleepy-alarm",
        "step": "E1",
        "input": "data/sleepy_alarm/morning_n_breakfast.mp3",
        "reference_baseline": {
            "flag": ref_res["flag"],
            "length": ref_res["length"],
            "invalid_groups": ref_res["invalid_groups"],
            "separators": ref_res["separators"],
            "format_valid": ref_res["format_valid"],
        },
        "variants": variants,
    }


def run_self_check() -> None:
    """Verify L - R cancellation on synthetic stereo audio carrying a test flag."""
    sr = 44100
    baud = 50
    sym_len = sr // baud
    text = "ictf{e1_self_check}"

    amps: list[float] = []
    for idx, ch in enumerate(text):
        if idx > 0:
            amps.append(0.0001)
        for bit in f"{ord(ch):08b}":
            amps.append(0.0020 if bit == "0" else 0.0050)

    t_sym = np.arange(sym_len, dtype=np.float64) / sr
    carrier = np.sin(2.0 * np.pi * 8000.0 * t_sym)
    ask_wave = np.concatenate([amp * carrier for amp in amps])

    rng = np.random.default_rng(123)
    n_samples = len(ask_wave)
    common_music = rng.normal(0.0, 0.15, size=n_samples)
    left = common_music.copy()
    left[: len(ask_wave)] += ask_wave

    res = evaluate_signal("lr_only", left - common_music, sr, text)
    assert res["format_valid"]
    assert res["invalid_groups"] == 0
    assert res["decoded_text"] == text


def main(argv: list[str] | None = None) -> int:
    """Run self-check or evaluate the 3 E1 reference-free variants."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    payload = run_e1_variants()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
