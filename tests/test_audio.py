"""Unit and prefix-regression tests for the Sleepy Alarm audio decoder."""

from pathlib import Path
import tempfile
import unittest

import numpy as np
import soundfile as sf

from stegano.audio import decode_sleepy_alarm

ROOT = Path(__file__).resolve().parent.parent
STEGO_MP3 = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
ORIG_MP3 = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
EXPECTED_FLAG = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"


def _encode_ask_signal(
    text: str,
    sample_rate: int = 44100,
    carrier_hz: float = 8000.0,
    baud: int = 50,
) -> tuple[np.ndarray, int]:
    """Encode text as 3-level 8 kHz ASK symbols with separator=0 between chars."""
    amps: list[float] = []
    for idx, ch in enumerate(text):
        if idx > 0:
            amps.append(0.0001)
        for bit in f"{ord(ch):08b}":
            amps.append(0.0020 if bit == "0" else 0.0050)

    sym_len = sample_rate // baud
    t = np.arange(sym_len, dtype=np.float64) / sample_rate
    carrier = np.sin(2.0 * np.pi * carrier_hz * t)
    waveform = np.concatenate([amp * carrier for amp in amps])
    return waveform, len(amps)


class TestSleepyAlarmDecoder(unittest.TestCase):
    """Test cases for Sleepy Alarm alignment, I/Q projection, and prefix handling."""

    def test_decode_sleepy_alarm_with_reference(self):
        result = decode_sleepy_alarm(STEGO_MP3, reference_path=ORIG_MP3)
        self.assertTrue(result["format_valid"])
        self.assertEqual(result["mode"], "reference")
        self.assertEqual(result["lag_samples"], 1729)
        self.assertEqual(result["symbols"], 350)
        self.assertEqual(result["separators"], 38)
        self.assertEqual(result["invalid_groups"], 0)
        self.assertEqual(result["length"], 39)
        self.assertEqual(result["flag"], EXPECTED_FLAG)

    def test_decode_sleepy_alarm_without_reference_fails(self):
        result = decode_sleepy_alarm(STEGO_MP3)
        self.assertFalse(result["format_valid"])
        self.assertEqual(result["mode"], "reference_free")
        self.assertIsNone(result["flag"])
        self.assertIsNone(result["lag_samples"])

    def test_decode_sleepy_alarm_prefix_regression_1_5_symbols(self):
        sr = 44100
        sym_len = sr // 50
        lag = int(1.5 * sym_len)  # Overlap starts after 1.5 symbols (1323 samples).
        flag = "ictf{ab}"

        ask_wave, n_syms = _encode_ask_signal(flag, sample_rate=sr)
        rng = np.random.default_rng(42)
        ref_audio = rng.normal(0.0, 0.15, size=(85 * sym_len, 2))
        stego_audio = np.zeros((lag + len(ref_audio), 2), dtype=np.float64)
        stego_audio[lag:] = ref_audio
        stego_audio[: len(ask_wave), 0] += ask_wave

        with tempfile.TemporaryDirectory() as tmp_dir:
            stego_wav = Path(tmp_dir) / "stego.wav"
            ref_wav = Path(tmp_dir) / "ref.wav"
            sf.write(stego_wav, stego_audio, sr, subtype="FLOAT")
            sf.write(ref_wav, ref_audio, sr, subtype="FLOAT")
            result = decode_sleepy_alarm(
                stego_wav,
                reference_path=ref_wav,
                duration_sec=n_syms / 50.0,
            )

        self.assertTrue(result["format_valid"])
        self.assertEqual(result["lag_samples"], lag)
        self.assertEqual(result["symbols"], n_syms)
        self.assertEqual(result["invalid_groups"], 0)
        self.assertEqual(result["flag"], flag)


if __name__ == "__main__":
    unittest.main()
