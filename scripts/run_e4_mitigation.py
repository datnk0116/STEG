"""Evaluate audio sanitization mitigations on Sleepy Alarm stego (Step E4)."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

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
    align_and_subtract,
    kmeans_1d_three,
    project_iq_amplitudes,
)

STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUTPUT_PATH = ROOT / "results" / "robustness" / "sleepy_e4_mitigation.json"
EXPECTED_FLAG = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"


def _evaluate_mitigation(
    name: str,
    stego_mod: np.ndarray,
    orig: np.ndarray,
    sample_rate: int,
    ref_labels: np.ndarray,
) -> dict:
    """Decode mitigated stego via the S7 pipeline and compute BER/SER vs baseline."""
    lag, corr, residual = align_and_subtract(stego_mod, orig)
    amps = project_iq_amplitudes(residual, sample_rate)
    _, labels = kmeans_1d_three(amps)
    decoded_text, separators, invalid_groups = _decode_symbols(labels)
    flag_readable = bool(
        invalid_groups == 0 and FLAG_PATTERN.match(decoded_text) is not None
    )
    matched_chars = sum(a == b for a, b in zip(decoded_text, EXPECTED_FLAG))

    n_cmp = min(len(labels), len(ref_labels))
    sym_errors = int(np.sum(labels[:n_cmp] != ref_labels[:n_cmp]))
    bit_mask = ref_labels[:n_cmp] != 0
    bit_total = int(np.sum(bit_mask))
    bit_errors = int(np.sum(labels[:n_cmp][bit_mask] != ref_labels[:n_cmp][bit_mask]))

    return {
        "mitigation": name,
        "lag_samples": lag,
        "correlation": round(corr, 6),
        "mean_8khz_amp": round(float(np.mean(amps)), 6),
        "bit_errors": bit_errors,
        "bit_total": bit_total,
        "bit_error_rate_pct": round(bit_errors / max(bit_total, 1) * 100.0, 2),
        "symbol_errors": sym_errors,
        "symbol_error_rate_pct": round(sym_errors / max(n_cmp, 1) * 100.0, 2),
        "matched_chars": matched_chars,
        "expected_length": len(EXPECTED_FLAG),
        "invalid_groups": invalid_groups,
        "separators": separators,
        "flag_readable": flag_readable,
        "decoded_text": decoded_text,
    }


def _reencode_mp3(src_path: Path, bitrate: str, tmp_dir: Path) -> tuple[np.ndarray, int]:
    """Re-encode stego MP3 at the requested bitrate with FFmpeg and load PCM."""
    out_mp3 = tmp_dir / f"stego_{bitrate}.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(src_path),
            "-codec:a",
            "libmp3lame",
            "-b:a",
            bitrate,
            str(out_mp3),
        ],
        check=True,
    )
    return sf.read(out_mp3)


def run_e4_mitigations(
    stego_path: Path = STEGO_PATH,
    orig_path: Path = ORIG_PATH,
) -> dict:
    """Apply filters and MP3 re-encoding to stego only and score S7 decoding."""
    stego, sr = sf.read(stego_path)
    orig, _ = sf.read(orig_path)

    _, _, base_res = align_and_subtract(stego, orig)
    base_amps = project_iq_amplitudes(base_res, sr)
    _, ref_labels = kmeans_1d_three(base_amps)

    sos_bs = butter(4, [7500.0, 8500.0], btype="bandstop", fs=sr, output="sos")
    sos_lp = butter(4, 7500.0, btype="lowpass", fs=sr, output="sos")

    baseline = _evaluate_mitigation("baseline", stego, orig, sr, ref_labels)
    results = [
        _evaluate_mitigation(
            "bandstop_7.5_8.5k", sosfiltfilt(sos_bs, stego, axis=0), orig, sr, ref_labels
        ),
        _evaluate_mitigation(
            "lowpass_7.5k", sosfiltfilt(sos_lp, stego, axis=0), orig, sr, ref_labels
        ),
    ]

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for br in ("128k", "96k", "64k"):
            reenc, reenc_sr = _reencode_mp3(stego_path, br, tmp_dir)
            if reenc_sr != sr:
                raise ValueError(f"Unexpected sample rate {reenc_sr} for mp3_{br}")
            results.append(
                _evaluate_mitigation(f"mp3_{br}", reenc, orig, sr, ref_labels)
            )

    blocked = sum(1 for item in results if not item["flag_readable"])
    return {
        "challenge": "sleepy-alarm",
        "step": "E4",
        "stego_input": "data/sleepy_alarm/morning_n_breakfast.mp3",
        "reference_input": "data/sleepy_alarm/morning_n_breakfast_original.mp3",
        "summary": {
            "mitigations_tested": len(results),
            "mitigations_blocking_flag": blocked,
        },
        "baseline": baseline,
        "mitigations": results,
    }


def run_self_check() -> None:
    """Verify band-stop (>95%) and low-pass (>50%) attenuate an 8 kHz tone."""
    sr = 44100
    t = np.arange(sr // 5, dtype=np.float64) / sr
    tone = 0.005 * np.sin(2.0 * np.pi * 8000.0 * t)
    sos_bs = butter(4, [7500.0, 8500.0], btype="bandstop", fs=sr, output="sos")
    sos_lp = butter(4, 7500.0, btype="lowpass", fs=sr, output="sos")
    amp_bs = float(np.mean(project_iq_amplitudes(sosfiltfilt(sos_bs, tone), sr, duration_sec=0.2)))
    amp_lp = float(np.mean(project_iq_amplitudes(sosfiltfilt(sos_lp, tone), sr, duration_sec=0.2)))
    assert amp_bs < 0.005 * 0.05
    assert amp_lp < 0.005 * 0.50


def main(argv: list[str] | None = None) -> int:
    """Run self-check or execute all E4 sanitization mitigations."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    payload = run_e4_mitigations()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print("Mitigation         | BER(312b) | SER(350s) | match | inv | 8k_amp   | readable")
    for item in [payload["baseline"], *payload["mitigations"]]:
        print(
            f"{item['mitigation']:18s} | {item['bit_error_rate_pct']:7.2f}%  | "
            f"{item['symbol_error_rate_pct']:7.2f}%  | {item['matched_chars']:2d}/39 | "
            f"{item['invalid_groups']:3d} | {item['mean_8khz_amp']:.6f} | "
            f"{item['flag_readable']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
