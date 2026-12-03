"""Evaluate least-squares gain matching across 12 gain trials (Step E2)."""

import json
from pathlib import Path
import sys

import numpy as np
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
OUTPUT_PATH = ROOT / "results" / "e2_gain_ls.json"
EXPECTED_FLAG = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"
GAINS = (0.25, 0.5, 0.75, 1.25, 1.5, 1.75)


def ls_align_and_subtract(
    stego: np.ndarray,
    reference: np.ndarray,
) -> tuple[int, float, np.ndarray]:
    """Align by cross-correlation and subtract LS-scaled reference on overlap."""
    lag, _, _ = align_and_subtract(stego, reference)
    s_left = stego[:, 0] if stego.ndim == 2 else stego
    r_left = reference[:, 0] if reference.ndim == 2 else reference
    residual = s_left.copy()
    if lag >= 0:
        overlap = min(len(s_left) - lag, len(r_left))
        s_ov = s_left[lag : lag + overlap]
        r_ov = r_left[:overlap]
        alpha = float(np.dot(s_ov, r_ov) / np.dot(r_ov, r_ov))
        residual[lag : lag + overlap] = s_ov - alpha * r_ov
    else:
        overlap = min(len(s_left), len(r_left) + lag)
        s_ov = s_left[:overlap]
        r_ov = r_left[-lag : -lag + overlap]
        alpha = float(np.dot(s_ov, r_ov) / np.dot(r_ov, r_ov))
        residual[:overlap] = s_ov - alpha * r_ov
    return lag, alpha, residual


def evaluate_residual(
    residual: np.ndarray,
    sample_rate: int,
    expected_flag: str = EXPECTED_FLAG,
) -> dict:
    """Decode residual via I/Q + 3-level k-means and score against expected_flag."""
    amps = project_iq_amplitudes(residual, sample_rate)
    _, labels = kmeans_1d_three(amps)
    decoded_text, separators, invalid_groups = _decode_symbols(labels)
    format_valid = bool(
        invalid_groups == 0 and FLAG_PATTERN.match(decoded_text) is not None
    )
    matched_chars = sum(a == b for a, b in zip(decoded_text, expected_flag))
    return {
        "format_valid": format_valid,
        "matched_chars": matched_chars,
        "expected_length": len(expected_flag),
        "invalid_groups": invalid_groups,
        "separators": separators,
    }


def _iq_amp_window(signal: np.ndarray, sample_rate: int, carrier_hz: float = 8000.0) -> float:
    """Compute phase-invariant 8 kHz amplitude over an arbitrary window."""
    t = np.arange(len(signal), dtype=np.float64) / sample_rate
    i_val = float(np.mean(signal * np.cos(2.0 * np.pi * carrier_hz * t)))
    q_val = float(np.mean(signal * np.sin(2.0 * np.pi * carrier_hz * t)))
    return 2.0 * float(np.hypot(i_val, q_val))


def measure_prefix_8khz(
    stego: np.ndarray,
    orig: np.ndarray,
    sample_rate: int,
    lag: int,
) -> dict:
    """Measure 8 kHz music amplitude in the unsubtracted 0..lag-1 prefix."""
    sym_len = sample_rate // 50
    sym0_left = _iq_amp_window(stego[:sym_len, 0], sample_rate)
    sym1_left = _iq_amp_window(stego[sym_len : 2 * sym_len, 0], sample_rate)
    sym0_right = _iq_amp_window(stego[:sym_len, 1], sample_rate)
    sym1_right = _iq_amp_window(stego[sym_len : 2 * sym_len, 1], sample_rate)
    orig_prefix_8k = _iq_amp_window(orig[:lag, 0], sample_rate)
    stego_right_prefix_8k = _iq_amp_window(stego[:lag, 1], sample_rate)

    return {
        "prefix_samples": int(lag),
        "stego_left_prefix_8khz_amp": round(_iq_amp_window(stego[:lag, 0], sample_rate), 6),
        "stego_right_prefix_8khz_amp": round(stego_right_prefix_8k, 6),
        "stego_right_prefix_rms": round(float(np.sqrt(np.mean(stego[:lag, 1] ** 2))), 6),
        "orig_left_start_8khz_amp": round(orig_prefix_8k, 6),
        "orig_left_start_rms": round(float(np.sqrt(np.mean(orig[:lag, 0] ** 2))), 6),
        "sym0_left_8khz_amp": round(sym0_left, 6),
        "sym0_right_8khz_amp": round(sym0_right, 6),
        "sym1_left_8khz_amp": round(sym1_left, 6),
        "sym1_right_8khz_amp": round(sym1_right, 6),
        "carrier_to_music_ratio_vs_orig_start": round(sym1_left / max(orig_prefix_8k, 1e-12), 1),
    }


def run_e2_experiment(
    stego_path: Path = STEGO_PATH,
    orig_path: Path = ORIG_PATH,
) -> dict:
    """Run all 12 clipped gain trials (raw vs LS-normalized) and prefix check."""
    stego, sr = sf.read(stego_path)
    orig, _ = sf.read(orig_path)
    base_lag, _, _ = align_and_subtract(stego, orig)

    trials: list[dict] = []
    for side in ("stego", "reference"):
        src = stego if side == "stego" else orig
        peak_orig = float(np.max(np.abs(src)))
        for gain in GAINS:
            scaled = src * gain
            clipped_total = int(np.sum(np.abs(scaled) > 1.0))
            clipped_left = int(np.sum(np.abs(scaled[:, 0]) > 1.0))
            mod = np.clip(scaled, -1.0, 1.0)
            s_in = mod if side == "stego" else stego
            r_in = mod if side == "reference" else orig

            _, _, res_raw = align_and_subtract(s_in, r_in)
            _, alpha, res_ls = ls_align_and_subtract(s_in, r_in)
            trials.append(
                {
                    "side": side,
                    "gain": gain,
                    "peak_before_clip": round(peak_orig * gain, 6),
                    "clipped_samples": clipped_total,
                    "clipped_left_samples": clipped_left,
                    "raw": evaluate_residual(res_raw, sr),
                    "ls_normalized": {
                        "alpha": round(alpha, 6),
                        **evaluate_residual(res_ls, sr),
                    },
                }
            )

    raw_pass = sum(1 for t in trials if t["raw"]["format_valid"])
    ls_pass = sum(1 for t in trials if t["ls_normalized"]["format_valid"])
    return {
        "challenge": "sleepy-alarm",
        "step": "E2",
        "stego_peak": round(float(np.max(np.abs(stego))), 6),
        "reference_peak": round(float(np.max(np.abs(orig))), 6),
        "summary": {
            "total_trials": len(trials),
            "raw_pass": raw_pass,
            "ls_pass": ls_pass,
        },
        "prefix_8khz": measure_prefix_8khz(stego, orig, sr, base_lag),
        "trials": trials,
    }


def run_self_check() -> None:
    """Verify LS gain recovery (alpha=0.5) on synthetic lagged stereo audio."""
    sr = 44100
    sym_len = sr // 50
    text = "ictf{e2_self_check}"
    amps: list[float] = []
    for idx, ch in enumerate(text):
        if idx > 0:
            amps.append(0.0001)
        for bit in f"{ord(ch):08b}":
            amps.append(0.0020 if bit == "0" else 0.0050)

    t_sym = np.arange(sym_len, dtype=np.float64) / sr
    ask_wave = np.concatenate([a * np.sin(2.0 * np.pi * 8000.0 * t_sym) for a in amps])

    lag = 441
    rng = np.random.default_rng(7)
    ref_audio = rng.normal(0.0, 0.15, size=(len(ask_wave) - lag, 2))
    stego_audio = np.zeros((len(ask_wave), 2), dtype=np.float64)
    stego_audio[lag:] = 0.5 * ref_audio
    stego_audio[:, 0] += 0.5 * ask_wave

    got_lag, alpha, res_ls = ls_align_and_subtract(stego_audio, ref_audio)
    scored = evaluate_residual(res_ls, sr, expected_flag=text)
    assert got_lag == lag
    assert abs(alpha - 0.5) < 0.01
    assert scored["format_valid"]
    assert scored["matched_chars"] == len(text)


def main(argv: list[str] | None = None) -> int:
    """Run self-check or execute all 12 E2 gain trials and print summary."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    payload = run_e2_experiment()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    s = payload["summary"]
    p = payload["prefix_8khz"]
    print(f"E2 Gain LS Summary: raw_pass={s['raw_pass']}/12, ls_pass={s['ls_pass']}/12")
    print("side      gain  clip_L | RAW(ok/inv)     | LS(alpha, ok/inv)")
    for t in payload["trials"]:
        r = t["raw"]
        l = t["ls_normalized"]
        print(
            f"{t['side']:9s} x{t['gain']:<4} {t['clipped_left_samples']:6d} | "
            f"{str(r['format_valid']):5s} {r['matched_chars']:2d}/39 i={r['invalid_groups']:<3d} | "
            f"a={l['alpha']:.4f} {str(l['format_valid']):5s} {l['matched_chars']:2d}/39 i={l['invalid_groups']}"
        )
    print(
        f"Prefix 0..{p['prefix_samples']-1}: stego_R_8k={p['stego_right_prefix_8khz_amp']:.6f}, "
        f"orig_L_8k={p['orig_left_start_8khz_amp']:.6f}, "
        f"sym0_L={p['sym0_left_8khz_amp']:.6f}, sym1_L={p['sym1_left_8khz_amp']:.6f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
