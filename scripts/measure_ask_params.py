"""Re-measure 8 kHz ASK parameters directly from the subtracted residual signal."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy.signal import periodogram
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from stegano.audio import align_and_subtract, kmeans_1d_three

STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUTPUT_PATH = ROOT / "results" / "ask_params.json"


def measure_ask_params(
    full_residual: np.ndarray,
    aligned_residual: np.ndarray,
    sample_rate: int,
) -> dict:
    """Measure carrier frequency, symbol period, and carrier drop-off time."""
    freqs, power = periodogram(aligned_residual, fs=sample_rate)
    carrier_peak_hz = float(freqs[int(np.argmax(power))])
    band_low = round(carrier_peak_hz - 100.0, 2)
    band_high = round(carrier_peak_hz + 100.0, 2)
    band_mask = (freqs >= carrier_peak_hz - 100.0) & (
        freqs <= carrier_peak_hz + 100.0
    )
    total_power = float(power.sum())
    band_ratio = (
        float(power[band_mask].sum() / total_power) if total_power > 0.0 else 0.0
    )

    win = max(1, round(0.005 * sample_rate))
    t = np.arange(len(full_residual), dtype=np.float64) / sample_rate
    baseband = full_residual * np.exp(-2j * np.pi * carrier_peak_hz * t)
    env = 2.0 * np.abs(np.convolve(baseband, np.ones(win) / win, mode="same"))

    rough_thr = 0.1 * float(np.percentile(env, 99))
    rough_active = np.where(env > rough_thr)[0]
    rough_end = int(rough_active[-1]) if len(rough_active) > 0 else len(env) - 1

    step = max(1, win // 2)
    centers, _ = kmeans_1d_three(env[: rough_end + 1 : step])
    th1 = 0.5 * float(centers[0] + centers[1])
    th2 = 0.5 * float(centers[1] + centers[2])

    active = np.where(env > th1)[0]
    carrier_end_sample = int(active[-1]) if len(active) > 0 else 0
    carrier_end_sec = float(carrier_end_sample / sample_rate)

    quantized = np.digitize(env[: carrier_end_sample + 1], [th1, th2])
    raw_trans = np.where(np.diff(quantized) != 0)[0]
    clean_trans: list[int] = []
    for idx in raw_trans:
        if not clean_trans or int(idx) - clean_trans[-1] >= 2 * win:
            clean_trans.append(int(idx))

    diffs = np.diff(np.array(clean_trans, dtype=np.float64))
    p25 = float(np.percentile(diffs, 25))
    single = diffs[(diffs >= 0.5 * p25) & (diffs <= 1.5 * p25)]
    symbol_samples = float(np.mean(single))
    symbol_period_ms = (symbol_samples / sample_rate) * 1000.0
    estimated_baud = sample_rate / symbol_samples

    return {
        "sample_rate": int(sample_rate),
        "carrier_peak_hz": round(carrier_peak_hz, 2),
        "band_hz": [band_low, band_high],
        "band_power_ratio": round(band_ratio, 6),
        "band_power_percent": round(band_ratio * 100.0, 2),
        "transition_count": len(clean_trans),
        "single_symbol_intervals": int(len(single)),
        "symbol_samples": round(symbol_samples, 2),
        "symbol_period_ms": round(symbol_period_ms, 2),
        "estimated_baud": round(estimated_baud, 2),
        "carrier_end_sample": carrier_end_sample,
        "carrier_end_sec": round(carrier_end_sec, 4),
    }


def run_self_check() -> None:
    """Verify parameter measurement on a synthetic 8 kHz, 50 baud, 2.0 s ASK signal."""
    sr = 44100
    baud = 50
    sym_len = sr // baud
    n_syms = int(2.0 * baud)
    rng = np.random.default_rng(7)
    levels = rng.choice([0.0001, 0.0020, 0.0050], size=n_syms, p=[0.12, 0.44, 0.44])
    levels[0] = 0.0050
    levels[-1] = 0.0050

    t_sym = np.arange(sym_len, dtype=np.float64) / sr
    carrier = np.sin(2.0 * np.pi * 8000.0 * t_sym)
    active = np.concatenate([amp * carrier for amp in levels])

    full_sig = np.zeros(int(3.0 * sr), dtype=np.float64)
    full_sig[: len(active)] = active
    res = measure_ask_params(full_sig, full_sig, sr)

    assert abs(res["carrier_peak_hz"] - 8000.0) <= 2.0
    assert res["band_power_percent"] > 90.0
    assert abs(res["estimated_baud"] - 50.0) <= 1.5
    assert abs(res["carrier_end_sec"] - 2.0) <= 0.02


def main(argv: list[str] | None = None) -> int:
    """Run self-check or measure ASK parameters on Sleepy Alarm residual."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    stego, sr = sf.read(STEGO_PATH)
    orig, orig_sr = sf.read(ORIG_PATH)
    if sr != orig_sr:
        raise ValueError("Sample rate mismatch between stego and reference audio.")

    lag, _, full_residual = align_and_subtract(stego, orig)
    overlap = min(len(stego) - lag, len(orig))
    aligned_residual = stego[lag : lag + overlap, 0] - orig[:overlap, 0]

    params = measure_ask_params(full_residual, aligned_residual, sr)
    payload = {
        "challenge": "sleepy-alarm",
        "stego_input": "data/sleepy_alarm/morning_n_breakfast.mp3",
        "reference_input": "data/sleepy_alarm/morning_n_breakfast_original.mp3",
        "alignment_lag_samples": lag,
        **params,
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
