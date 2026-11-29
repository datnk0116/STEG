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

## 2026-11-29 — Bước B3: Thống kê pixel & màu sắc trên `blue.png` (20:45 – 21:45)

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
