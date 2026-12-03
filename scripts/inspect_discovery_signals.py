"""Inspect and plot spectral power before and after reference subtraction."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy.signal import correlate, correlation_lags, periodogram
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUTPUT_PATH = ROOT / "results" / "discovery-signals.json"
FIGURE_PATH = ROOT / "report" / "figures" / "sleepy_s5_psd_before_after.svg"


def inspect_periodogram(
    signal: np.ndarray,
    sample_rate: int,
    band_low: float = 7900.0,
    band_high: float = 8100.0,
) -> dict:
    """Compute dominant peak frequency and power share in [band_low, band_high]."""
    freqs, power = periodogram(signal, fs=sample_rate)
    total_power = float(power.sum())
    dominant_idx = int(np.argmax(power))

    band_mask = (freqs >= band_low) & (freqs <= band_high)
    band_freqs = freqs[band_mask]
    band_power = power[band_mask]
    band_peak_idx = int(np.argmax(band_power))
    band_ratio = float(band_power.sum() / total_power) if total_power > 0.0 else 0.0

    return {
        "sample_rate": int(sample_rate),
        "samples": int(signal.shape[0]),
        "duration_sec": round(float(signal.shape[0] / sample_rate), 6),
        "dominant_peak_hz": round(float(freqs[dominant_idx]), 2),
        "band_hz": [band_low, band_high],
        "band_peak_hz": round(float(band_freqs[band_peak_idx]), 2),
        "band_power_ratio": round(band_ratio, 6),
        "band_power_percent": round(band_ratio * 100.0, 4),
    }


def align_and_subtract_left(
    stego: np.ndarray,
    original: np.ndarray,
) -> tuple[int, np.ndarray, np.ndarray]:
    """Align left channels by cross-correlation and subtract the reference."""
    stego_left = stego[:, 0]
    orig_left = original[:, 0]
    corr = correlate(stego_left, orig_left, mode="full", method="fft")
    lags = correlation_lags(len(stego_left), len(orig_left), mode="full")
    lag = int(lags[int(np.argmax(corr))])

    if lag >= 0:
        overlap = min(len(stego_left) - lag, len(orig_left))
        aligned_residual = stego_left[lag : lag + overlap] - orig_left[:overlap]
        full_residual = stego_left.copy()
        full_residual[lag : lag + overlap] -= orig_left[:overlap]
    else:
        overlap = min(len(stego_left), len(orig_left) + lag)
        aligned_residual = stego_left[:overlap] - orig_left[-lag : -lag + overlap]
        full_residual = stego_left.copy()
        full_residual[:overlap] -= orig_left[-lag : -lag + overlap]

    return lag, aligned_residual, full_residual


def _bin_psd_db(
    freqs: np.ndarray,
    power: np.ndarray,
    max_hz: float = 12000.0,
    num_bins: int = 600,
) -> tuple[np.ndarray, np.ndarray]:
    """Bin PSD up to max_hz using bin maxima to preserve narrow spectral peaks."""
    edges = np.linspace(0.0, max_hz, num_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    values = np.empty(num_bins, dtype=np.float64)
    for i in range(num_bins):
        mask = (freqs >= edges[i]) & (freqs < edges[i + 1])
        values[i] = float(power[mask].max()) if np.any(mask) else 1e-20
    db_vals = 10.0 * np.log10(np.maximum(values, 1e-20))
    return centers, db_vals


def render_psd_comparison_svg(
    freqs_before: np.ndarray,
    power_before: np.ndarray,
    freqs_after: np.ndarray,
    power_after: np.ndarray,
    stats_before: dict,
    stats_after: dict,
    out_path: Path,
) -> None:
    """Render a two-panel SVG comparing 0-12 kHz PSD before and after subtraction."""
    width, height = 860, 520
    left_m, right_m = 68, 28
    plot_w = width - left_m - right_m
    panel_h = 175
    panels = [
        (
            "Before subtraction (Stego Left, 0-7 s) - "
            f"Peak {stats_before['dominant_peak_hz']} Hz, "
            f"7.9-8.1 kHz: {stats_before['band_power_percent']:.4f}%",
            freqs_before,
            power_before,
            "#2563eb",
            48,
        ),
        (
            "After subtraction (Residual Left, 0-7 s) - "
            f"Peak {stats_after['dominant_peak_hz']} Hz, "
            f"7.9-8.1 kHz: {stats_after['band_power_percent']:.2f}%",
            freqs_after,
            power_after,
            "#dc2626",
            286,
        ),
    ]

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#111827;}'
        '.title{font-size:14px;font-weight:bold;}'
        '.axis{font-size:11px;fill:#4b5563;}</style>',
    ]

    x_8k = left_m + (8000.0 / 12000.0) * plot_w
    for title, freqs, power, color, top_y in panels:
        centers, db_vals = _bin_psd_db(freqs, power)
        y_min, y_max = -120.0, 0.0
        pts = []
        for hz, db in zip(centers, db_vals):
            x = left_m + (hz / 12000.0) * plot_w
            clamped = min(max(db, y_min), y_max)
            y = top_y + (1.0 - (clamped - y_min) / (y_max - y_min)) * panel_h
            pts.append(f"{x:.1f},{y:.1f}")

        lines.append(f'<text x="{left_m}" y="{top_y - 12}" class="title">{title}</text>')
        lines.append(
            f'<rect x="{left_m}" y="{top_y}" width="{plot_w}" '
            f'height="{panel_h}" fill="#f9fafb" stroke="#d1d5db"/>'
        )
        for db_tick in (-120, -90, -60, -30, 0):
            ty = top_y + (1.0 - (db_tick - y_min) / (y_max - y_min)) * panel_h
            lines.append(
                f'<line x1="{left_m}" y1="{ty:.1f}" x2="{left_m + plot_w}" '
                f'y2="{ty:.1f}" stroke="#e5e7eb" stroke-width="1"/>'
            )
            lines.append(
                f'<text x="{left_m - 8}" y="{ty + 4:.1f}" '
                f'text-anchor="end" class="axis">{db_tick} dB</text>'
            )
        for khz in range(0, 13, 2):
            tx = left_m + (khz / 12.0) * plot_w
            lines.append(
                f'<text x="{tx:.1f}" y="{top_y + panel_h + 16}" '
                f'text-anchor="middle" class="axis">{khz} kHz</text>'
            )
        lines.append(
            f'<line x1="{x_8k:.1f}" y1="{top_y}" x2="{x_8k:.1f}" '
            f'y2="{top_y + panel_h}" stroke="#16a34a" stroke-dasharray="4,4"/>'
        )
        lines.append(
            f'<text x="{x_8k + 5:.1f}" y="{top_y + 14}" '
            f'class="axis" style="fill:#15803d;">8 kHz</text>'
        )
        lines.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="1.4" '
            f'points="{" ".join(pts)}"/>'
        )

    lines.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_self_check() -> None:
    """Verify periodogram peak and band-ratio logic on a synthetic 8 kHz tone."""
    sample_rate = 44100
    t = np.arange(sample_rate, dtype=np.float64) / sample_rate
    tone = np.sin(2.0 * np.pi * 8000.0 * t)
    res = inspect_periodogram(tone, sample_rate)
    assert abs(res["dominant_peak_hz"] - 8000.0) < 1.0
    assert res["band_power_percent"] > 99.0


def main(argv: list[str] | None = None) -> int:
    """Run self-check or inspect and plot PSD before and after subtraction."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    stego, sample_rate = sf.read(STEGO_PATH)
    original, orig_rate = sf.read(ORIG_PATH)
    if sample_rate != orig_rate:
        raise ValueError("Sample rate mismatch between stego and reference audio.")

    lag, aligned_residual, full_residual = align_and_subtract_left(stego, original)
    seg_len = int(7.0 * sample_rate)

    before_sig = stego[:seg_len, 0]
    after_aligned_sig = aligned_residual[:seg_len]
    after_full_sig = full_residual[:seg_len]

    stats_before = inspect_periodogram(before_sig, sample_rate)
    stats_after_aligned = inspect_periodogram(after_aligned_sig, sample_rate)
    stats_after_full = inspect_periodogram(after_full_sig, sample_rate)

    freqs_b, power_b = periodogram(before_sig, fs=sample_rate)
    freqs_a, power_a = periodogram(after_aligned_sig, fs=sample_rate)
    render_psd_comparison_svg(
        freqs_b,
        power_b,
        freqs_a,
        power_a,
        stats_before,
        stats_after_aligned,
        FIGURE_PATH,
    )

    payload = {
        "challenge": "sleepy-alarm",
        "stego_input": "data/sleepy_alarm/morning_n_breakfast.mp3",
        "reference_input": "data/sleepy_alarm/morning_n_breakfast_original.mp3",
        "channel": "left",
        "alignment_lag_samples": lag,
        "stego_7s_periodogram": stats_before,
        "residual_aligned_7s_periodogram": stats_after_aligned,
        "residual_full_7s_periodogram": stats_after_full,
        "figure_svg": "report/figures/sleepy_s5_psd_before_after.svg",
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
