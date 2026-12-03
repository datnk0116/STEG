"""Render SVG analysis figures for Sleepy Alarm and Blue 3."""

import json
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from stegano.audio import align_and_subtract, kmeans_1d_three, project_iq_amplitudes

STEGO_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_PATH = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
HIST_FIG_PATH = ROOT / "report" / "figures" / "sleepy_s7_ask_histogram.svg"


def compute_sleepy_amplitudes(
    stego_path: Path = STEGO_PATH,
    orig_path: Path = ORIG_PATH,
    carrier_hz: float = 8000.0,
    baud: int = 50,
    duration_sec: float = 7.0,
) -> np.ndarray:
    """Align left channels, subtract reference, and compute I/Q amplitudes."""
    stego, sr = sf.read(stego_path)
    orig, orig_sr = sf.read(orig_path)
    if sr != orig_sr:
        raise ValueError("Sample rate mismatch between stego and reference audio.")

    _, _, residual = align_and_subtract(stego, orig)
    return project_iq_amplitudes(
        residual,
        sr,
        carrier_hz=carrier_hz,
        baud=baud,
        duration_sec=duration_sec,
    )


def render_ask_histogram_svg(
    amps: np.ndarray,
    centers: np.ndarray,
    labels: np.ndarray,
    out_path: Path = HIST_FIG_PATH,
) -> dict:
    """Render 3-cluster histogram of 350 I/Q amplitudes and return summary stats."""
    max_amp = 0.006
    num_bins = 60
    edges = np.linspace(0.0, max_amp, num_bins + 1)
    counts, _ = np.histogram(amps, bins=edges)

    cluster_meta = [
        ("separator", "#64748b"),
        ("bit_0", "#2563eb"),
        ("bit_1", "#dc2626"),
    ]
    clusters = []
    for k, (name, _) in enumerate(cluster_meta):
        vals = amps[labels == k]
        clusters.append(
            {
                "label": name,
                "count": int(vals.shape[0]),
                "centroid": round(float(centers[k]), 6),
                "min": round(float(vals.min()), 6),
                "max": round(float(vals.max()), 6),
            }
        )

    thresholds = [
        round(float(0.5 * (centers[0] + centers[1])), 6),
        round(float(0.5 * (centers[1] + centers[2])), 6),
    ]
    gaps = [
        round(float(clusters[1]["min"] - clusters[0]["max"]), 6),
        round(float(clusters[2]["min"] - clusters[1]["max"]), 6),
    ]

    width, height = 900, 480
    left_m, right_m, top_m, bottom_m = 68, 28, 76, 62
    plot_w = width - left_m - right_m
    plot_h = height - top_m - bottom_m
    max_count = max(int(counts.max()), 1)
    y_top = max(((max_count + 9) // 10) * 10 + 10, 80)
    bar_w = plot_w / num_bins

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Helvetica,Arial,sans-serif;fill:#111827;}'
        '.title{font-size:15px;font-weight:bold;}'
        '.axis{font-size:11px;fill:#4b5563;}'
        '.legend{font-size:11.5px;fill:#1f2937;}</style>',
        f'<text x="{left_m}" y="34" class="title">'
        f'Sleepy Alarm — 8 kHz ASK I/Q Amplitude Histogram ({len(amps)} symbols, 3 clusters)'
        '</text>',
    ]

    legend_xs = [68, 356, 626]
    legend_y = 58
    for lx, (name, color), item in zip(legend_xs, cluster_meta, clusters):
        lines.append(
            f'<rect x="{lx}" y="{legend_y - 10}" width="11" height="11" fill="{color}"/>'
        )
        lines.append(
            f'<text x="{lx + 16}" y="{legend_y}" class="legend">'
            f'{name}: n={item["count"]}, c={item["centroid"]:.5f} '
            f'[{item["min"]:.5f}..{item["max"]:.5f}]</text>'
        )

    lines.append(
        f'<rect x="{left_m}" y="{top_m}" width="{plot_w}" height="{plot_h}" '
        'fill="#f9fafb" stroke="#d1d5db"/>'
    )

    for y_tick in range(0, y_top + 1, 10):
        ty = top_m + (1.0 - y_tick / y_top) * plot_h
        lines.append(
            f'<line x1="{left_m}" y1="{ty:.1f}" x2="{left_m + plot_w}" '
            f'y2="{ty:.1f}" stroke="#e5e7eb" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{left_m - 8}" y="{ty + 4:.1f}" '
            f'text-anchor="end" class="axis">{y_tick}</text>'
        )

    for b in range(num_bins):
        c = int(counts[b])
        if c == 0:
            continue
        in_bin = (amps >= edges[b]) & (
            amps <= edges[b + 1] if b == num_bins - 1 else amps < edges[b + 1]
        )
        dom_k = int(np.bincount(labels[in_bin], minlength=3).argmax())
        color = cluster_meta[dom_k][1]
        bx = left_m + b * bar_w + 0.8
        bh = (c / y_top) * plot_h
        by = top_m + plot_h - bh
        lines.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{max(bar_w - 1.6, 1.0):.1f}" '
            f'height="{bh:.1f}" fill="{color}" opacity="0.88"/>'
        )

    for i in range(7):
        val = i * 0.001
        tx = left_m + (val / max_amp) * plot_w
        lines.append(
            f'<text x="{tx:.1f}" y="{top_m + plot_h + 18}" '
            f'text-anchor="middle" class="axis">{val:.3f}</text>'
        )

    lines.append(
        f'<text x="{left_m + plot_w / 2:.1f}" y="{height - 16}" '
        'text-anchor="middle" class="axis">8 kHz I/Q Amplitude</text>'
    )
    lines.append(
        f'<text x="18" y="{top_m + plot_h / 2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 18 {top_m + plot_h / 2:.1f})" class="axis">'
        'Symbol Count</text>'
    )

    for k, (_, color) in enumerate(cluster_meta):
        cx = left_m + (centers[k] / max_amp) * plot_w
        lines.append(
            f'<line x1="{cx:.1f}" y1="{top_m}" x2="{cx:.1f}" '
            f'y2="{top_m + plot_h}" stroke="{color}" stroke-width="1.6" '
            'stroke-dasharray="5,4"/>'
        )
        lines.append(
            f'<text x="{cx + 5:.1f}" y="{top_m + 18}" class="axis" '
            f'style="fill:{color};font-weight:bold;">c{k}={centers[k]:.5f}</text>'
        )

    for th in thresholds:
        tx = left_m + (th / max_amp) * plot_w
        lines.append(
            f'<line x1="{tx:.1f}" y1="{top_m}" x2="{tx:.1f}" '
            f'y2="{top_m + plot_h}" stroke="#111827" stroke-width="1.2" '
            'stroke-dasharray="2,3"/>'
        )
        lines.append(
            f'<text x="{tx + 5:.1f}" y="{top_m + 34}" class="axis" '
            f'style="fill:#111827;">th={th:.5f}</text>'
        )

    lines.append("</svg>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "total_symbols": int(len(amps)),
        "clusters": clusters,
        "thresholds": thresholds,
        "gaps": gaps,
        "figure_svg": "report/figures/sleepy_s7_ask_histogram.svg",
    }


def run_self_check() -> None:
    """Verify 3-level k-means clustering on synthetic separated amplitudes."""
    synthetic = np.array([0.0001, 0.00012, 0.0019, 0.0021, 0.0049, 0.0051])
    centers, labels = kmeans_1d_three(synthetic)
    assert np.array_equal(labels, np.array([0, 0, 1, 1, 2, 2]))
    assert abs(centers[0] - 0.00011) < 1e-5
    assert abs(centers[1] - 0.00200) < 1e-5
    assert abs(centers[2] - 0.00500) < 1e-5


def main(argv: list[str] | None = None) -> int:
    """Run self-check or render the 3-cluster ASK histogram figure."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0

    amps = compute_sleepy_amplitudes()
    centers, labels = kmeans_1d_three(amps)
    summary = render_ask_histogram_svg(amps, centers, labels)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
