"""Heuristic steganalysis detectors for Blue 3 images and Sleepy Alarm audio."""

import numpy as np
from PIL import Image
from scipy.signal import periodogram


def extract_image_features(image: Image.Image) -> dict:
    """Extract dominant color ratio and max RGB channel standard deviation."""
    arr = np.asarray(image.convert("RGB"), dtype=np.uint8)
    pixels = arr.reshape(-1, 3)
    _, counts = np.unique(pixels, axis=0, return_counts=True)
    dominant_ratio = float(counts.max() / pixels.shape[0])
    max_channel_std = float(np.max(np.std(arr.astype(np.float64), axis=(0, 1))))
    return {
        "dominant_color_ratio": round(dominant_ratio, 6),
        "max_channel_std": round(max_channel_std, 6),
    }


def predict_image(
    features: dict,
    dom_min: float = 0.90,
    std_min: float = 0.01,
    std_max: float = 3.0,
) -> bool:
    """Classify an image as Blue 3 stego using dominant color ratio and channel std."""
    dom = features["dominant_color_ratio"]
    std = features["max_channel_std"]
    return bool(dom >= dom_min and std_min < std <= std_max)


def extract_audio_features(
    audio: np.ndarray,
    sample_rate: int,
    carrier_hz: float = 8000.0,
    window_sec: float = 0.02,
    max_duration_sec: float = 7.0,
) -> dict:
    """Extract global 7.9-8.1 kHz power ratio and local 20 ms 8 kHz peak-to-bg ratio."""
    left = audio[:, 0] if audio.ndim == 2 else audio
    left = left.astype(np.float64, copy=False)

    freqs_g, power_g = periodogram(left, fs=sample_rate)
    total_power = float(power_g.sum())
    band_g = (freqs_g >= carrier_hz - 100.0) & (freqs_g <= carrier_hz + 100.0)
    global_ratio = float(power_g[band_g].sum() / total_power) if total_power > 0.0 else 0.0

    win_len = max(16, int(round(window_sec * sample_rate)))
    seg = left[: min(len(left), int(round(max_duration_sec * sample_rate)))]
    n_wins = len(seg) // win_len
    freqs_w = np.fft.rfftfreq(win_len, d=1.0 / sample_rate)
    peak_mask = (freqs_w >= carrier_hz - 50.0) & (freqs_w <= carrier_hz + 50.0)
    flank_mask = (
        ((freqs_w >= carrier_hz - 800.0) & (freqs_w <= carrier_hz - 300.0))
        | ((freqs_w >= carrier_hz + 300.0) & (freqs_w <= carrier_hz + 800.0))
    )

    ratios: list[float] = []
    for i in range(n_wins):
        frame = seg[i * win_len : (i + 1) * win_len]
        spec = np.abs(np.fft.rfft(frame)) ** 2
        peak_val = float(spec[peak_mask].max())
        bg_val = float(np.median(spec[flank_mask]))
        if bg_val > 1e-18:
            ratios.append(peak_val / bg_val)
        elif peak_val > 1e-12:
            ratios.append(1e6)
        else:
            ratios.append(0.0)

    p90_ratio = float(np.percentile(ratios, 90)) if ratios else 0.0
    return {
        "global_band_ratio": round(global_ratio, 6),
        "local_peak_to_bg_p90": round(p90_ratio, 3),
        "windows_analyzed": n_wins,
    }


def predict_audio_global_old(features: dict, min_global_ratio: float = 0.01) -> bool:
    """Legacy whole-file 7.9-8.1 kHz power ratio detector."""
    return bool(features["global_band_ratio"] >= min_global_ratio)


def predict_audio_local(features: dict, min_local_ratio: float = 25.0) -> bool:
    """Local 20 ms 8 kHz peak-to-background ratio detector."""
    return bool(features["local_peak_to_bg_p90"] >= min_local_ratio)


def classification_metrics(y_true: list[bool], y_pred: list[bool]) -> dict:
    """Compute TP, FP, TN, FN, Precision, Recall, and F1."""
    tp = sum(1 for t, p in zip(y_true, y_pred) if t and p)
    fp = sum(1 for t, p in zip(y_true, y_pred) if not t and p)
    tn = sum(1 for t, p in zip(y_true, y_pred) if not t and not p)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t and not p)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0.0
        else 0.0
    )
    return {
        "n_pos": tp + fn,
        "n_neg": tn + fp,
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }
