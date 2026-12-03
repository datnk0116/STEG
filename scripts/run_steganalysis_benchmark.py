"""Benchmark image & audio steganalysis detectors with strict train/test split (Step E6)."""

from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = str(ROOT / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from steganalysis import (
    classification_metrics,
    extract_audio_features,
    extract_image_features,
    predict_audio_global_old,
    predict_audio_local,
    predict_image,
)

BLUE3_REAL = ROOT / "data" / "blue3" / "blue.png"
AUDIO_STEGO_REAL = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast.mp3"
AUDIO_ORIG_REAL = ROOT / "data" / "sleepy_alarm" / "morning_n_breakfast_original.mp3"
OUT_JSON = ROOT / "results" / "steganalysis" / "benchmark.json"

SOLID_DIR = Path("/System/Library/Desktop Pictures/Solid Colors")
THUMB_DIR = Path("/System/Library/Desktop Pictures/.thumbnails")
RINGTONE_DIR = Path(
    "/System/Library/PrivateFrameworks/ToneLibrary.framework/Versions/A/Resources/Ringtones"
)

TRAIN_IMG_SOLIDS = ["Black.png", "Cyan.png", "Gold 2.png"]
TRAIN_IMG_PHOTOS = ["Tree.heic", "The Beach.heic", "The Cliffs.heic"]
TEST_IMG_SOLIDS = ["Electric Blue.png", "Plum.png", "Silver.png", "Teal.png"]
TEST_IMG_PHOTOS = [
    "Catalina Coast.heic",
    "Catalina Sunset.heic",
    "The Desert.heic",
    "Valley Light.heic",
    "Big Sur Graphic.heic",
    "Dome Light.heic",
    "Iridescence.heic",
    "Motion Blue Dark.heic",
]

TRAIN_MESSAGES_IMG = [
    "byuctf{train_alpha_01}",
    "byuctf{train_beta_stego_02}",
    "byuctf{train_gamma_diagonal_rgb_03}",
    "byuctf{train_delta_grid_payload_04}",
    "byuctf{train_epsilon_check_05}",
]
TEST_MESSAGES_IMG = [
    "byuctf{eval_msg_one_2026}",
    "byuctf{eval_second_hidden_payload}",
    "byuctf{eval_third_diagonal_block_test}",
    "byuctf{eval_fourth_rgb_delta_check}",
    "byuctf{eval_fifth_independent_sample}",
    "byuctf{eval_sixth_blue_variant_a1}",
    "byuctf{eval_seventh_stego_payload_b2}",
    "byuctf{eval_eighth_secret_string_c3}",
    "byuctf{eval_ninth_benchmark_d4}",
    "byuctf{eval_tenth_final_verify_e5}",
]

TRAIN_MESSAGES_AUDIO = [
    "ictf{train_audio_msg_01_alpha_padding}",
    "ictf{train_audio_msg_02_bravo_padding}",
    "ictf{train_audio_msg_03_charlie_pad01}",
    "ictf{train_audio_msg_04_delta_pad0002}",
    "ictf{train_audio_msg_05_echo_pad00003}",
]
TEST_MESSAGES_AUDIO = [
    "ictf{test_eval_audio_01_unique_msg_aa}",
    "ictf{test_eval_audio_02_unique_msg_bb}",
    "ictf{test_eval_audio_03_unique_msg_cc}",
    "ictf{test_eval_audio_04_unique_msg_dd}",
    "ictf{test_eval_audio_05_unique_msg_ee}",
    "ictf{test_eval_audio_06_unique_msg_ff}",
    "ictf{test_eval_audio_07_unique_msg_gg}",
    "ictf{test_eval_audio_08_unique_msg_hh}",
    "ictf{test_eval_audio_09_unique_msg_ii}",
    "ictf{test_eval_audio_10_unique_msg_jj}",
]


def _load_real_image(path: Path, tmp_dir: Path) -> Image.Image:
    """Load PNG/JPG directly or convert macOS HEIC wallpaper via sips."""
    if path.suffix.lower() == ".heic":
        out_png = tmp_dir / f"{path.stem}.png"
        subprocess.run(
            ["sips", "-s", "format", "png", str(path), "--out", str(out_png)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with Image.open(out_png) as im:
            return im.convert("RGB").resize((512, 512), Image.Resampling.BILINEAR)
    with Image.open(path) as im:
        return im.convert("RGB").resize((512, 512), Image.Resampling.BILINEAR)


def _embed_blue3(message: str, bg_rgb: tuple[int, int, int], seed: int) -> Image.Image:
    """Embed a distinct message into a 512x512 Blue 3 diagonal-grid image."""
    rng = np.random.default_rng(seed)
    arr = np.full((512, 512, 3), bg_rgb, dtype=np.int32)
    block = 512 // len(message)
    for idx, ch in enumerate(message):
        rem = ord(ch)
        start = idx * block
        for _ in range(rem):
            ry = int(rng.integers(start, start + block))
            rx = int(rng.integers(start, start + block))
            ch_idx = int(rng.integers(0, 3))
            if arr[ry, rx, ch_idx] < 255:
                arr[ry, rx, ch_idx] += 1
            else:
                arr[ry, rx, ch_idx] -= 1
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def _load_audio_clip(path: Path, tmp_dir: Path, max_sec: float = 8.0) -> tuple[np.ndarray, int]:
    """Decode any audio file (.mp3/.m4r) to 44.1 kHz stereo float PCM via ffmpeg."""
    if path.suffix.lower() == ".mp3":
        audio, sr = sf.read(path)
        return audio[: int(max_sec * sr)], sr
    out_wav = tmp_dir / f"{path.stem}.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(path),
            "-t",
            str(max_sec),
            "-ar",
            "44100",
            "-ac",
            "2",
            str(out_wav),
        ],
        check=True,
    )
    return sf.read(out_wav)


def _embed_ask_on_clip(host: np.ndarray, sample_rate: int, message: str) -> np.ndarray:
    """Inject a distinct 3-level 8 kHz 50-baud ASK message into the left channel."""
    amps: list[float] = []
    for idx, ch in enumerate(message):
        if idx > 0:
            amps.append(0.0001)
        for bit in f"{ord(ch):08b}":
            amps.append(0.0020 if bit == "0" else 0.0050)
    sym_len = sample_rate // 50
    t = np.arange(sym_len, dtype=np.float64) / sample_rate
    carrier = np.sin(2.0 * np.pi * 8000.0 * t)
    ask = np.concatenate([amp * carrier for amp in amps])

    out = host.copy().astype(np.float64)
    if len(out) < len(ask):
        reps = int(np.ceil(len(ask) / len(out)))
        out = np.tile(out, (reps, 1))[: len(ask)]
    out[: len(ask), 0] = np.clip(out[: len(ask), 0] + ask, -1.0, 1.0)
    return out


def _get_ringtone_splits() -> tuple[list[Path], list[Path], list[Path]]:
    """Deterministically partition real macOS ringtones into disjoint train/test sets."""
    all_tones = sorted(RINGTONE_DIR.glob("*.m4r"))
    if len(all_tones) < 27:
        raise RuntimeError(f"Expected >=27 ringtones, found {len(all_tones)}")
    return all_tones[0:5], all_tones[5:17], all_tones[17:27]


def calibrate_on_train() -> dict:
    """Compute feature ranges on the training set ONLY to lock thresholds."""
    train_tones, _, _ = _get_ringtone_splits()
    img_neg_feats, img_pos_feats = [], []
    aud_neg_feats, aud_pos_feats = [], []

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for name in TRAIN_IMG_SOLIDS:
            img_neg_feats.append(extract_image_features(_load_real_image(SOLID_DIR / name, tmp_dir)))
        for name in TRAIN_IMG_PHOTOS:
            img_neg_feats.append(extract_image_features(_load_real_image(THUMB_DIR / name, tmp_dir)))

        with Image.open(BLUE3_REAL) as im:
            img_pos_feats.append(extract_image_features(im))
        bgs = [(40, 80, 190), (20, 120, 150), (70, 70, 210), (30, 95, 180), (55, 65, 200)]
        for idx, (msg, bg) in enumerate(zip(TRAIN_MESSAGES_IMG, bgs)):
            img_pos_feats.append(extract_image_features(_embed_blue3(msg, bg, seed=10 + idx)))

        orig_aud, sr = _load_audio_clip(AUDIO_ORIG_REAL, tmp_dir)
        aud_neg_feats.append(extract_audio_features(orig_aud, sr))
        stego_aud, sr_s = _load_audio_clip(AUDIO_STEGO_REAL, tmp_dir)
        aud_pos_feats.append(extract_audio_features(stego_aud, sr_s))

        for tone, msg in zip(train_tones, TRAIN_MESSAGES_AUDIO):
            clip, sr_c = _load_audio_clip(tone, tmp_dir)
            aud_neg_feats.append(extract_audio_features(clip, sr_c))
            aud_pos_feats.append(extract_audio_features(_embed_ask_on_clip(clip, sr_c, msg), sr_c))

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "train_sizes": {
            "image_neg": len(img_neg_feats),
            "image_pos": len(img_pos_feats),
            "audio_neg": len(aud_neg_feats),
            "audio_pos": len(aud_pos_feats),
        },
        "image_train_ranges": {
            "neg_dom_min_max": [
                min(f["dominant_color_ratio"] for f in img_neg_feats),
                max(f["dominant_color_ratio"] for f in img_neg_feats),
            ],
            "neg_std_min_max": [
                min(f["max_channel_std"] for f in img_neg_feats),
                max(f["max_channel_std"] for f in img_neg_feats),
            ],
            "pos_dom_min_max": [
                min(f["dominant_color_ratio"] for f in img_pos_feats),
                max(f["dominant_color_ratio"] for f in img_pos_feats),
            ],
            "pos_std_min_max": [
                min(f["max_channel_std"] for f in img_pos_feats),
                max(f["max_channel_std"] for f in img_pos_feats),
            ],
        },
        "audio_train_ranges": {
            "neg_global_max": max(f["global_band_ratio"] for f in aud_neg_feats),
            "pos_global_min_max": [
                min(f["global_band_ratio"] for f in aud_pos_feats),
                max(f["global_band_ratio"] for f in aud_pos_feats),
            ],
            "neg_local_p90_min_max": [
                min(f["local_peak_to_bg_p90"] for f in aud_neg_feats),
                max(f["local_peak_to_bg_p90"] for f in aud_neg_feats),
            ],
            "pos_local_p90_min_max": [
                min(f["local_peak_to_bg_p90"] for f in aud_pos_feats),
                max(f["local_peak_to_bg_p90"] for f in aud_pos_feats),
            ],
        },
    }


def evaluate_on_independent_test(
    dom_min: float = 0.90,
    std_min: float = 0.01,
    std_max: float = 3.0,
    local_ratio_min: float = 25.0,
    old_global_min: float = 0.01,
    threshold_locked_at: str = "",
) -> dict:
    """Evaluate locked thresholds strictly on the disjoint independent test set."""
    _, test_neg_tones, test_pos_hosts = _get_ringtone_splits()
    img_y_true: list[bool] = []
    img_y_pred: list[bool] = []
    aud_y_true: list[bool] = []
    aud_pred_local: list[bool] = []
    aud_pred_old: list[bool] = []
    aud_test_details: list[dict] = []

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for name in TEST_IMG_SOLIDS:
            feats = extract_image_features(_load_real_image(SOLID_DIR / name, tmp_dir))
            img_y_true.append(False)
            img_y_pred.append(predict_image(feats, dom_min, std_min, std_max))
        for name in TEST_IMG_PHOTOS:
            feats = extract_image_features(_load_real_image(THUMB_DIR / name, tmp_dir))
            img_y_true.append(False)
            img_y_pred.append(predict_image(feats, dom_min, std_min, std_max))

        for idx, msg in enumerate(TEST_MESSAGES_IMG):
            bg = (30 + idx * 12, 60 + idx * 9, 140 + idx * 8)
            feats = extract_image_features(_embed_blue3(msg, bg, seed=100 + idx))
            img_y_true.append(True)
            img_y_pred.append(predict_image(feats, dom_min, std_min, std_max))

        for tone in test_neg_tones:
            clip, sr = _load_audio_clip(tone, tmp_dir)
            feats = extract_audio_features(clip, sr)
            aud_y_true.append(False)
            p_loc = predict_audio_local(feats, local_ratio_min)
            p_old = predict_audio_global_old(feats, old_global_min)
            aud_pred_local.append(p_loc)
            aud_pred_old.append(p_old)
            aud_test_details.append({"clip": tone.name, "label": "neg", **feats, "pred_local": p_loc, "pred_old": p_old})

        for tone, msg in zip(test_pos_hosts, TEST_MESSAGES_AUDIO):
            clip, sr = _load_audio_clip(tone, tmp_dir)
            stego_clip = _embed_ask_on_clip(clip, sr, msg)
            feats = extract_audio_features(stego_clip, sr)
            aud_y_true.append(True)
            p_loc = predict_audio_local(feats, local_ratio_min)
            p_old = predict_audio_global_old(feats, old_global_min)
            aud_pred_local.append(p_loc)
            aud_pred_old.append(p_old)
            aud_test_details.append({"clip": tone.name, "label": "pos", **feats, "pred_local": p_loc, "pred_old": p_old})

    payload = {
        "step": "E6",
        "evaluated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "threshold_locked_at": threshold_locked_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "locked_thresholds": {
            "image_dom_min": dom_min,
            "image_std_min": std_min,
            "image_std_max": std_max,
            "audio_local_peak_to_bg_p90_min": local_ratio_min,
            "audio_old_global_ratio_min": old_global_min,
        },
        "independent_test_metrics": {
            "image_detector": classification_metrics(img_y_true, img_y_pred),
            "audio_local_20ms_detector": classification_metrics(aud_y_true, aud_pred_local),
            "audio_old_global_detector": classification_metrics(aud_y_true, aud_pred_old),
        },
        "audio_test_details": aud_test_details,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def run_self_check() -> None:
    """Verify image & local audio detectors on small synthetic arrays."""
    clean_img = Image.fromarray(np.full((64, 64, 3), [50, 80, 200], dtype=np.uint8), mode="RGB")
    stego_img = _embed_blue3("byuctf{self_check_ok}", (50, 80, 200), seed=1)
    assert not predict_image(extract_image_features(clean_img))
    assert predict_image(extract_image_features(stego_img))

    sr = 44100
    rng = np.random.default_rng(7)
    noise = rng.normal(0.0, 0.005, size=(sr * 2, 2))
    stego_aud = _embed_ask_on_clip(noise, sr, "ictf{self_chk}")
    f_neg = extract_audio_features(noise, sr)
    f_pos = extract_audio_features(stego_aud, sr)
    assert not predict_audio_local(f_neg, min_local_ratio=50.0)
    assert predict_audio_local(f_pos, min_local_ratio=50.0)


def main(argv: list[str] | None = None) -> int:
    """Run --self-check, --calibrate-train, or --eval-test."""
    args = sys.argv[1:] if argv is None else argv
    if "--self-check" in args:
        run_self_check()
        print("self-check PASS")
        return 0
    if "--calibrate-train" in args:
        print(json.dumps(calibrate_on_train(), indent=2))
        return 0
    if "--eval-test" in args:
        local_thr = 25.0
        locked_at = ""
        for arg in args:
            if arg.startswith("--local-thr="):
                local_thr = float(arg.split("=", 1)[1])
            elif arg.startswith("--locked-at="):
                locked_at = arg.split("=", 1)[1]
        res = evaluate_on_independent_test(
            local_ratio_min=local_thr,
            threshold_locked_at=locked_at,
        )
        print(json.dumps(res["independent_test_metrics"], indent=2))
        return 0
    print("Usage: run_steganalysis_benchmark.py [--self-check | --calibrate-train | --eval-test]")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
