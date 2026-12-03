# Logbook

## 2026-11-29 — Bước A1: Khởi tạo cấu trúc thư mục & môi trường sạch (15:30 – 16:00)

- Tạo cây thư mục dự án (`src/`, `scripts/`, `tests/`, `results/`, `evidence/terminal/`, `evidence/manual/`, `report/`), tệp `LOGBOOK.md` và `requirements-lock.txt` (7 thư viện lõi: `numpy`, `scipy`, `pillow`, `soundfile`, `cffi`, `pycparser`, `typing_extensions`).
- Dựng môi trường ảo Python `.venv/repro314` và cài đặt 7 gói lõi.
- Kiểm tra môi trường:
  ```bash
  source .venv/repro314/bin/activate
  python --version
  python -m pip check
  ```
- Kết quả:
  - `Python 3.14.10`
  - `No broken requirements found.`
  - Phiên bản 4 gói lõi đã cài: `numpy==2.5.5`, `scipy==1.18.1`, `pillow==13.0.0`, `soundfile==0.14.0`.
  - Bằng chứng ảnh terminal: `evidence/terminal/2026-11-29-common-a1-setup.png`.

## 2026-11-29 — Bước A2: Kiểm chứng tính toàn vẹn dữ liệu gốc (16:00 – 17:00)

- Tạo tệp đối chiếu chuẩn `results/artifact_manifest.json` (kích thước và SHA-256 cho 3 tệp trong `data/`) và script `scripts/verify_artifacts.py`.
- Lệnh thực thi:
  ```bash
  .venv/repro314/bin/python scripts/verify_artifacts.py | tee results/manual/a2-verify-artifacts.log
  ```
- Kết quả:
  - `data/blue3/blue.png`: PASS (`9406` bytes, `sha256=009dab85bf6ccc5b42b8efa5f959ab6efa0c556b37eb6b4a77a21ec3356b721e`)
  - `data/sleepy_alarm/morning_n_breakfast.mp3`: PASS (`179283` bytes, `sha256=bd181876c2d28152b9c3982fd88945d4e681fd93d49477622ea5841a3ff25ae2`)
  - `data/sleepy_alarm/morning_n_breakfast_original.mp3`: PASS (`160495` bytes, `sha256=d0c283834955e54d68b0bba723ccd194142a428d2de74722e5f1dff3ccbd94ad`)
  - Tổng kết: `3/3 artifacts verified` (mã thoát `0`), lưu log tại `results/manual/a2-verify-artifacts.log`.
  - Bằng chứng ảnh terminal: `evidence/terminal/2026-11-29-common-a2-verify.png`.

## 2026-11-29 — Bước A3: Đọc nguồn chính thức & ghi nhận đề bài (17:00 – 19:00)

- **Challenge 1 — Blue 3 (`BYU-CSA/old-ctf-challenges`, `forensics-steganography/blue-3/README.md`) [1]:**
  - Thể loại: Forensics / Steganography; Độ khó: Hard (trong lúc thi chỉ phát hành duy nhất `blue.png`, không kèm mã nguồn `create.py`).
  - Tóm tắt đề bài: Thử thách ẩn tin hình ảnh tiếp nối loạt bài nền xanh của BYU-CSA; thí sinh nhận tệp `blue.png` và cần tự xác định cấu trúc mã hóa thông điệp bên trong.
  - Định dạng flag: `byuctf{[0-9a-zA-Z_]*}`.

- **Challenge 2 — Sleepy Alarm (`ImaginaryCTF/ImaginaryCTF-2024-Challenges`, `Forensics/Sleepy Alarm/readme.md`) [2]:**
  - Thể loại: Forensics; Độ khó: Medium; Tác giả: Minerva.
  - Tóm tắt đề bài: Bản ghi âm chuông báo thức buổi sáng có chèn thêm một tín hiệu chuông phụ cường độ rất nhỏ mang thông điệp ẩn.
  - Định dạng flag & gợi ý: `ictf{...}`, tổng độ dài 39 ký tự (tính cả tiền tố `ictf{` và dấu `}`).
  - **Tình trạng tệp `morning_n_breakfast_original.mp3`:** Tệp này **không** được cung cấp cho thí sinh trong lúc thi. Mục `Distribution` và thư mục `togive/` chỉ phân phối duy nhất `morning_n_breakfast.mp3`. Tệp `morning_n_breakfast_original.mp3` chỉ xuất hiện trong thư mục `src/` của kho lưu trữ công bố sau cuộc thi (cùng tệp sinh tín hiệu `createsignal.m`); khi giải trong điều kiện thi thực tế, thí sinh phải tự tìm bản nhạc gốc bên ngoài để đối chiếu/trừ nền hoặc tách tín hiệu trực tiếp từ tệp stego.

- **Tài liệu tham khảo:**
  - [1] BYU-CSA, `old-ctf-challenges/forensics-steganography/blue-3/README.md`: https://github.com/BYU-CSA/old-ctf-challenges/blob/master/forensics-steganography/blue-3/README.md
  - [2] ImaginaryCTF, `ImaginaryCTF-2024-Challenges/Forensics/Sleepy Alarm/readme.md`: https://github.com/ImaginaryCTF/ImaginaryCTF-2024-Challenges/blob/main/Forensics/Sleepy%20Alarm/readme.md


## 2026-11-29 — Bước B2: Khảo sát GUI trực quan trên Aperi'Solve (20:00 – 20:45)

- Dữ liệu phân tích được lấy từ Aperi'Solve khi tải lên `data/blue3/blue.png` và lưu nguyên bản tại `results/manual/b2-blue3-aperisolve.log`.
- Tổng hợp kết quả từ Aperi'Solve:
  - `exiftool` / `pngcheck` / `pcrt`: ảnh PNG chuẩn `512x512`, 8-bit RGB, non-interlaced, dung lượng `9406` bytes, gồm đúng 3 chunk chuẩn (`IHDR`, `IDAT` 9349 bytes, `IEND`), không có lỗi CRC hay chunk dư thừa.
  - `binwalk` / `foremost`: chỉ có 1 luồng nén zlib tại offset `0x29`, không phát hiện tệp nhúng ẩn phía sau.
  - `identify`: thống kê kênh màu cho thấy giá trị min–max trên R, G, B chỉ dao động rất hẹp quanh màu nền xanh, gợi ý thông tin ẩn nằm trực tiếp trong sai khác giá trị pixel.
  - `zsteg` / `strings`: không có chuỗi flag đọc được trực tiếp qua các bit-plane LSB/MSB thông thường hoặc chuỗi ASCII thô.
  - Bằng chứng ảnh bit-plane (lộ vệt đường chéo chính trên Aperi'Solve): `evidence/manual/2026-11-29-blue3-b2-aperisolve.png`.
- Ghi chú: Aperi'Solve trả về kết quả cache theo MD5 (`50e20c3c11b894e904d215d23b22ee11`) từ lượt quét trên server ngày 2026-11-27 15:18 UTC, khác với ngày truy cập thực tế 2026-11-29.

## 2026-11-29 — Bước B3: Thống kê pixel & màu sắc trên `blue.png` (20:45 – 22:00)

- Lệnh thực thi (Pillow + NumPy):
  ```bash
  python -c "
  import numpy as np
  from PIL import Image

  img = Image.open('data/blue3/blue.png')
  arr = np.array(img)
  pixels = arr.reshape(-1, 3)
  colors, counts = np.unique(pixels, axis=0, return_counts=True)
  bg_idx = int(np.argmax(counts))
  bg = tuple(int(v) for v in colors[bg_idx])
  bg_count = int(counts[bg_idx])
  total = pixels.shape[0]
  ys, xs = np.where(np.any(arr != colors[bg_idx], axis=2))
  max_diag = int(np.max(np.abs(xs - ys)))

  print(f'size: {img.width}x{img.height}')
  print(f'mode: {img.mode}')
  print(f'total_pixels: {total}')
  print(f'unique_colors: {len(colors)}')
  print(f'background_color: {bg} ({bg_count}/{total} = {bg_count / total * 100:.2f}%)')
  print(f'non_background_pixels: {len(xs)}')
  print(f'non_background_band: |x - y| <= {max_diag}')
  "
  ```
- Kết quả (`results/manual/b3-blue3-stats.log`):
  - `size: 512x512`
  - `mode: RGB`
  - `total_pixels: 262144`
  - `unique_colors: 49`
  - `background_color: (64, 77, 205) (258916/262144 = 98.77%)`
  - `non_background_pixels: 3228`
  - `non_background_band: |x - y| <= 9`
  - Bằng chứng ảnh terminal: `evidence/terminal/2026-11-29-blue3-b3-stats.png`.

## 2026-11-30 — Bước B4: Kiểm chứng thủ công khối chéo đầu tiên trên `blue.png` (06:00 – 07:15)

- **Giả thuyết lưới `n × n` (từ README & kết quả B3):** Dựa trên mô tả cấu trúc chia lưới `n × n` của bài Blue 3 kết hợp dải pixel khác nền `|x - y| <= 9` ở Bước B3, giả thuyết ảnh `512x512` được chia thành lưới `50 × 50` (`n = 50`, kích thước mỗi khối `b = 512 // 50 = 10`, tức `10x10` pixel); mỗi khối trên đường chéo chính mã hóa 1 ký tự ASCII bằng tổng độ lệch tuyệt đối trên 3 kênh RGB so với màu nền.
- **Màu nền tham chiếu:** `(64, 77, 205)` (khớp Bước B3, lấy từ pixel góc ngoài đường chéo `arr[0, -1]`).
- **Lệnh thực thi (khối 0, lưu log tại `results/manual/b4-blue3-block0.log`):**
  ```bash
  python -c "
  import numpy as np
  from PIL import Image

  arr = np.array(Image.open('data/blue3/blue.png'), dtype=int)
  n = 50
  b = arr.shape[0] // n          # 512 // 50 = 10
  bg = arr[0, -1]                # màu nền (64, 77, 205)
  block0 = arr[0:b, 0:b]         # khối chéo 0 (10x10)

  diff = np.abs(block0 - bg)
  dr, dg, db = (int(v) for v in diff.sum(axis=(0, 1)))
  ascii_code = dr + dg + db

  print(f'grid_n: {n}, block_size: {b}x{b}')
  print(f'background_rgb: {tuple(int(v) for v in bg)}')
  print(f'non_bg_pixels_in_block0: {int(np.any(diff > 0, axis=2).sum())}/{b * b}')
  print(f'channel_delta_sum (R, G, B): ({dr}, {dg}, {db})')
  print(f'manual_sum: {dr} + {dg} + {db} = {ascii_code} -> {repr(chr(ascii_code))}')
  " | tee results/manual/b4-blue3-block0.log
  ```
- **Kết quả tính tay & kiểm chứng:**
  - Khối 0 (`arr[0:10, 0:10]`, log `results/manual/b4-blue3-block0.log`): `58/100` pixel khác nền, tổng độ lệch kênh `(dR, dG, dB) = (30, 37, 31)` → `30 + 37 + 31 = 98` → ký tự `'b'`.
  - Khối 1 (`arr[10:20, 10:20]`): `68/100` pixel khác nền, tổng độ lệch kênh `(dR, dG, dB) = (33, 50, 38)` → `33 + 50 + 38 = 121` → ký tự `'y'`.
  - Kết luận: Hai ký tự đầu `'by'` khớp tiền tố định dạng flag `byuctf{...}` (Bước A3), xác nhận giả thuyết mã hóa theo tổng độ lệch RGB trên đường chéo chính.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-11-30-blue3-b4-block0.png`.

## 2026-11-30 — Bước B5: Tự động hóa decoder Blue 3 & kiểm thử đơn vị (07:20 – 08:45)

- **Mã nguồn & kiểm thử đã tạo:**
  - Gói `src/stegano/`: `__init__.py`, `__main__.py`, `image.py` (`_detect_background_color`, `decode_diagonal_grid`, `decode_blue3` quét lưới `n = 2..512`, cộng tổng độ lệch tuyệt đối 3 kênh RGB so với màu nền trên từng khối chéo chính và kiểm khớp định dạng `byuctf{[0-9a-zA-Z_]*}`), và `cli.py` (lệnh con `blue3` với `--min-n`, `--max-n`).
  - Bộ kiểm thử đơn vị & đối chiếu đầu ra trong `tests/`: `test_image.py` (3 test: ảnh thật `blue.png`, ảnh tổng hợp, ảnh đơn sắc âm tính) và `test_exact_match.py` (1 test kiểm tra CLI trả về đúng flag và `returncode = 0`).
- **Lệnh thực thi:**
  ```bash
  PYTHONPATH=src .venv/repro314/bin/python -m stegano blue3 data/blue3/blue.png | tee results/manual/b5-blue3-decode.log
  PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v
  ```
- **Kết quả:**
  - Decoder trên `data/blue3/blue.png` (lưu log tại `results/manual/b5-blue3-decode.log`): `grid_n = 50`, `block_size = 10`, `background_rgb = [64, 77, 205]`, `flag = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"`, `length = 50`, `format_valid = true`, mã thoát `0`.
  - Kiểm thử `unittest`: `4/4` test đạt `OK` (`Ran 4 tests in 0.338s`).
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-11-30-blue3-b5-decode.png`.

## 2026-11-30 — Bước B6: Đối chiếu nguồn chính thức, kiểm thử đơn vị & chốt Mốc 1 (09:00 – 10:30)

- **Đối chiếu nguồn ngoài chính thức `[1]`:**
  - Nguồn: `BYU-CSA/old-ctf-challenges` (`forensics-steganography/blue-3/README.md`, tham chiếu `create.py` và `solve.py`, tác giả Micheal Erickson).
  - Flag chính thức trong tài liệu gốc: `byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}` (50 ký tự) — khớp 50/50 ký tự với kết quả decoder ở Bước B5.
  - Cơ chế chính thức: từ ảnh nền xanh đồng nhất, chia lưới các khối vuông dọc đường chéo chính ứng với từng ký tự của flag, cộng `+1` vào một kênh màu ngẫu nhiên của pixel trong khối lặp lại đúng bằng mã ASCII ký tự; giải mã bằng cách thử độ dài `n`, cộng tổng độ lệch màu trong mỗi khối và lọc theo định dạng `byuctf{[0-9a-zA-Z_]*}`. Chế độ Hard khi thi chỉ phát hành duy nhất `blue.png`.
- **So sánh định lượng Cách A (Thủ công B1–B4) vs Cách B (Script tự động B5):**

| Tiêu chí | Cách A — Thủ công (B1–B4) | Cách B — Script tự động (B5) |
| --- | --- | --- |
| Thời gian thực hiện | ~3 giờ khảo sát & tính tay (`Aperi'Solve`, thống kê pixel, tính tay khối 0–1) | `< 0.4 s` mỗi lần chạy sau khi hoàn thiện script (`0.331 s` cho 4 unit test) |
| Độ lặp lại | Thấp (dễ sai sót nếu tính thủ công đủ 50 khối) | 100% (tự động hóa hoàn toàn, có bộ test hồi quy) |
| Điều kiện cần biết trước | Quan sát trực quan dải chéo `\|x - y\| <= 9` và suy đoán lưới `n = 50` | Chỉ cần tệp `blue.png` và định dạng `byuctf{[0-9a-zA-Z_]*}` (tự dò màu nền, quét `n = 2..512`) |
| Kết quả | Xác nhận 2 ký tự đầu `'by'` và chứng minh cơ chế khối chéo | Giải trọn vẹn 50/50 ký tự (`format_valid = true`, exit code `0`) |

- **Kiểm thử đơn vị (`tests/test_image.py`, `tests/test_exact_match.py`):**
  - Lệnh thực thi: `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v 2>&1 | tee results/manual/b6-blue3-tests.log`
  - Kết quả: `4/4` test đạt `OK` trong `0.331s` (`test_decode_blue3_real_artifact`, `test_decode_blue3_synthetic_image`, `test_decode_blue3_blank_image_fails`, `test_blue3_cli_exact_match`).
- **Trạng thái:** Chốt **Mốc 1** (Challenge 1 — Blue 3).

## 2026-11-30 — Bước S1: Khảo sát CLI 2 tệp âm thanh Sleepy Alarm (15:00 – 15:50)

- **Lệnh thực thi (lưu log tại `results/manual/s1-sleepy-cli.log`):**
  - `file data/sleepy_alarm/morning_n_breakfast.mp3 data/sleepy_alarm/morning_n_breakfast_original.mp3`
  - `ffprobe -hide_banner -v error -show_format -show_streams <tệp>`
  - `.venv/repro314/bin/python -c` gọi `soundfile.info()` trên cả 2 tệp.
- **Kết quả so sánh thông số kỹ thuật:**

| Thuộc tính | `morning_n_breakfast.mp3` (stego) | `morning_n_breakfast_original.mp3` (gốc) |
| --- | --- | --- |
| Định dạng (`file`) | MPEG ADTS, layer III, v1, 128 kbps, 44.1 kHz, JntStereo | MPEG ADTS, layer III, v1, 128 kbps, 44.1 kHz, JntStereo |
| Tần số lấy mẫu & kênh | `44100` Hz, `2` kênh (`stereo`) | `44100` Hz, `2` kênh (`stereo`) |
| Số mẫu (`soundfile.info`) | `441840` frames | `438912` frames |
| Thời lượng | `10.019048` s (~`10,019` s) | `9.952653` s (~`9,953` s) |
| Encoder (`ffprobe`) | `LAME3.101` | `LAME3.97` |
| Bitrate stream / format (`ffprobe`) | `142611` / `143153` bps (`179283` bytes) | `128000` / `129006` bps (`160495` bytes) |

- **Nhận xét:** Bản stego dài hơn bản gốc `2928` mẫu (~`66,4 ms`) và được nén lại bằng `LAME3.101` (khác encoder `LAME3.97` của bản gốc), giải thích sự lệch pha/độ trễ encoder padding cần căn chỉnh trước khi trừ nền ở các bước sau.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-11-30-sleepy-s1-cli.png`.

## 2026-11-30 — Bước S2: Khảo sát Spectrogram trên GUI Wavacity/Audacity (16:00 – 16:40)

- **Thao tác thực hiện:**
  - Mở đồng thời cả 2 tệp `data/sleepy_alarm/morning_n_breakfast.mp3` (stego) và `data/sleepy_alarm/morning_n_breakfast_original.mp3` (gốc) trên GUI Wavacity/Audacity.
  - Chuyển chế độ hiển thị sang `Spectrogram` với `Max Frequency = 12000 Hz`.
- **Quan sát trực quan:**
  - Trên **kênh trái (Left)** của tệp stego `morning_n_breakfast.mp3` xuất hiện rõ một vạch ngang tần số hẹp tại khoảng `8 kHz` (`8000 Hz`), kéo dài từ `0.0 s` đến `7.0 s`.
  - Kênh phải (Right) của tệp stego và cả hai kênh của tệp gốc `morning_n_breakfast_original.mp3` không xuất hiện vạch ngang tại `8 kHz`.
- **Nhận định:** Tín hiệu ẩn được điều chế trên sóng mang quanh `8 kHz` ở kênh trái trong đoạn `0.0–7.0 s`, làm cơ sở trực tiếp cho bước căn chỉnh độ lệch thời gian và tách phổ/giải điều chế ở các bước tiếp theo (S3–S4).
- **Bằng chứng ảnh GUI:** `evidence/manual/2026-11-30-sleepy-s2-spectrogram.png`.

## 2026-11-30 — Bước S3: Phân tích mật độ phổ (Periodogram) 7 giây đầu tệp stego (16:50 – 17:40)

- **Script & lệnh thực thi:**
  - Tạo script `scripts/inspect_discovery_signals.py` tính `scipy.signal.periodogram` cho 7,0 s đầu kênh trái (`308700` mẫu ở `44100 Hz`) của `data/sleepy_alarm/morning_n_breakfast.mp3`.
  - Lệnh chạy:
    ```bash
    .venv/repro314/bin/python scripts/inspect_discovery_signals.py --self-check
    .venv/repro314/bin/python scripts/inspect_discovery_signals.py
    ```
- **Kết quả (`results/discovery-signals.json`):**
  - Tự kiểm tra `--self-check` (tín hiệu sin chuẩn `8000 Hz`): `self-check PASS`.
  - Đỉnh phổ chính (giai điệu nền): `1598.71 Hz` (~`1.598,7 Hz`).
  - Đỉnh trong băng `7900–8100 Hz`: `8000.0 Hz`.
  - Tỷ lệ công suất băng `7,9–8,1 kHz`: `0.000257` (`0.0257%`, làm tròn ~`0,03%` tổng công suất).
- **Nhận xét hướng không dùng reference (Cách A):** Vì công suất sóng mang `8 kHz` chỉ chiếm ~`0,03%` và bị che phủ mạnh bởi nhạc nền (~`1,6 kHz`), việc lọc thông dải trên GUI (Audacity/Wavacity) hay đọc thủ công từng khung `20 ms` rất dễ nhiễu mức biên độ; cần chuyển sang bước căn chỉnh tương quan và trừ nền bằng tệp gốc ở Bước S4.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-11-30-sleepy-s3-periodogram.png`.

## 2026-12-01 — Bước S4: Căn chỉnh tương quan chéo (Cross-correlation) & trừ nền (08:40 – 09:40)

- **Lệnh thực thi (lưu log tại `results/manual/s4-sleepy-align.log`):**
  - Chạy Python (`scipy.signal.correlate(..., mode='full', method='fft')` + `correlation_lags`) trên kênh trái của `data/sleepy_alarm/morning_n_breakfast.mp3` (`441840` mẫu) và `data/sleepy_alarm/morning_n_breakfast_original.mp3` (`438912` mẫu) tại `44100 Hz`, căn chỉnh và trừ nền để đo tín hiệu dư (`residual`).
- **Kết quả đo (`results/manual/s4-sleepy-align.log`):**
  - Độ lệch tối ưu (`lag`): `1729` mẫu (`39.206 ms`), vùng chồng lấp `438912` mẫu.
  - Hệ số tương quan Pearson sau căn chỉnh: `corr_mono = 0.999873`, `corr_left = 0.999803`, `corr_right = 0.999897`.
  - Biên độ RMS kênh trái: giảm `98.01%`, từ `0.155332` (stego) xuống `0.003085` (residual).
  - Phổ periodogram trên 7,0 s đầu của tín hiệu dư (`residual_left`): đỉnh phổ chuyển hẳn về `8000.00 Hz`, tỷ lệ công suất băng `7900–8100 Hz` tăng từ `0.0257%` (trước trừ nền, Bước S3) lên `52.40%` (sau trừ nền).
- **Nhận xét:** Hệ số tương quan kênh trái (`0.999803`) thấp hơn kênh phải (`0.999897`) phù hợp với việc tín hiệu ASK `8 kHz` được chèn riêng vào kênh trái. Đoạn `0..1728` mẫu đầu tiên nằm trước điểm căn chỉnh (`lag = 1729`) tạo thành vùng prefix chưa có phần nền đối chiếu để trừ, cần kiểm tra riêng ở Bước S5.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-12-01-sleepy-s4-align.png`.

## 2026-12-01 - Bước S5: Trừ tín hiệu nền, so sánh phổ công suất trước–sau & kiểm chứng vùng Prefix (11:00 - 12:10)

- **Cập nhật script & lệnh thực thi:**
  - Mở rộng `scripts/inspect_discovery_signals.py` để tự động căn chỉnh kênh trái (`lag = 1729`), trừ bản gốc, so sánh periodogram 7,0 s trước/sau trừ và xuất biểu đồ SVG `report/figures/sleepy_s5_psd_before_after.svg` (`0–12 kHz`).
  - Lệnh chạy:
    ```bash
    .venv/repro314/bin/python scripts/inspect_discovery_signals.py --self-check
    .venv/repro314/bin/python scripts/inspect_discovery_signals.py | tee results/manual/s5-sleepy-psd.log
    ```
- **So sánh phổ công suất trước và sau trừ nền (`results/discovery-signals.json`, `results/manual/s5-sleepy-psd.log`):**
  - Tự kiểm tra `--self-check`: `self-check PASS`.
  - Trước trừ nền (`stego_7s_periodogram`, kênh trái 7,0 s đầu): đỉnh phổ `1598.71 Hz`, công suất băng `7900–8100 Hz` chiếm `0.0257%` (~`0,03%`).
  - Sau trừ nền (`residual_aligned_7s_periodogram`, 7,0 s vùng căn chỉnh): đỉnh phổ tập trung đúng tại `8000.0 Hz`, tỷ lệ công suất băng `7900–8100 Hz` tăng lên `52.4007%` (~`52,40%`); nếu tính đủ cả đoạn đầu `0..1728` mẫu (`residual_full_7s_periodogram`) đạt `53.1176%`.
- **Kiểm chứng vùng Prefix `0..1728` mẫu (`results/manual/s5-sleepy-prefix.log`):**
  - Khoảng `0..1728` mẫu (`39.206 ms`, trước `lag = 1729`) có `stego_right_prefix_rms = 0.000001` (nhạc nền chưa vào ở cả kênh phải lẫn phần đầu bản gốc), trong khi `stego_left_prefix_rms = 0.002672`.
  - Biên độ chiếu I/Q tại `8000 Hz` của 2 symbol đầu (`882` mẫu/symbol) là `sym 0 [0:882] = 0.001982` và `sym 1 [882:1764] = 0.005007` (khớp sát hai mức chuẩn `~0.0020` và `~0.0050`), chứng minh 2 symbol prefix vẫn giữ nguyên tín hiệu ASK sạch dù chưa có bản gốc để trừ.
- **Biểu đồ & bằng chứng:** `report/figures/sleepy_s5_psd_before_after.svg`; ảnh chụp `evidence/manual/2026-12-01-sleepy-s5-psd-compare.png`.

## 2026-12-01 — Bước S6: Chiếu I/Q, phân cụm 3 mức ASK & giải mã thử nghiệm (không prefix vs có prefix) (12:30 – 13:55)

- **Phương pháp & lệnh thực thi (`results/manual/s6-sleepy-iq-clusters.log`):**
  - Chiếu từng khung symbol `20 ms` (`882` mẫu ở `44100 Hz`, tốc độ `50 baud`) lên cặp trực giao `cos` / `sin` tại sóng mang `8000 Hz` để thu biên độ không phụ thuộc pha, sau đó phân cụm `k-means 1D` (`k = 3`) thành 3 mức theo thứ tự tăng dần: `separator` / bit `0` / bit `1` (phù hợp phân bố 3 cụm tách biệt và đặc tả archive `[2]`).
- **Kết quả đối chiếu hai trường hợp:**
  - **Trường hợp 1 — Không giữ prefix (bắt đầu từ `lag = 1729`, `348` symbol):**
    - Tâm 3 cụm: `[0.00018, 0.00202, 0.00491]`, số mẫu `[38, 152, 158]`.
    - Khoảng tách cụm: `[(4e-05, 0.00036), (0.00167, 0.00235), (0.00435, 0.00522)]`.
    - `38` separator, `1` nhóm byte lỗi (bị hụt 2 symbol đầu của ký tự `'i'`), giải ra **38 ký tự**: `ctf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}`.
  - **Trường hợp 2 — Có giữ prefix (`0..1728` mẫu đầu lấy từ stego, `350` symbol):**
    - Tâm 3 cụm: `[0.0001, 0.002, 0.00497]`, số mẫu `[38, 153, 159]`.
    - Khoảng tách cụm: `[(1e-05, 0.00029), (0.00174, 0.00228), (0.00446, 0.00525)]` (3 cụm tách biệt hoàn toàn không chồng lấn).
    - `38` separator, `0` nhóm lỗi, giải đủ **39 ký tự**: `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}`.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-12-01-sleepy-s6-iq-clusters.png`.

## 2026-12-01 — Bước S7: Phân cụm 3 mức biên độ ASK & vẽ Histogram 350 biên độ (14:00 – 15:10)

- **Script & lệnh thực thi:**
  - Tạo script `scripts/render_report_figures.py` thực hiện chiếu I/Q `350` symbol (`8000 Hz`, `50 baud`), phân cụm `k-means 1D` thành 3 mức (`separator`, `bit_0`, `bit_1`) và xuất biểu đồ histogram 60 khoảng (`[0.0, 0.006]`) tại `report/figures/sleepy_s7_ask_histogram.svg`.
  - Lệnh chạy:
    ```bash
    .venv/repro314/bin/python scripts/render_report_figures.py --self-check
    .venv/repro314/bin/python scripts/render_report_figures.py | tee results/manual/s7-sleepy-histogram.log
    ```
- **Kết quả phân cụm & histogram (`results/manual/s7-sleepy-histogram.log`):**
  - Tự kiểm tra `--self-check`: `self-check PASS`.
  - Tổng số symbol: `350` (`38 + 153 + 159`).

| Cụm ASK | Số mẫu | Tâm cụm (`centroid`) | Giá trị nhỏ nhất (`min`) | Giá trị lớn nhất (`max`) |
| --- | ---: | ---: | ---: | ---: |
| `separator` | `38` | `0.000103` | `0.000005` | `0.000292` |
| `bit_0` | `153` | `0.001997` | `0.001744` | `0.002277` |
| `bit_1` | `159` | `0.004973` | `0.004456` | `0.005246` |

- **Ngưỡng phân tách & độ tách cụm:** 2 ngưỡng trung điểm nằm tại `0.00105` và `0.003485`; khoảng trống an toàn giữa các cụm đạt `0.001452` (`separator`–`bit_0`) và `0.002179` (`bit_0`–`bit_1`), hoàn toàn không có chồng lấn.
- **Biểu đồ & bằng chứng:** `report/figures/sleepy_s7_ask_histogram.svg`; ảnh chụp `evidence/manual/2026-12-01-sleepy-s7-ask-histogram.png`.

## 2026-12-01 — Đóng gói decoder Sleepy Alarm & bộ test hồi quy cuối ngày (17:00 – 18:00)

- **Mã nguồn & kiểm thử đã hoàn thiện:**
  - `src/stegano/audio.py` (`align_and_subtract`, `project_iq_amplitudes`, `kmeans_1d_three`, `decode_sleepy_alarm`), cập nhật `src/stegano/cli.py` (lệnh con `sleepy-alarm` hỗ trợ `--reference`, `--carrier-hz`, `--baud`, `--duration`) và `src/stegano/__init__.py`.
  - `tests/test_audio.py` (3 test: giải mã thật có `--reference`, đối chứng âm tính không `--reference`, và test hồi quy prefix `lag = 1,5 symbol` = `1323` mẫu) và mở rộng `tests/test_exact_match.py` (thêm 2 test CLI `sleepy-alarm` có/không `--reference`).
- **Lệnh thực thi & kết quả:**
  - `PYTHONPATH=src .venv/repro314/bin/python -m stegano sleepy-alarm data/sleepy_alarm/morning_n_breakfast.mp3 --reference data/sleepy_alarm/morning_n_breakfast_original.mp3 | tee results/manual/s7-sleepy-decode.log`: `lag_samples = 1729`, `correlation = 0.999873`, `symbols = 350`, `separators = 38`, `invalid_groups = 0`, `flag = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"`, `length = 39`, `format_valid = true`, mã thoát `0`.
  - Chạy không `--reference` (`reference_free`): `separators = 40`, `invalid_groups = 10`, `flag = null`, `format_valid = false`, mã thoát `2` (giữ nguyên làm đối chứng âm tính).
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v`: `9/9` test đạt `OK` (`Ran 9 tests in 1.732s`).

## 2026-12-01 — Rà soát & chỉnh bố cục biểu đồ S7 (18:00 – 18:40)

- **Chỉnh sửa mã nguồn (`scripts/render_report_figures.py`):**
  - Tái sử dụng trực tiếp các hàm lõi `align_and_subtract`, `project_iq_amplitudes` và `kmeans_1d_three` từ `src/stegano/audio.py` thay cho đoạn mã lặp lại.
  - Sửa lỗi chồng chữ trong `report/figures/sleepy_s7_ask_histogram.svg` (chú giải 3 cụm trước đó đè lên cột `bit_0` và tiêu đề sát mép trên): chuyển hàng chú giải lên phía trên khung đồ thị (`y = 58`), tăng khoảng trống trục tung lên `80` (`900x480`) để tách biệt hoàn toàn các cột histogram, nhãn tâm cụm (`c0`, `c1`, `c2`) và ngưỡng phân tách (`th=0.00105`, `th=0.00348`).
- **Kiểm chứng lại sau chỉnh sửa:**
  - `.venv/repro314/bin/python scripts/render_report_figures.py --self-check`: `self-check PASS`.
  - `.venv/repro314/bin/python scripts/render_report_figures.py | tee results/manual/s7-sleepy-histogram.log`: khớp nguyên số liệu `total_symbols = 350`, 3 cụm `separator` (`38`, tâm `0.000103`), `bit_0` (`153`, tâm `0.001997`), `bit_1` (`159`, tâm `0.004973`), hai ngưỡng `[0.00105, 0.003485]` và khoảng trống `[0.001452, 0.002179]`.
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v`: `9/9` test đạt `OK` (`Ran 9 tests in 1.594s`).
- **Ghi chú bằng chứng ảnh #11:** Ảnh chụp `evidence/manual/2026-12-01-sleepy-s7-ask-histogram.png` lúc `15:04` còn dính thanh địa chỉ Chrome cắt vào tiêu đề và mang bố cục SVG cũ bị chồng chữ; cần chụp lại gọn khung biểu đồ SVG mới.

## 2026-12-01 — Bước S8: Đo kiểm lại tham số ASK trên tín hiệu dư & đối chiếu nguồn ngoài (19:15 – 20:45)

- **Mục đích:** Thực hiện đo kiểm lại (*parameter re-check*) trực tiếp trên tín hiệu dư sau khi trừ reference để kiểm chứng độc lập tần số sóng mang, độ rộng symbol, tốc độ baud và thời điểm sóng mang tắt mà không giả định cứng `8000 Hz` / `50 baud` / `7.0 s`.
- **Mã nguồn & lệnh thực thi:**
  - Tạo `scripts/measure_ask_params.py` (tái sử dụng `align_and_subtract` và `kmeans_1d_three` từ `src/stegano/audio.py`, giải điều chế baseband phức kết hợp lượng tử hóa 3 mức để đếm khoảng chuyển mức và điểm rơi).
  - `.venv/repro314/bin/python scripts/measure_ask_params.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/measure_ask_params.py` (xuất `results/ask_params.json`).
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.740s`).
- **Kết quả đo kiểm trực tiếp (`results/ask_params.json`):**
  - Độ lệch căn chỉnh: `alignment_lag_samples = 1729` (`44100 Hz`).
  - Đỉnh phổ periodogram trên phần dư đã căn chỉnh: `carrier_peak_hz = 7999.98 Hz`, băng `[7899.98, 8099.98] Hz` (`±100 Hz`) chiếm `47.41%` tổng công suất (`band_power_ratio = 0.474143`).
  - Phân tích `220` lần chuyển mức trên đường bao baseband (lọc `128` khoảng đơn symbol): độ rộng trung bình `887.44` mẫu, chu kỳ `symbol_period_ms = 20.12 ms`, tương ứng tốc độ `estimated_baud = 49.69 baud` (~`50 baud`).
  - Thời điểm sóng mang tắt: `carrier_end_sample = 308784` (`7.0019 s`).
- **Đối chiếu flag & tham số với nguồn ngoài chính thức `[2]`:**
  - Nguồn: ImaginaryCTF 2024 (`ImaginaryCTF/ImaginaryCTF-2024-Challenges`, `Forensics/Sleepy Alarm/readme.md` và `src/createsignal.m`) `[2]` (URL: `https://github.com/ImaginaryCTF/ImaginaryCTF-2024-Challenges/blob/main/Forensics/Sleepy%20Alarm/readme.md`).
  - Kết quả đối chiếu: Flag 39 ký tự `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` khớp chính xác với lưu trữ chính thức `[2]`; các tham số đo lại (`7999.98 Hz`, `20.12 ms` / `49.69 baud`, `7.0019 s`, 3 mức biên độ separator / bit 0 / bit 1) nhất quán với đặc tả điều chế ASK (`8000 Hz`, `50 baud`, `7.0 s`) trong `[2]`.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-12-01-sleepy-s8-ask-params.png` (chụp ngày `2026-12-01` theo ngày thực thi thực tế; đối ứng với Ảnh #12 trong kế hoạch).

## 2026-12-01 — Chạy sạch lần 1 (Clean Repro 1) trong môi trường mới `/tmp/steg-clean-1` (21:00 – 21:55)

- **Mục đích:** Tái hiện toàn bộ quy trình kiểm chứng trên một môi trường ảo hoàn toàn mới nằm ngoài thư mục dự án, cài đặt đúng từ `requirements-lock.txt` để xác nhận tính độc lập và ổn định của kết quả.
- **Khởi tạo & cài đặt (`results/clean-repro-1/01-env.log`):**
  - Tạo venv `/tmp/steg-clean-1` bằng `/opt/homebrew/opt/python@3.14/bin/python3.14 -m venv /tmp/steg-clean-1`.
  - Cài đặt `/tmp/steg-clean-1/bin/pip install -r requirements-lock.txt` → đủ 7 gói khóa phiên bản (`cffi==2.1.1`, `numpy==2.5.5`, `pillow==13.0.0`, `pycparser==3.12`, `scipy==1.18.1`, `soundfile==0.14.0`, `typing_extensions==4.16.0`), `pip check` trả về `No broken requirements found.` (`Python 3.14.10`).
- **Kết quả chạy lại toàn bộ pipeline bằng `/tmp/steg-clean-1/bin/python`:**
  - `scripts/verify_artifacts.py` (`results/clean-repro-1/02-verify-artifacts.log`): `3/3 artifacts verified` (exit `0`).
  - `python -m unittest discover -s tests -v` (`results/clean-repro-1/03-unittest.log`): `9/9` test đạt `OK` (`Ran 9 tests in 1.800s`).
  - Decoder `blue3` (`results/clean-repro-1/04-blue3-decode.json`): `flag = "byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}"`, `length = 50`, `format_valid = true`, exit `0`; `diff -u` với `results/manual/b5-blue3-decode.log` cho `0` khác biệt.
  - Decoder `sleepy-alarm` có `--reference` (`results/clean-repro-1/05-sleepy-decode.json`): `flag = "ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}"`, `length = 39`, `format_valid = true`, exit `0`; `diff -u` với `results/manual/s7-sleepy-decode.log` cho `0` khác biệt.
  - Decoder `sleepy-alarm` không `--reference` (`results/clean-repro-1/06-sleepy-ref-free.json`): `format_valid = false`, `invalid_groups = 10`, `flag = null`, exit `2` (đối chứng âm tính).
  - `scripts/measure_ask_params.py --self-check` (`self-check PASS`) và chạy đo thật (`results/clean-repro-1/07-ask-params.json`): `diff -u` với `results/ask_params.json` cho `0` khác biệt (`7999.98 Hz`, `47.41%`, `20.12 ms` / `49.69 baud`, tắt ở `308784` = `7.0019 s`).
- **Dọn dẹp & bằng chứng:**
  - Đã xóa sạch venv tạm (`rm -rf /tmp/steg-clean-1`, xác nhận không còn tồn tại).
  - Bằng chứng ảnh terminal (Ảnh #15): `evidence/terminal/2026-12-01-common-clean1-unittest.png` (ghi chú ngày thực thi thực tế `2026-12-01`).

## 2026-12-02 — Bước E1: Thử nghiệm giải mã không dùng reference (05:45 – 07:00)

- **Giả thuyết trước khi chạy:** Sóng mang 8 kHz chỉ được chèn ở kênh trái (`L`) còn phần nhạc nền ở giữa hai kênh (`L`, `R`) giống nhau; do đó phép trừ kênh `L - R` sẽ khử phần lớn nhạc nền trước khi giải điều chế theo pipeline S7, và kết hợp lọc band-pass `7,5–8,5 kHz` sẽ giúp tách riêng dải sóng mang quanh `8 kHz` mà không cần tệp gốc `--reference`.
- **Script & lệnh thực thi:**
  - Tạo `scripts/run_e1_ref_free.py` (dùng lại `project_iq_amplitudes`, `kmeans_1d_three`, `_decode_symbols` và `decode_sleepy_alarm` từ `src/stegano/audio.py`).
  - `.venv/repro314/bin/python scripts/run_e1_ref_free.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_e1_ref_free.py` (lưu `results/e1_ref_free.json`).
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.655s`).
- **Kết quả đối chiếu với bản giải có `--reference` (`39/39` ký tự, `0` nhóm lỗi):**

| Phương án | Separator | Nhóm byte hỏng | Số ký tự đúng / 39 | Tâm 3 cụm | Hợp lệ (`exit_code`) | Chuỗi giải ra |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Đối chứng có `--reference` | `38` | `0` | `39/39` | `[0.000103, 0.001997, 0.004973]` | Đạt (`0`) | `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` |
| (1) Chỉ `L - R` | `38` | `0` | `39/39` | `[0.000044, 0.001992, 0.004992]` | Đạt (`0`) | `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` |
| (2) Chỉ band-pass `7,5–8,5 kHz` (kênh `L`) | `42` | `14` | `5/39` | `[0.000391, 0.002074, 0.004911]` | Thất bại (`2`) | `ictsn33_NaYukiaarm_2234dc1b2}` |
| (3) Kết hợp `L - R` + band-pass `7,5–8,5 kHz` | `38` | `0` | `39/39` | `[0.000052, 0.002001, 0.004978]` | Đạt (`0`) | `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` |

- **Phân tích kết quả:** Giả thuyết được kiểm chứng rõ rệt trên dữ liệu thật: vì phần nhạc chuông gốc gần như giống hệt nhau trên hai kênh (`center-panned`), phép trừ `L - R` loại bỏ gần như toàn bộ nhiễu nhạc nền quanh `8 kHz` (`tâm separator` hạ xuống `0.000044`), giúp giải đủ `39/39` ký tự (`0` nhóm lỗi) cả khi dùng `L - R` đơn thuần lẫn `L - R` + band-pass `7,5–8,5 kHz`. Ngược lại, nếu chỉ lọc band-pass `7,5–8,5 kHz` trên kênh `L` mà không trừ kênh `R`, năng lượng nhạc nền lọt trong băng `8 kHz` làm lệch biên độ nhỏ ở mức `separator` (`0.000391` so với `0.000103`), sinh `42` separator giả, `14` nhóm byte hỏng và chỉ khớp `5/39` ký tự theo vị trí (`exit_code = 2`).
- **Bằng chứng ảnh terminal (Ảnh #13):** `evidence/terminal/2026-12-02-sleepy-e1-noref.png`.

## 2026-12-02 — Bước E2: Khớp gain bình phương tối thiểu (12 trial) & đo biên độ 8 kHz vùng prefix (07:00 – 08:30)

- **Giả thuyết trước khi chạy:** Lệch biên độ giữa tệp stego và tệp reference làm sót nhạc nền sau phép trừ trực tiếp (`s - r`); khớp hệ số khuếch đại `alpha = dot(s_ov, r_ov) / dot(r_ov, r_ov)` bằng bình phương tối thiểu trước khi trừ (`s_ov - alpha * r_ov`) sẽ khử sạch nhạc nền và phục hồi nhiều trial gain hơn.
- **Script & lệnh thực thi:**
  - Tạo `scripts/run_e2_gain_ls.py` (dùng lại `align_and_subtract`, `project_iq_amplitudes`, `kmeans_1d_three`, `_decode_symbols` từ `src/stegano/audio.py`).
  - `.venv/repro314/bin/python scripts/run_e2_gain_ls.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_e2_gain_ls.py` (lưu `results/e2_gain_ls.json`).
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.777s`).
- **Bảng so sánh 12 trial gain (chuẩn hóa biên độ PCM trong `[-1, 1]`):**

| Phía chỉnh | Gain | Peak trước clip | Mẫu bị clip (tổng / kênh `L`) | Không chuẩn hóa (`raw`) | Có khớp gain LS (`alpha`) |
| --- | ---: | ---: | ---: | --- | --- |
| `stego` | `×0.25` | `0.244822` | `0` / `0` | FAIL (`0/39`, `176` nhóm lỗi) | **PASS (`39/39`, `0` lỗi, `α=0.2500`)** |
| `stego` | `×0.5` | `0.489644` | `0` / `0` | FAIL (`3/39`, `22` nhóm lỗi) | **PASS (`39/39`, `0` lỗi, `α=0.5000`)** |
| `stego` | `×0.75` | `0.734467` | `0` / `0` | **PASS (`39/39`, `0` lỗi)** | **PASS (`39/39`, `0` lỗi, `α=0.7500`)** |
| `stego` | `×1.25` | `1.224111` | `883` / `443` | FAIL (`12/39`, `1` nhóm lỗi) | FAIL (`12/39`, `1` nhóm lỗi, `α=1.2475`) |
| `stego` | `×1.5` | `1.468933` | `3898` / `1958` | FAIL (`6/39`, `4` nhóm lỗi) | FAIL (`7/39`, `6` nhóm lỗi, `α=1.4816`) |
| `stego` | `×1.75` | `1.713755` | `9376` / `4690` | FAIL (`5/39`, `5` nhóm lỗi) | FAIL (`5/39`, `5` nhóm lỗi, `α=1.6932`) |
| `reference` | `×0.25` | `0.245783` | `0` / `0` | FAIL (`3/39`, `19` nhóm lỗi) | **PASS (`39/39`, `0` lỗi, `α=3.9999`)** |
| `reference` | `×0.5` | `0.491566` | `0` / `0` | FAIL (`4/39`, `6` nhóm lỗi) | **PASS (`39/39`, `0` lỗi, `α=1.9999`)** |
| `reference` | `×0.75` | `0.737349` | `0` / `0` | **PASS (`39/39`, `0` lỗi)** | **PASS (`39/39`, `0` lỗi, `α=1.3333`)** |
| `reference` | `×1.25` | `1.228915` | `877` / `438` | FAIL (`7/39`, `2` nhóm lỗi) | FAIL (`7/39`, `2` nhóm lỗi, `α=0.8014`) |
| `reference` | `×1.5` | `1.474698` | `3884` / `1942` | FAIL (`6/39`, `6` nhóm lỗi) | FAIL (`4/39`, `4` nhóm lỗi, `α=0.6736`) |
| `reference` | `×1.75` | `1.720481` | `9387` / `4694` | FAIL (`5/39`, `11` nhóm lỗi) | FAIL (`5/39`, `6` nhóm lỗi, `α=0.5866`) |

- **Tổng hợp tỷ lệ phục hồi & lý giải `×0.75` PASS vs `×1.25` FAIL:**
  - Khớp gain bằng bình phương tối thiểu nâng số trial giải đúng từ **`2/12`** (không chuẩn hóa) lên **`6/12`** (phục hồi toàn bộ 6/6 trial giảm gain `×0.25`, `×0.5`, `×0.75` ở cả hai phía).
  - Dù đều lệch đúng `25%` biên độ, `×0.75` cho peak `0.734467` (`stego`) và `0.737349` (`reference`) vẫn nằm gọn trong dải tuyến tính `[-1.0, 1.0]` (`0` mẫu bị clip) nên phép trừ `s - α·r` triệt tiêu hoàn toàn nhạc nền. Ngược lại, vì hai tệp gốc đã có đỉnh sát `1.0` (`stego_peak = 0.979289`, `reference_peak = 0.983132`), nhân `×1.25` đẩy đỉnh lên `1.224111` / `1.228915`, gây **bão hòa cắt ngọn (hard-clipping)** tại `±1.0` trên `883` mẫu (`443` mẫu kênh `L`) của `stego` và `877` mẫu (`438` mẫu kênh `L`) của `reference`; méo phi tuyến này sinh hài bậc cao tràn vào băng `8 kHz` mà nhân vô hướng `α` không thể trừ sạch.
- **Đo biên độ 8 kHz vùng prefix `0..1728` (`1729` mẫu) để giải thích 2 symbol đầu:**
  - Tại `1729` mẫu đầu (trước `lag = 1729`, nơi chưa trừ được reference): biên độ `8 kHz` của nhạc nền trên kênh phải `stego_right` là `0.000000` (`rms = 0.000001`), và trên `1729` mẫu mở đầu của bản gốc `orig_left` chỉ là `0.000004` (`rms = 0.000729`).
  - Trong khi đó, biên độ sóng mang đo được ở 2 symbol đầu trên kênh trái `stego_left` là `sym 0 = 0.001982` (`bit 0`) và `sym 1 = 0.005007` (`bit 1`, gấp **`1186,1` lần** mức `0.000004` của đoạn mở đầu nhạc gốc), giải thích định lượng vì sao 2 symbol đầu không bị nhạc làm sai và giữ trọn vẹn ký tự `'i'` đầu flag.
- **Bằng chứng ảnh terminal:** `evidence/terminal/2026-12-02-sleepy-e2-gain-ls.png`.

## 2026-12-02 — Bước E3: Ma trận độ bền (Robustness) Blue 3 (9 biến thể) & Sleepy Alarm (23 trial) (08:40 – 10:10)

- **Giả thuyết trước khi chạy:** Biến đổi mạnh hơn (tương phản, cắt ảnh, nhiễu cộng mức trung bình/cao, cắt ngọn biên độ, lọc band-pass một phía) sẽ phá được thông điệp ẩn; còn `GaussianBlur(radius=0.3)` quá nhẹ nên không làm lệch tổng sai khác RGB trên đường chéo và không phá được flag Blue 3.
- **Script & lệnh thực thi:**
  - Tạo `scripts/run_extended_robustness.py` (dùng lại `decode_blue3`, `_detect_background_color` từ `src/stegano/image.py` và `align_and_subtract`, `project_iq_amplitudes`, `kmeans_1d_three`, `_decode_symbols` từ `src/stegano/audio.py`).
  - `.venv/repro314/bin/python scripts/run_extended_robustness.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_extended_robustness.py` → xuất `results/robustness/blue3_extended_robustness.json` và `results/robustness/sleepy_alarm_robustness_matrix.json`.
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.740s`).
- **Ma trận độ bền Blue 3 — Baseline tách riêng (`1/1`), biến thể đạt `1/9`:**

| Trial | Phân loại | Hợp lệ (`format_valid`) | Khớp vị trí / 50 |
| --- | --- | --- | ---: |
| `baseline` | Baseline | **PASS** | `50/50` |
| `brightness_0.9` | Biến thể 1/9 | FAIL | `47/50` |
| `brightness_1.1` | Biến thể 2/9 | FAIL | `28/50` |
| `contrast_0.9` | Biến thể 3/9 | FAIL | `0/50` |
| `contrast_1.1` | Biến thể 4/9 | FAIL | `0/50` |
| `blur_0.3` | Biến thể 5/9 | **PASS** | `50/50` |
| `crop_16px` | Biến thể 6/9 | FAIL | `0/50` |
| `noise_sigma_0.5` | Biến thể 7/9 | FAIL | `0/50` |
| `noise_sigma_1.0` | Biến thể 8/9 | FAIL | `0/50` |
| `noise_sigma_2.0` | Biến thể 9/9 | FAIL | `0/50` |

- **Ma trận độ bền Sleepy Alarm (`23` trial) — Baseline tách riêng (`1/1`), biến thể đạt `5/22`:**

| Phía | Biến đổi | Hợp lệ | Khớp ký tự / 39 | Nhóm lỗi (`inv`) | Tương quan (`corr`) |
| --- | --- | --- | ---: | ---: | ---: |
| `none` | `baseline` (tách riêng) | **PASS** | `39/39` | `0` | `0.9999` |
| `stego` | `gain_0.25` | FAIL | `0/39` | `176` | `0.9999` |
| `stego` | `gain_0.5` | FAIL | `3/39` | `22` | `0.9999` |
| `stego` | `gain_0.75` | **PASS** | `39/39` | `0` | `0.9999` |
| `stego` | `gain_1.25` | FAIL | `12/39` | `1` | `0.9998` |
| `stego` | `gain_1.5` | FAIL | `6/39` | `4` | `0.9989` |
| `stego` | `gain_1.75` | FAIL | `5/39` | `5` | `0.9965` |
| `stego` | `noise_30dB` | **PASS** | `39/39` | `0` | `0.9996` |
| `stego` | `noise_20dB` | FAIL | `0/39` | `113` | `0.9974` |
| `stego` | `noise_10dB` | FAIL | `0/39` | `143` | `0.9759` |
| `stego` | `bandpass_7.5_8.5k` | FAIL | `4/39` | `12` | `0.0114` |
| `stego` | `resample_22050` | **PASS** | `39/39` | `0` | `0.9998` |
| `reference` | `gain_0.25` | FAIL | `3/39` | `19` | `0.9999` |
| `reference` | `gain_0.5` | FAIL | `4/39` | `6` | `0.9999` |
| `reference` | `gain_0.75` | **PASS** | `39/39` | `0` | `0.9999` |
| `reference` | `gain_1.25` | FAIL | `7/39` | `2` | `0.9998` |
| `reference` | `gain_1.5` | FAIL | `6/39` | `6` | `0.9989` |
| `reference` | `gain_1.75` | FAIL | `5/39` | `11` | `0.9965` |
| `reference` | `noise_30dB` | FAIL | `9/39` | `2` | `0.9996` |
| `reference` | `noise_20dB` | FAIL | `0/39` | `92` | `0.9974` |
| `reference` | `noise_10dB` | FAIL | `0/39` | `136` | `0.9757` |
| `reference` | `bandpass_7.5_8.5k` | FAIL | `4/39` | `8` | `0.0134` |
| `reference` | `resample_22050` | **PASS** | `39/39` | `0` | `0.9998` |

- **Nhận xét kỹ thuật:**
  - **Blue 3 (`1/9` biến thể PASS):** Giả thuyết được xác nhận hoàn toàn — `blur_0.3` giữ nguyên `50/50` khối vì kernel làm mờ bán kính `0.3` gần như không đổi giá trị làm tròn uint8; `brightness_0.9` vẫn giữ được `47/50` vị trí nhưng sai 3 khối do làm tròn số nguyên, còn tương phản, cắt `16 px` và nhiễu `σ >= 0.5` phá hoàn toàn (`0/50`).
  - **Sleepy Alarm (`5/22` biến thể PASS):** Phân biệt rõ 3 cơ chế hỏng: (a) **mất tương quan trừ nền** khi lọc `bandpass_7.5_8.5k` một phía (`corr` tụt từ `0.9999` xuống `0.0114`/`0.0134`), (b) **cắt ngọn phi tuyến** ở `gain >= 1.25` và sót nhạc ở `gain <= 0.5`, và (c) **nhiễu che phủ trực tiếp** ở `noise 20/10 dB` (`inv = 92..143`). Trong khi đó `resample_22050` (tần số Nyquist `11.025 kHz > 8 kHz`) vẫn bảo toàn sóng mang `8 kHz` (`39/39` PASS ở cả hai phía).

## 2026-12-02 — Bước E4: Kiểm chứng biện pháp phòng thủ (Band-stop, Low-pass & Nén lại MP3) trên Sleepy Alarm (10:20 – 12:20)

- **Giả thuyết trước khi chạy:** Lọc `band-stop 7,5–8,5 kHz` hoặc `low-pass < 7,5 kHz` trực tiếp lên tệp stego (giữ nguyên tệp reference) sẽ triệt tiêu sóng mang `8 kHz` và phá thông điệp ẩn; nén lại MP3 bằng FFmpeg ở bitrate thấp (`128`, `96`, `64 kbps`) sẽ gây suy hao lượng tử hóa MDCT và dịch trễ encoder, làm tăng tỷ lệ lỗi bit và hỏng flag thêm.
- **Script & lệnh thực thi:**
  - Tạo `scripts/run_e4_mitigation.py` (áp 2 bộ lọc Butterworth bậc 4 `sosfiltfilt` và nén lại MP3 bằng `ffmpeg 8.1.1` / `libmp3lame` ở `128k`, `96k`, `64k` chỉ lên `morning_n_breakfast.mp3`, giữ nguyên `morning_n_breakfast_original.mp3`, rồi giải mã bằng pipeline S7).
  - `.venv/repro314/bin/python scripts/run_e4_mitigation.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_e4_mitigation.py` → xuất `results/robustness/sleepy_e4_mitigation.json`.
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.692s`).
- **Bảng tổng hợp biện pháp phòng thủ (so với `baseline`, `312` bit dữ liệu / `350` symbol):**

| Biện pháp (áp lên `stego`) | Tỷ lệ lỗi bit (BER / 312 bit) | Tỷ lệ lỗi symbol (SER / 350) | Biên độ `8 kHz` TB | Nhóm lỗi (`inv`) | Khớp / 39 | Flag còn đọc được? | Chuỗi giải ra |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `baseline` (chưa xử lý) | `0.00%` (`0/312`) | `0.00%` | `0.003143` | `0` | `39/39` | **Còn (`True`)** | `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` |
| `bandstop_7.5_8.5k` | `87.18%` (`272/312`) | `81.14%` | `0.000327` | `245` | `0/39` | **Không (`False`)** | `""` (rỗng hoàn toàn) |
| `lowpass_7.5k` | `5.45%` (`17/312`) | `6.86%` | `0.001150` | `19` | `3/39` | **Không (`False`)** | `ictFs3aYuiaarm4dc0b2}` |
| `mp3_128k` | `0.00%` (`0/312`) | `0.00%` | `0.002963` | `0` | `39/39` | **Còn (`True`)** | `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}` |
| `mp3_96k` | `1.28%` (`4/312`) | `1.43%` | `0.002948` | `5` | `14/39` | **Không (`False`)** | `ictF{1_sl33py_NYuKi_alarma634dcbb2}` |
| `mp3_64k` | `5.13%` (`16/312`) | `4.57%` | `0.002896` | `20` | `4/39` | **Không (`False`)** | `ict{1_s33Yui_alarm^2a634dcbb2|` |

- **Kết luận biện pháp đáng tin cậy:**
  - **`bandstop_7.5_8.5k` là biện pháp đáng tin cậy nhất:** triệt tiêu trực tiếp sóng mang `8 kHz` (`mean_8khz_amp` giảm `89,6%` xuống `0.000327`), đẩy `BER` lên `87,18%`, xóa sạch toàn bộ chuỗi (`""`, `0/39`) trong khi vẫn giữ tương quan tín hiệu âm thanh rất cao (`corr = 0.999842`, ít ảnh hưởng chất lượng nghe ngoài dải `7,5–8,5 kHz`).
  - **`lowpass_7.5k`** làm hỏng `format_valid` (`BER = 5,45%`, `19` nhóm lỗi) nhưng vì dốc cắt bộ lọc Butterworth bậc 4 tại `7,5 kHz` còn sát `8 kHz` nên vẫn lọt `mean_8khz_amp = 0.001150` và để lộ mảnh ký tự (`ictFs3aYuiaarm4dc0b2}`).
  - **Nén lại MP3 đơn thuần không đáng tin:** ở `128 kbps` hoàn toàn **thất bại** (`BER = 0,00%`, đọc nguyên `39/39` ký tự); ở `96 kbps` (`BER = 1,28%`) và `64 kbps` (`BER = 5,13%`) tuy phá cấu trúc tự động nhưng năng lượng `8 kHz` vẫn còn `~0.0029` và nội dung flag vẫn có thể đoán gần trọn bằng mắt thường (`ictF{1_sl33py_NYuKi_alarma634dcbb2}`).

## 2026-12-02 — Bước E5: Kiểm chứng biện pháp phòng thủ thay thế `blur 0,3` trên Blue 3 & tổng hợp E3–E5 (14:10 – 14:40)

- **Giả thuyết trước khi chạy:** Trên `blue.png`, làm mờ bán kính lớn hơn (`blur 0,5`, `blur 1,0`), nén có mất mát JPEG (`quality=95`, `quality=75`) rồi lưu lại PNG, và đổi kích thước (`resize 99%` rồi quay về `512×512`) sẽ phá vỡ tổng độ lệch RGB trên từng khối chéo và triệt tiêu thông điệp ẩn (thay thế hiệu quả cho `blur 0,3` ở E3).
- **Script & lệnh thực thi:**
  - Tạo `scripts/run_e5_mitigation.py` (dùng lại `decode_blue3`, `_detect_background_color` từ `src/stegano/image.py`, đồng thời cung cấp cờ `--summary-e3-e5` đọc trực tiếp 4 tệp JSON thật của E3–E5 để in bảng tóm tắt).
  - `.venv/repro314/bin/python scripts/run_e5_mitigation.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_e5_mitigation.py` → xuất `results/robustness/blue3_e5_mitigation.json`.
  - `.venv/repro314/bin/python scripts/run_e5_mitigation.py --summary-e3-e5` → in bảng tổng hợp E3–E5.
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.726s`).
- **Bảng kết quả E5 trên `data/blue3/blue.png` (so với `baseline`):**

| Biện pháp | Giải mã (`format_valid`) | Số vị trí đúng / 50 | Flag còn đọc được? | Đánh giá thay thế `blur 0,3` |
| --- | --- | ---: | --- | --- |
| `baseline` (gốc) | PASS | `50/50` | Có (`True`) | Đối chứng gốc |
| `blur_0.5` | **PASS** | `50/50` | **Có (`True`)** | **Không thay thế được** (bán kính `0,5` vẫn giữ nguyên làm tròn uint8) |
| `blur_1.0` | FAIL | `0/50` | **Không (`False`)** | **Thay thế tốt** (xóa hoàn toàn `0/50`) |
| `jpeg_q95_png` | FAIL | `0/50` | **Không (`False`)** | **Thay thế tốt nhất** (xóa `0/50`, giữ chất lượng ảnh cao) |
| `jpeg_q75_png` | FAIL | `0/50` | **Không (`False`)** | **Thay thế tốt** (xóa hoàn toàn `0/50`) |
| `resize_99pct_back` | FAIL | `20/50` | **Không (`False`)** | Chặn được giải tự động nhưng còn sót `20/50` khối, kém tin cậy hơn `jpeg_q95_png` / `blur_1.0` |

- **Kết luận:** Giả thuyết đúng một phần — `blur_0.5` **vẫn không phá được** (`50/50` PASS, tương tự `blur_0.3` ở E3). Các biện pháp thay thế đáng tin cậy cho `blur 0,3` là **`jpeg_q95_png`**, **`jpeg_q75_png`** và **`blur_1.0`** (đều đưa về `0/50` vị trí đúng); trong đó `jpeg_q95_png` tối ưu nhất về chất lượng hình ảnh.
- **Bằng chứng ảnh terminal (Ảnh #14):** `evidence/terminal/2026-12-02-common-e3-e5-summary.png`.

## 2026-12-02 — Bước E6: Bộ phát hiện ẩn tin (Steganalysis) tách biệt tập huấn luyện & tập kiểm tra độc lập (15:00 – 17:25)

- **Giả thuyết trước khi chạy:** Bộ phát hiện (detector) dùng đặc trưng cục bộ — cụ thể là tỷ số đỉnh phổ tại `8 kHz` trên nền phổ lân cận trong cửa sổ `20 ms` — sẽ phát hiện được các clip audio mang sóng mang `8 kHz` yếu mà ngưỡng tỷ lệ công suất toàn tệp (`7,9–8,1 kHz` toàn file, vốn bỏ sót `0/5` mẫu ở bản cũ) không phát hiện được; đồng thời với ảnh, kết hợp tỷ lệ màu chủ đạo (`dominant_color_ratio`) và độ lệch chuẩn kênh (`max_channel_std`) sẽ tách rõ ảnh Blue 3 khỏi cả ảnh tự nhiên lẫn ảnh đơn sắc sạch.
- **Đặt & khóa ngưỡng trên tập huấn luyện (giờ khóa ngưỡng: `2026-12-02 16:42:00`, chưa chạm tập kiểm tra độc lập):**
  - Tập huấn luyện ảnh (`6` âm tính thật gồm `3` ảnh đơn sắc + `3` ảnh phong cảnh; `6` dương tính gồm `blue.png` + `5` ảnh nhúng thông điệp khác nhau): âm tính có `dominant_color_ratio ∈ [0.006981, 1.0]`, `max_channel_std ∈ [0.0, 77.797179]`; dương tính có `dominant_color_ratio ∈ [0.987686, 0.992229]`, `max_channel_std ∈ [0.055511, 0.094254]`.
  - Tập huấn luyện audio (`6` âm tính thật gồm `morning_n_breakfast_original.mp3` + `5` nhạc chuông macOS; `6` dương tính gồm `morning_n_breakfast.mp3` + `5` clip nhúng thông điệp khác nhau): tỷ lệ công suất toàn file `global_band_ratio` của mẫu dương chỉ nằm trong `[0.000245, 0.002338]` (đều dưới ngưỡng cũ `0.01`), trong khi đặc trưng cục bộ `local_peak_to_bg_p90` của âm tính nằm trong `[3.372, 12.357]` còn dương tính nằm trong `[4248.912, 13363278.23]`.
  - **Ngưỡng khóa trước kiểm thử (`2026-12-02 16:42:00`):** Ảnh `dominant_color_ratio >= 0.90` và `0.01 < max_channel_std <= 3.0`; Audio mới `local_peak_to_bg_p90 >= 50.0` (so sánh với bản cũ `global_band_ratio >= 0.01`).
- **Mã nguồn & lệnh thực thi:**
  - Tạo `src/steganalysis.py` và `scripts/run_steganalysis_benchmark.py` (tách rạch ròi `--calibrate-train` và `--eval-test`, mẫu dương nhúng thông điệp riêng biệt trên các tệp nền hoàn toàn tách rời tập huấn luyện).
  - `.venv/repro314/bin/python scripts/run_steganalysis_benchmark.py --self-check` → `self-check PASS`.
  - `.venv/repro314/bin/python scripts/run_steganalysis_benchmark.py --eval-test --local-thr=50.0 "--locked-at=2026-12-02 16:42:00"` → xuất `results/steganalysis/benchmark.json`.
  - `PYTHONPATH=src .venv/repro314/bin/python -m unittest discover -s tests -v` → `9/9` test đạt `OK` (`Ran 9 tests in 1.787s`).
- **Kết quả đánh giá trên tập kiểm tra độc lập (không chỉnh lại ngưỡng sau khi chạy test):**

| Bộ phát hiện | Cỡ mẫu kiểm tra (`pos + neg`) | TP | FP | TN | FN | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ảnh (`dominant_color_ratio` + `max_channel_std`) | `22` (`10` pos + `12` neg thật) | `10` | `0` | `12` | `0` | `1.0000` | `1.0000` | `1.0000` |
| Audio bản cũ (ngưỡng toàn file `>= 1%` ở `7,9–8,1 kHz`) | `22` (`10` pos + `12` neg thật) | `0` | `1` | `11` | `10` | `0.0000` | `0.0000` | `0.0000` |
| Audio bản mới (đỉnh/nền cục bộ `20 ms` quanh `8 kHz`, `p90 >= 50`) | `22` (`10` pos + `12` neg thật) | `10` | `1` | `11` | `0` | `0.9091` | `1.0000` | `0.9524` |

- **Phân tích & so sánh với bản cũ:**
  - So với bản cũ dùng ngưỡng toàn file (bỏ sót `0/5` trước đây và tiếp tục bỏ sót `0/10`, `Recall = 0.0000` trên tập kiểm tra độc lập do năng lượng `8 kHz` toàn file của mẫu dương rất nhỏ), bộ phát hiện cục bộ cửa sổ `20 ms` nâng **Recall từ `0.0000` lên `1.0000` (`10/10`)** và **F1 từ `0.0000` lên `0.9524`**.
  - Ca báo động giả duy nhất (`FP = 1/12`) rơi vào clip âm tính thật `Chimes.m4r` (tiếng chuông gió kim loại có hòa âm tự nhiên hẹp đúng quanh `8 kHz`, `global_band_ratio = 6.05%`, `local_peak_to_bg_p90 = 234.096`), phản ánh trung thực giới hạn tự nhiên của bộ phát hiện phổ đơn tần khi gặp nhạc cụ kim loại tần số cao.
  - Bộ phát hiện ảnh đạt `Precision = 1.0000`, `Recall = 1.0000`, `F1 = 1.0000` trên `22` ảnh độc lập (loại sạch cả `4` ảnh đơn sắc cứng có `std = 0` lẫn `8` ảnh phong cảnh/đồ họa thật).

## 2026-12-02 — Report (phần 1): Dựng khung `report/REPORT.md` & hoàn thiện Mục 5–8, chốt Mốc 3 (18:45 – 20:30)

- **Nội dung đã hoàn thiện trong `report/REPORT.md`:**
  - Dựng đủ khung 12 mục chuẩn báo cáo (`UET.CN3124`, MSSV `24021404`, hạn nộp `13/12/2026`), để trống có đánh dấu cho Mục 1–4, Mục 9–10 và Phụ lục sẽ điền ở Report phần 2.
  - **Mục 5 (Quy trình thực hiện):** mô tả trình tự thủ công trước — script sau qua các giai đoạn A, B (B1–B6) và S (S1–S8, Clean Repro 1), chỉ dẫn chiếu số liệu về Mục 6.
  - **Mục 6 (Kết quả thực nghiệm — nguồn số liệu duy nhất):** tổng hợp đầy đủ số liệu thật của Blue 3, Sleepy Alarm, Clean Repro 1 và trọn bộ 6 thí nghiệm mở rộng E1–E6 (mỗi số liệu chỉ định nghĩa 1 lần duy nhất tại đây), kèm nhúng 2 biểu đồ SVG thật `figures/sleepy_s5_psd_before_after.svg` và `figures/sleepy_s7_ask_histogram.svg`.
  - **Mục 7 (Phân tích kỹ thuật & Phòng thủ):** trả lời đủ 7 câu hỏi bắt buộc cho cả Blue 3 và Sleepy Alarm (gồm giải thích vùng prefix 2 symbol, dung lượng ước tính và biện pháp giảm thiểu đã kiểm chứng ở E3–E6).
  - **Mục 8 (Phần mở rộng & So sánh nguồn ngoài):** tổng hợp ý nghĩa khoa học của E1–E6 và lập bảng so sánh chuẩn hóa với README Blue 3 `[1]`, record Sleepy Alarm `[2]` và writeup Cook1e `[10]`.
  - Dựng sẵn các mục trích dẫn `[1]`, `[2]`, `[10]` ở Mục 11 để không có trích dẫn mồ côi.
- **Trạng thái:** Chốt **Mốc 3** — toàn bộ thí nghiệm E1–E6 đã có số liệu chạy thật và đã được đưa đầy đủ vào nháp báo cáo `report/REPORT.md` (0 broken image links, 0 dấu vết rác).

## 2026-12-03 — Report (phần 2): Hoàn thiện 12 mục `report/REPORT.md`, chuẩn hóa 18 ảnh & xuất PDF (06:00 – 08:15)

- **Chuẩn hóa tệp bằng chứng (`evidence/`):**
  - Đổi tên `5` ảnh chụp terminal từ tên mặc định macOS (`Screenshot ...`) về đúng chuẩn quy ước (`2026-12-01-sleepy-s8-ask-params.png`, `2026-12-01-common-clean1-unittest.png`, `2026-12-02-sleepy-e1-noref.png`, `2026-12-02-sleepy-e2-gain-ls.png`, `2026-12-02-common-e3-e5-summary.png`) và thay thế `2026-12-01-sleepy-s7-ask-histogram.png` bằng bản chụp sạch mới; tổng cộng đủ `18` ảnh chứng cứ (`4` manual + `14` terminal).
- **Hoàn thiện `report/REPORT.md` đủ 12 mục:**
  - Hoàn thiện Trang bìa (`UET.CN3124`, MSSV `24021404`, hạn nộp `13/12/2026`), Mục 1 (Tóm tắt), Mục 2 (biện minh chọn đề tài kèm bảng phương án đã loại & bảng giờ làm thực tế `32,00` giờ), Mục 3 (Kiến thức nền PNG/ASK-IQ/MP3), Mục 4 (môi trường & SHA-256 3 tệp gốc), giữ nguyên Mục 5–8 đã chốt, viết mới Mục 9 (đánh giá, bài học & `4` hạn chế có số liệu cụ thể), Mục 10 (Kết luận), Mục 11 (`10` tài liệu tham khảo chuẩn IEEE `[1]`–`[10]`) và Phụ lục danh mục `18` ảnh bằng chứng.
- **Xuất PDF & kiểm toán hồi quy:**
  - Xuất `report/24021404_UETCN3124_CTF_Report.pdf` bằng `pandoc 3.13` + Headless Google Chrome (`A4`, `788.852` bytes, `13` trang): Trang bìa (`Trang 1`), nội dung chính Mục 1–10 (`Trang 2–11` = `10` trang, đạt chuẩn `<= 15` trang), Tài liệu tham khảo & Phụ lục (`Trang 12–13`).
  - Kiểm tra tự động: `20/20` liên kết nội bộ hợp lệ (`0` broken links), `18` ảnh bằng chứng tồn tại trên đĩa, `0` từ khóa rác, `unittest` `9/9` PASS (`1.655s`).

## 2026-12-03 — Chạy sạch lần 2 (Clean Repro 2) trong môi trường mới `/tmp/steg-clean-2` (13:00 – 14:20)

- **Mục đích:** Xác nhận toàn bộ pipeline (từ kiểm chứng hash dữ liệu gốc, unit test, 2 decoder đến đầy đủ các script E1–E6 và dựng biểu đồ) tái hiện chính xác 100% trên một venv hoàn toàn mới ngoài thư mục dự án, đối chiếu với `results/clean-repro-1/` và số liệu đã đưa vào `report/REPORT.md`.
- **Khởi tạo & cài đặt (`results/clean-repro-2/01-env.log`):**
  - Tạo venv `/tmp/steg-clean-2` bằng `/opt/homebrew/opt/python@3.14/bin/python3.14 -m venv /tmp/steg-clean-2`, cập nhật `pip` (`26.3`) và cài từ `requirements-lock.txt` → đủ 7 gói khóa phiên bản (`cffi==2.1.1`, `numpy==2.5.5`, `pillow==13.0.0`, `pycparser==3.12`, `scipy==1.18.1`, `soundfile==0.14.0`, `typing_extensions==4.16.0`), `pip check` trả về `No broken requirements found.` (`Python 3.14.10`).
- **Kết quả chạy lại toàn bộ pipeline & đối chiếu (`results/clean-repro-2/02..13`):**
  - `scripts/verify_artifacts.py` (`02-verify-artifacts.log`): `3/3 artifacts verified` (exit `0`), `diff -u` với `clean-repro-1` cho `0` khác biệt.
  - `python -m unittest discover -s tests -v` (`03-unittest.log`): `9/9` test đạt `OK` (`Ran 9 tests in 1.683s`).
  - Decoder `blue3` (`04-blue3-decode.json`) & `sleepy-alarm` có/không `--reference` (`05-sleepy-decode.json`, `06-sleepy-ref-free.json` exit `2`): `0` khác biệt (`diff -u`) so với `results/clean-repro-1/`.
  - `scripts/measure_ask_params.py` (`07-ask-params.json`), `inspect_discovery_signals.py` (`08-discovery-signals.log`), `run_e1_ref_free.py` & `run_e2_gain_ls.py` (`09-e1-e2.log`), `run_extended_robustness.py` / `run_e4_mitigation.py` / `run_e5_mitigation.py` (`10-robustness-e3-e5.log`), và `render_report_figures.py` (`12-render-figures.log`): tất cả `--self-check` đạt `PASS`, `diff -u` với `results/` trước khi chạy cho `0` khác biệt.
  - `scripts/run_steganalysis_benchmark.py --eval-test --local-thr=50.0 --locked-at="2026-12-02 16:42:00"` (`11-steganalysis-e6.log`): `self-check PASS`; kiểm tra JSON trong `13-diff-summary.log` xác nhận toàn bộ `locked_thresholds`, `independent_test_metrics` (`image F1=1.0`, `audio_local_20ms F1=0.9524`, `audio_old_global F1=0.0`) và `audio_test_details` trùng khớp 100% (chỉ cập nhật `evaluated_at` sang `2026-12-03 14:08:40`).
- **Dọn dẹp & bằng chứng:**
  - Đã xóa sạch venv tạm (`rm -rf /tmp/steg-clean-2`, `CLEANUP_OK`).
  - Bằng chứng ảnh terminal (Ảnh #16): `evidence/terminal/2026-12-04-common-clean2-repro.png` (chờ người dùng tự chụp theo lệnh hiển thị tóm tắt `results/clean-repro-2/`).
