"""Decoder for the Sleepy Alarm 8 kHz 3-level ASK audio challenge."""

from pathlib import Path
import re

import numpy as np
from scipy.signal import butter, correlate, correlation_lags, sosfiltfilt
import soundfile as sf

FLAG_PATTERN = re.compile(r"^ictf\{[0-9a-zA-Z_]+\}$")


def _to_left_channel(audio: np.ndarray) -> np.ndarray:
    """Extract the left channel if stereo, otherwise return mono as-is."""
    return audio[:, 0] if audio.ndim == 2 else audio


def _to_mono(audio: np.ndarray) -> np.ndarray:
    """Average stereo channels into mono, or return 1D signal unchanged."""
    return audio.mean(axis=1) if audio.ndim == 2 else audio


def align_and_subtract(
    stego: np.ndarray,
    reference: np.ndarray,
) -> tuple[int, float, np.ndarray]:
    """Align stego to reference by cross-correlation and subtract left channel."""
    s_left = _to_left_channel(stego)
    r_left = _to_left_channel(reference)

    corr = correlate(s_left, r_left, mode="full", method="fft")
    lags = correlation_lags(len(s_left), len(r_left), mode="full")
    lag = int(lags[int(np.argmax(corr))])

    residual = s_left.copy()
    if lag >= 0:
        overlap = min(len(s_left) - lag, len(r_left))
        s_ov = stego[lag : lag + overlap]
        r_ov = reference[:overlap]
        residual[lag : lag + overlap] -= r_left[:overlap]
    else:
        overlap = min(len(s_left), len(r_left) + lag)
        s_ov = stego[:overlap]
        r_ov = reference[-lag : -lag + overlap]
        residual[:overlap] -= r_left[-lag : -lag + overlap]

    mono_corr = float(np.corrcoef(_to_mono(s_ov), _to_mono(r_ov))[0, 1])
    return lag, mono_corr, residual


def _project_symbol(
    frame: np.ndarray,
    cos_ref: np.ndarray,
    sin_ref: np.ndarray,
) -> float:
    """Compute phase-invariant 8 kHz carrier amplitude via I/Q projection."""
    i_val = float(np.mean(frame * cos_ref))
    q_val = float(np.mean(frame * sin_ref))
    return 2.0 * float(np.hypot(i_val, q_val))


def project_iq_amplitudes(
    signal: np.ndarray,
    sample_rate: int,
    carrier_hz: float = 8000.0,
    baud: int = 50,
    duration_sec: float = 7.0,
) -> np.ndarray:
    """Project each 1/baud symbol window onto orthogonal carrier components."""
    sym_len = sample_rate // baud
    n_syms = min(int(round(duration_sec * baud)), len(signal) // sym_len)
    t = np.arange(sym_len, dtype=np.float64) / sample_rate
    cos_ref = np.cos(2.0 * np.pi * carrier_hz * t)
    sin_ref = np.sin(2.0 * np.pi * carrier_hz * t)

    amps = np.empty(n_syms, dtype=np.float64)
    for idx in range(n_syms):
        frame = signal[idx * sym_len : (idx + 1) * sym_len]
        amps[idx] = _project_symbol(frame, cos_ref, sin_ref)
    return amps


def kmeans_1d_three(
    values: np.ndarray,
    max_iter: int = 50,
) -> tuple[np.ndarray, np.ndarray]:
    """Cluster 1D amplitudes into 3 ascending levels via k-means."""
    centers = np.quantile(values, [0.1, 0.5, 0.9]).astype(np.float64)
    for _ in range(max_iter):
        labels = np.argmin(np.abs(values[:, None] - centers[None, :]), axis=1)
        next_centers = np.array(
            [
                float(values[labels == k].mean())
                if np.any(labels == k)
                else float(centers[k])
                for k in range(3)
            ]
        )
        if np.allclose(next_centers, centers):
            break
        centers = next_centers

    order = np.argsort(centers)
    centers = centers[order]
    labels = np.argmin(np.abs(values[:, None] - centers[None, :]), axis=1)
    return centers, labels


def _decode_symbols(labels: np.ndarray) -> tuple[str, int, int]:
    """Decode separator-delimited 8-bit groups from 3-level cluster labels."""
    groups: list[list[str]] = []
    current: list[str] = []
    for label in labels:
        if label == 0:
            groups.append(current)
            current = []
        else:
            current.append("0" if label == 1 else "1")
    if current:
        groups.append(current)

    chars: list[str] = []
    invalid_groups = 0
    for group in groups:
        if len(group) == 8:
            code = int("".join(group), 2)
            if 32 <= code <= 126:
                chars.append(chr(code))
            else:
                invalid_groups += 1
        else:
            invalid_groups += 1

    separators = int(np.sum(labels == 0))
    return "".join(chars), separators, invalid_groups


def _bandpass_filter(
    signal: np.ndarray,
    sample_rate: int,
    carrier_hz: float,
    half_bw: float = 100.0,
) -> np.ndarray:
    """Isolate a narrow band around carrier_hz with zero-phase SOS filtering."""
    sos = butter(
        4,
        [carrier_hz - half_bw, carrier_hz + half_bw],
        btype="bandpass",
        fs=sample_rate,
        output="sos",
    )
    return sosfiltfilt(sos, signal)


def decode_sleepy_alarm(
    audio_path: str | Path,
    reference_path: str | Path | None = None,
    carrier_hz: float = 8000.0,
    baud: int = 50,
    duration_sec: float = 7.0,
) -> dict:
    """Decode Sleepy Alarm with optional reference alignment and subtraction."""
    stego, sample_rate = sf.read(Path(audio_path))
    if reference_path is not None:
        reference, ref_rate = sf.read(Path(reference_path))
        if sample_rate != ref_rate:
            raise ValueError("Sample rate mismatch between stego and reference.")
        lag_samples, correlation, signal = align_and_subtract(stego, reference)
        mode = "reference"
        corr_out = round(correlation, 6)
        ref_str = str(reference_path)
    else:
        lag_samples = None
        corr_out = None
        signal = _bandpass_filter(_to_left_channel(stego), sample_rate, carrier_hz)
        mode = "reference_free"
        ref_str = None

    amps = project_iq_amplitudes(
        signal,
        sample_rate,
        carrier_hz=carrier_hz,
        baud=baud,
        duration_sec=duration_sec,
    )
    centers, labels = kmeans_1d_three(amps)
    decoded_text, separators, invalid_groups = _decode_symbols(labels)
    format_valid = bool(
        invalid_groups == 0 and FLAG_PATTERN.match(decoded_text) is not None
    )

    return {
        "challenge": "sleepy-alarm",
        "mode": mode,
        "input": str(audio_path),
        "reference": ref_str,
        "sample_rate": int(sample_rate),
        "lag_samples": lag_samples,
        "correlation": corr_out,
        "symbols": int(len(amps)),
        "separators": separators,
        "invalid_groups": invalid_groups,
        "centroids": [round(float(c), 6) for c in centers],
        "flag": decoded_text if format_valid else None,
        "decoded_text": decoded_text,
        "length": len(decoded_text) if format_valid else 0,
        "format_valid": format_valid,
    }
