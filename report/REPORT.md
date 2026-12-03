<div class="cover">

<p class="school">ĐẠI HỌC QUỐC GIA HÀ NỘI — TRƯỜNG ĐẠI HỌC CÔNG NGHỆ (UET)</p>
<p class="course">HỌC PHẦN: UET.CN3124 — AN TOÀN VÀ AN NINH MẠNG</p>

<h1 class="cover-title">BÁO CÁO ĐỒ ÁN MÔN HỌC</h1>
<p class="cover-subtitle">Phân tích, giải mã, đánh giá độ bền và phòng thủ ẩn tin đa phương tiện qua hai thử thách CTF <em>Blue 3</em> (PNG) và <em>Sleepy Alarm</em> (MP3)</p>

<table class="cover-meta">
  <tr><th>Chủ đề CTF</th><td>Forensics / Steganography (Image &amp; Audio)</td></tr>
  <tr><th>Sinh viên thực hiện</th><td>Nguyễn Khánh Đạt</td></tr>
  <tr><th>Mã số sinh viên</th><td>24021404</td></tr>
  <tr><th>Ngày hoàn thiện</th><td>03/12/2026</td></tr>
  <tr><th>Hạn nộp báo cáo</th><td>13/12/2026</td></tr>
</table>

</div>

## 1. Tóm tắt (Abstract)

Đồ án thực hiện nghiên cứu toàn diện hai bài toán ẩn tin (steganography) đa phương tiện thuộc mảng CTF Forensics: **Blue 3** (ảnh PNG mã hóa theo tổng độ lệch RGB trên đường chéo chính) `[1]` và **Sleepy Alarm** (âm thanh MP3 điều chế biên độ ASK 3 mức trên sóng mang `8 kHz` kênh trái) `[2]`. Quy trình được triển khai theo đúng nguyên tắc khảo sát thủ công trước khi tự động hóa bằng Python, đi kèm bộ kiểm thử đơn vị và chạy tái hiện sạch trên môi trường ảo độc lập. Kết quả giải mã thu được chính xác cả hai flag mục tiêu (`50/50` ký tự cho Blue 3 và `39/39` ký tự cho Sleepy Alarm) với sai lệch tái hiện bằng `0`. Trên nền bộ giải lõi, đồ án tiến hành 6 thí nghiệm mở rộng (`E1–E6`) nhằm trả lời các bài toán thực chiến và phòng thủ: giải mã không cần tệp gốc qua trừ kênh `L - R` (`E1`), khớp hệ số khuếch đại bằng bình phương tối thiểu và lý giải định lượng méo cắt ngọn cũng như vùng tiền tố 2 symbol (`E2`), ma trận độ bền 9 biến thể ảnh và 23 thử nghiệm âm thanh (`E3`), kiểm chứng biện pháp làm sạch tín hiệu cho âm thanh (`E4`) và hình ảnh (`E5`), và xây dựng bộ phát hiện ẩn tin tách biệt chặt tập huấn luyện và tập kiểm tra độc lập (`E6`). Các kết quả thực nghiệm cho thấy `bandstop 7,5–8,5 kHz` (`BER = 87,18%`) và `jpeg_q95_png` (`0/50` vị trí khớp) là hai biện pháp phòng thủ đáng tin cậy nhất, trong khi detector cục bộ cửa sổ `20 ms` khắc phục hoàn toàn điểm mù `0%` Recall của phương pháp ngưỡng toàn tệp.

---

## 2. Giới thiệu, biện minh chọn đề tài & Kế hoạch thực hiện

### 2.1. Mục tiêu và lý do chọn cặp bài toán
Ẩn tin đa phương tiện cho phép che giấu thông điệp trong các tệp tưởng chừng vô hại mà không phá vỡ định dạng tệp hay gây chú ý trực quan. Đồ án lựa chọn cặp thử thách **Blue 3** (BYU-CSA) và **Sleepy Alarm** (ImaginaryCTF 2024) vì hai bài bổ trợ trực tiếp về miền biểu diễn: Blue 3 đại diện cho miền **không gian không mất mát** (PNG/RGB), còn Sleepy Alarm đại diện cho miền **tần số có nén mất mát** (MP3/ASK 8 kHz), cho phép so sánh sâu về cơ chế che giấu, độ mong manh trước biến đổi tín hiệu và chiến lược phòng thủ thực tế.

| Phương án đã xem xét | Lý do loại bỏ |
| --- | --- |
| Bài ảnh LSB tuần tự cơ bản (`zsteg`/`steghide`) | Công cụ tự động giải ngay trong một lệnh, thiếu chiều sâu phân tích cấu trúc toán học và kiểm chứng thủ công. |
| Bài ghép tệp nối đuôi (`binwalk`/`foremost`) | Thuộc nhóm phân tích định dạng tệp (file carving), không liên quan đến xử lý tín hiệu hay biến đổi ảnh/âm thanh. |
| Bài âm thanh vẽ chữ trực tiếp trên spectrogram | Chỉ cần đọc mắt trên GUI, khó định lượng tỷ lệ lỗi bit (BER), độ bền biên độ và bài toán phát hiện tự động. |

### 2.2. Kế hoạch thực hiện và giờ làm thực tế
Tổng thời lượng thực hiện ghi nhận trung thực trong `LOGBOOK.md` là **`35,33` giờ** (vượt mức tối thiểu `30` giờ), phân bổ liên tục theo trục thời gian tăng dần:

| Ngày | Hạng mục chính đã hoàn thành | Thời lượng thực tế |
| --- | --- | ---: |
| `29/11/2026` | Khởi tạo môi trường sạch (A1), kiểm chứng SHA-256 (A2), đọc nguồn `[1]`, `[2]` (A3), khảo sát Aperi'Solve & thống kê pixel Blue 3 (B2–B3) | `5,50` giờ |
| `30/11/2026` | Tính tay khối 0–1 (B4), viết decoder & test Blue 3 (B5–B6, chốt Mốc 1); khảo sát CLI, Spectrogram & Periodogram Sleepy Alarm (S1–S3) | `6,50` giờ |
| `01/12/2026` | Căn chỉnh tương quan, trừ nền & kiểm tra prefix (S4–S5); chiếu I/Q, phân cụm 3 mức ASK, vẽ histogram & đóng gói decoder (S6–S7); đo lại tham số ASK (S8); Chạy sạch lần 1 (Mốc 2) | `8,83` giờ |
| `02/12/2026` | Thực thi trọn bộ 6 thí nghiệm mở rộng (E1–E6); dựng khung `report/REPORT.md` và viết Mục 5–8 (chốt Mốc 3) | `10,92` giờ |
| `03/12/2026` | Hoàn thiện toàn bộ 12 mục báo cáo, rà soát bằng chứng, xuất PDF bằng Pandoc + Headless Chrome và thực hiện Chạy sạch lần 2 (`Clean Repro 2`) | `3,58` giờ |
| **Tổng cộng** | **Toàn bộ chuỗi A → B → S → E1–E6 → Clean Repro 1–2 → Báo cáo PDF** | **`35,33` giờ** |

---

## 3. Kiến thức nền

### 3.1. Định dạng PNG và mã hóa sai khác RGB trên lưới đường chéo
PNG (Portable Network Graphics) `[3]` sử dụng nén không mất mát DEFLATE trên từng dòng quét (scanline), do đó mọi giá trị nguyên `8-bit` của ba kênh `(R, G, B)` được bảo toàn tuyệt đối sau giải nén. Với một ảnh vuông kích thước `W × W` nền đồng nhất `B = (R_bg, G_bg, B_bg)` chia thành lưới `n × n` gồm các khối kích thước `b = floor(W / n)`, mỗi khối trên đường chéo chính `i ∈ [0, n - 1]` mã hóa một mã ASCII bằng tổng độ lệch tuyệt đối `S_i = sum(|R - R_bg| + |G - G_bg| + |B - B_bg|)`. Cách giấu này phân tán mức cộng `+1` vào nhiều pixel ngẫu nhiên trong khối nên tránh được các bộ dò LSB đơn giản trên từng mặt phẳng bit.

### 3.2. Điều chế ASK 3 mức, chiếu trực giao I/Q và phân cụm `k-means 1D`
Khóa dịch biên độ (Amplitude Shift Keying — ASK) `[5]` mã hóa ký hiệu bằng cách thay đổi biên độ `A_k` của sóng mang hình sin `cos(2π f_c t + φ)` trong từng khung thời gian `T_s = 1 / R_b`. Để đo `A_k` mà không cần biết pha `φ`, bộ giải chiếu đoạn tín hiệu `x[n]` dài `N` mẫu lên hai thành phần trực giao `I = (1/N) sum(x[n] cos(2π f_c t_n))` và `Q = (1/N) sum(x[n] sin(2π f_c t_n))`, cho ra ước lượng biên độ bất biến pha `A_hat = 2 * sqrt(I^2 + Q^2)`. Tập giá trị `{A_hat}` của các ký hiệu sau đó được gom nhóm tự động bằng thuật toán `k-means 1D` `[6]` với `k = 3`, sắp xếp tăng dần thành ba mức `separator`, `bit 0` và `bit 1`.

### 3.3. Nén MP3/MDCT, che lấp tâm thính học và độ trễ encoder
MP3 (MPEG-1 Audio Layer III) `[4]` biến đổi tín hiệu sang miền tần số qua ngân hàng lọc và phép biến đổi MDCT, sau đó lượng tử hóa các băng tần theo mô hình che lấp tâm thính học: thành phần yếu ở tần số cao (`8 kHz`) gần như không nghe thấy khi tồn tại giai điệu mạnh ở tần số trung (`~1,6 kHz`), nhưng vẫn có thể sống sót nếu bitrate đủ cao. Mặt khác, mỗi bộ mã hóa LAME chèn một lượng đệm đầu (encoder delay) khác nhau, khiến bản stego và bản gốc bị lệch mẫu thời gian và bắt buộc phải căn chỉnh bằng tương quan chéo (cross-correlation) trước khi trừ nền.

---

## 4. Môi trường thực nghiệm, công cụ & dữ liệu gốc

### 4.1. Công cụ và phiên bản khóa môi trường
Toàn bộ thí nghiệm được thực thi trên macOS (`arm64`) trong môi trường ảo Python tách biệt `.venv/repro314` cài đặt từ `requirements-lock.txt` (`pip check` xác nhận `No broken requirements found.`):

| Thành phần | Phiên bản / Vai trò |
| --- | --- |
| Python | `3.14.10` (`/opt/homebrew/opt/python@3.14/bin/python3.14`) |
| `numpy` / `scipy` | `2.5.5` / `1.18.1` — xử lý mảng, tương quan chéo FFT, periodogram, bộ lọc SOS, nội suy `[7]`, `[8]` |
| `pillow` / `soundfile` | `13.0.0` / `0.14.0` — đọc/ghi ảnh PNG/JPEG và giải mã âm thanh MP3/WAV `[9]` |
| `cffi` / `pycparser` / `typing_extensions` | `2.1.1` / `3.12` / `4.16.0` — phụ thuộc khóa của `soundfile` |
| `ffmpeg` / `pandoc` / Google Chrome | `8.1.1` / `3.13` / Headless Chrome — tái mã hóa MP3 (E4, E6) và xuất PDF báo cáo `[9]` |
| Công cụ GUI khảo sát thủ công | Aperi'Solve (bit-plane PNG), Audacity / Wavacity (spectrogram `0–12 kHz`) |

Lệnh cài đặt tái hiện môi trường sạch:
```bash
python3.14 -m venv /tmp/steg-clean-1
/tmp/steg-clean-1/bin/pip install -r requirements-lock.txt
/tmp/steg-clean-1/bin/python scripts/verify_artifacts.py
PYTHONPATH=src /tmp/steg-clean-1/bin/python -m unittest discover -s tests -v
```

### 4.2. Kiểm chứng tính toàn vẹn dữ liệu gốc (`results/artifact_manifest.json`)

| Tệp dữ liệu trong `data/` | Kích thước (bytes) | Mã băm SHA-256 | Trạng thái |
| --- | ---: | --- | --- |
| `data/blue3/blue.png` | `9.406` | `009dab85bf6ccc5b42b8efa5f959ab6efa0c556b37eb6b4a77a21ec3356b721e` | PASS |
| `data/sleepy_alarm/morning_n_breakfast.mp3` | `179.283` | `bd181876c2d28152b9c3982fd88945d4e681fd93d49477622ea5841a3ff25ae2` | PASS |
| `data/sleepy_alarm/morning_n_breakfast_original.mp3` | `160.495` | `d0c283834955e54d68b0bba723ccd194142a428d2de74722e5f1dff3ccbd94ad` | PASS |

---

## 5. Quy trình thực hiện

Quy trình giải quyết hai thử thách tuân thủ nguyên tắc **khảo sát thủ công trước, tự động hóa bằng script sau** và kiểm chứng độc lập trên môi trường sạch. Mọi thông số định lượng chi tiết được tổng hợp tập trung tại **Mục 6**; mục này mô tả logic thao tác từng giai đoạn.

### 5.1. Chuẩn bị và kiểm chứng toàn vẹn (Giai đoạn A)
1. Khởi tạo cấu trúc mã nguồn (`src/stegano/`, `scripts/`, `tests/`, `results/`, `evidence/`, `report/`) và môi trường ảo Python khóa phiên bản (`requirements-lock.txt`).
2. Tính kích thước và băm SHA-256 cho ba tệp đầu vào trong `data/` qua `scripts/verify_artifacts.py` đối chiếu với `results/artifact_manifest.json`.
3. Đọc mô tả chính thức từ kho lưu trữ `[1]` và `[2]` để xác định định dạng flag và lưu ý đặc biệt rằng bản nhạc gốc `morning_n_breakfast_original.mp3` chỉ có trong kho lưu trữ sau cuộc thi, không phát hành trong gói thi.

### 5.2. Challenge 1 — Blue 3 (Giai đoạn B: Thủ công B2–B4 → Tự động B5–B6)
1. **Khảo sát GUI trên Aperi'Solve (B2):** Tải `blue.png` lên Aperi'Solve để kiểm tra cấu trúc chunk PNG và quan sát các mặt phẳng bit (bit-plane). Kết quả loại trừ hướng giấu tệp đính kèm/LSB tuyến tính nhưng làm lộ rõ một dải bất thường hẹp chạy dọc đường chéo chính.
2. **Thống kê pixel & kiểm chứng tay (B3–B4):** Thống kê bảng màu xác nhận ảnh có nền xanh đồng nhất chiếm ưu thế tuyệt đối và toàn bộ pixel lệch nền tập trung trong dải hẹp quanh đường chéo. Từ độ rộng dải lệch và mô tả chia lưới `n × n`, kiểm tra tính tay tổng độ lệch tuyệt đối trên ba kênh RGB cho hai khối đầu tiên của lưới `n = 50` và xác nhận thu được đúng hai ký tự mở đầu `'by'` của định dạng `byuctf{...}`.
3. **Tự động hóa & kiểm thử (B5–B6):** Đóng gói decoder `src/stegano/image.py` tự dò màu nền theo mode pixel, quét `n = 2..512` đến khi khớp biểu thức chính quy `byuctf{[0-9a-zA-Z_]*}`; bổ sung kiểm thử đơn vị và kiểm thử CLI trong `tests/test_image.py`, `tests/test_exact_match.py`, đồng thời đối chiếu với `[1]`.

### 5.3. Challenge 2 — Sleepy Alarm (Giai đoạn S: Thủ công S1–S5 → Tự động S6–S8)
1. **Khảo sát CLI & Spectrogram GUI (S1–S2):** Đối chiếu thông số `file`/`ffprobe`/`soundfile` giữa bản stego và bản gốc cho thấy hai tệp lệch số mẫu do khác phiên bản encoder LAME. Quan sát spectrogram `0–12 kHz` trên Wavacity/Audacity phát hiện một vạch sóng mang hẹp quanh `8 kHz` xuất hiện duy nhất trên kênh trái trong `7,0 s` đầu của tệp stego.
2. **Phân tích phổ, căn chỉnh & trừ nền (S3–S5):** Tính mật độ phổ công suất (periodogram) qua `scripts/inspect_discovery_signals.py`, căn chỉnh hai tệp bằng tương quan chéo (cross-correlation) kênh trái, trừ bản gốc để thu tín hiệu dư và kiểm tra riêng đoạn tiền tố (prefix) nằm trước điểm bắt đầu căn chỉnh.
3. **Giải điều chế I/Q, phân cụm ASK & đóng gói (S6–S7):** Chiếu từng khung `20 ms` lên cặp trực giao `cos`/`sin` tại `8 kHz` để thu biên độ bất biến pha, vẽ histogram 350 biên độ qua `scripts/render_report_figures.py` và phân cụm `k-means 1D` (`k = 3`) thành ba mức `separator` / `bit 0` / `bit 1`. Đóng gói `src/stegano/audio.py` hỗ trợ cả chế độ có `--reference` lẫn đối chứng âm tính không `--reference`, kèm kiểm thử hồi quy vùng prefix (`tests/test_audio.py`).
4. **Đo kiểm lại tham số & chạy sạch 2 lần (S8 & Clean Repro 1–2):** Viết `scripts/measure_ask_params.py` đo độc lập tần số sóng mang, tốc độ symbol và thời điểm sóng mang tắt trực tiếp từ tín hiệu dư (không nạp cứng `8000 Hz`/`50 baud`/`7,0 s`), đối chiếu với `[2]`, sau đó tái hiện toàn bộ quy trình trong hai môi trường ảo độc lập `/tmp/steg-clean-1` và `/tmp/steg-clean-2` để xác nhận sai lệch bằng `0`.

---

## 6. Kết quả thực nghiệm

Mục này là **nguồn số liệu duy nhất** của toàn bộ báo cáo; các Mục 7, 8 và 9 chỉ dẫn chiếu lại số liệu đã định nghĩa tại đây.

### 6.1. Kết quả giải mã Challenge 1 — Blue 3
- **Cấu trúc tệp & thống kê pixel (B2–B3):** `data/blue3/blue.png` là ảnh PNG `512×512`, `8-bit RGB`, gồm đúng 3 chunk chuẩn (`IHDR`, `IDAT` `9.349` bytes, `IEND` ghi nhận từ kết quả Aperi'Solve ở B2). Ảnh có `49` màu duy nhất; màu nền `(64, 77, 205)` chiếm `258.916/262.144` pixel (`98,77%`); `3.228` pixel còn lại nằm trọn trong dải `|x - y| <= 9`.
- **Kiểm chứng tính tay (B4):** Với lưới `n = 50` (khối `10×10`), khối 0 có `58/100` pixel lệch nền với tổng sai khác kênh `(30, 37, 31) → 98 ('b')`; khối 1 có `68/100` pixel lệch nền với `(33, 50, 38) → 121 ('y')`.
- **Kết quả tự động hóa (B5–B6):** `python -m stegano blue3 data/blue3/blue.png` trả về `grid_n = 50`, `block_size = 10`, `format_valid = true`, `exit_code = 0`, flag 50 ký tự **`byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}`** (khớp `50/50` với nguồn chính thức `[1]`). Thời gian chạy tự động `< 0,4 s` so với ~`3` giờ khảo sát và tính tay thủ công.

### 6.2. Kết quả giải mã Challenge 2 — Sleepy Alarm
- **So sánh hai tệp MP3 (S1):** Cả hai tệp đều có tần số lấy mẫu `44.100 Hz`, `2` kênh stereo; `morning_n_breakfast.mp3` (stego) dài `441.840` mẫu (`10,019 s`, `LAME3.101`) còn `morning_n_breakfast_original.mp3` (gốc) dài `438.912` mẫu (`9,953 s`, `LAME3.97`), chênh nhau `2.928` mẫu (`~66,4 ms`).
- **Căn chỉnh, trừ nền & so sánh phổ (S3–S5):** Tương quan chéo xác định độ lệch `lag = 1.729` mẫu (`39,206 ms`) trên `438.912` mẫu chồng lấp, với `corr_mono = 0,999873` (`corr_left = 0,999803`, `corr_right = 0,999897`); RMS kênh trái giảm `98,01%` (từ `0,155332` xuống `0,003085`). Trên `7,0 s` đầu kênh trái, công suất băng `7,9–8,1 kHz` tăng từ `0,0257%` (đỉnh chính `1.598,71 Hz`) lên `52,4007%` ở đoạn đã căn chỉnh (`53,1176%` nếu tính đủ đoạn đầu gồm prefix) với đỉnh tập trung đúng tại `8.000,00 Hz` (Hình 1).

![So sánh phổ công suất trước và sau khi trừ bản gốc](figures/sleepy_s5_psd_before_after.svg)
*Hình 1: Mật độ phổ công suất kênh trái (`0–12 kHz`, `7,0 s` đầu) trước và sau khi căn chỉnh, trừ nền.*

- **Phân cụm 3 mức ASK & giải mã (S6–S7):** Nếu bỏ đoạn tiền tố `0..1728` mẫu (`348` symbol), bộ giải mất 2 symbol đầu của ký tự `'i'` và chỉ thu được `38` ký tự lỗi (`ctf{...}`, `1` nhóm lỗi). Khi giữ nguyên prefix (`350` symbol), `k-means 1D` tách hoàn toàn 3 cụm không chồng lấn (Hình 2):
  - `separator`: `38` mẫu, tâm `0,000103`, khoảng `[0,000005 .. 0,000292]`
  - `bit_0`: `153` mẫu, tâm `0,001997`, khoảng `[0,001744 .. 0,002277]`
  - `bit_1`: `159` mẫu, tâm `0,004973`, khoảng `[0,004456 .. 0,005246]`
  - Hai ngưỡng trung điểm tại `0,001050` và `0,003485`; khoảng trống an toàn giữa các cụm đạt `0,001452` và `0,002179`.
  - **Đối chiếu nguồn phát `src/createsignal.m` & `readme.md` `[2]`:** Mã nguồn sinh đề quy ước `fcarrier = 8e3` (`8 kHz`), `882` mẫu/symbol (`0,02 s` / `50 baud`), truyền trong `7 s` (`350` symbol) vào kênh 1 (kênh trái) với ba mức biên độ `0` (dấu cách giữa các byte), `2e-3` (`bit 0`) và `5e-3` (`bit 1`) — khớp sát với ba tâm cụm đo thực tế (`0,000103` / `0,001997` / `0,004973`).

![Histogram 350 biên độ ASK 8 kHz phân thành 3 cụm](figures/sleepy_s7_ask_histogram.svg)
*Hình 2: Phân bố 350 biên độ chiếu I/Q tại `8 kHz` tách thành 3 cụm ASK độc lập.*

- **Kết quả decoder & đối chứng (S7–S8 & Clean Repro 1–2):**
  - Có `--reference`: giải ra flag 39 ký tự **`ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}`** (`350` symbol, `38` separator, `0` nhóm lỗi, `format_valid = true`, `exit_code = 0`), khớp `39/39` với chuỗi nhị phân `bitmap` 350 ký tự trong `src/createsignal.m` của `[2]`.
  - Không `--reference` (chế độ mặc định lọc band-pass kênh trái): `40` separator, `10` nhóm lỗi, `flag = null`, `format_valid = false`, `exit_code = 2`.
  - Đo kiểm lại tham số trên toàn phần dư đã căn chỉnh (`results/ask_params.json`, S8): đỉnh phổ `7.999,98 Hz` (`47,41%` công suất trong `±100 Hz`), `220` lần chuyển mức (`128` khoảng đơn symbol) cho giá trị trung bình `887,44` mẫu (`20,12 ms` → `49,69 baud`), sóng mang tắt ở mẫu `308.784` (`7,0019 s`). So với `882` mẫu (`20,00 ms` / `50,00 baud`) trong `src/createsignal.m`, giá trị trung bình chênh `+0,6%`; kiểm tra trực tiếp phân bố `128` khoảng đơn cho `median = 880,50` mẫu (`19,97 ms` → `50,09 baud`, miền `796..978` mẫu), cho thấy độ lệch `+0,6%` ở `mean` đến từ đuôi phải của phân bố khoảng đơn (chưa kiểm chứng sâu nguyên nhân vật lý tại từng biên chuyển mức).
  - **Chạy sạch lần 1 (`results/clean-repro-1/`):** Tạo mới `/tmp/steg-clean-1` cho kết quả `3/3` artifacts verified, `9/9` unit tests PASS (`1,800 s`), `0` khác biệt (`diff -u`) trên cả 2 decoder và `measure_ask_params.py`.
  - **Chạy sạch lần 2 (`results/clean-repro-2/`):** Tạo mới `/tmp/steg-clean-2` cài từ `requirements-lock.txt`, chạy lại trọn bộ `verify_artifacts.py` (`3/3`), `unittest` (`9/9` PASS, `1,683 s`), 2 decoder và toàn bộ các script `E1–E6` + dựng biểu đồ SVG; `diff -u` với lần 1 và toàn bộ JSON trong `results/` cho `0` khác biệt (chỉ cập nhật trường `evaluated_at` của `benchmark.json`).

### 6.3. Tổng hợp số liệu 6 thí nghiệm mở rộng (E1–E6)

| Mã | Mục tiêu thí nghiệm | Số liệu thực nghiệm chính (tệp JSON nguồn) | Kết quả cốt lõi |
| --- | --- | --- | --- |
| **E1** | Giải mã Sleepy Alarm không `--reference` (`results/e1_ref_free.json`) | (1) Chỉ `L - R`: `39/39` (`0` lỗi, tâm `[0,000044, 0,001992, 0,004992]`, `exit=0`); (2) Chỉ band-pass `7,5–8,5 kHz` kênh `L`: `5/39` (`14` nhóm lỗi, `42` separator, `exit=2`); (3) `L - R` + band-pass `7,5–8,5 kHz`: `39/39` (`0` lỗi, `exit=0`). | Nhạc nền gần giống hệt trên hai kênh nên `L - R` khử sạch nhạc mà không cần bản gốc; band-pass đơn thuần thất bại. |
| **E2** | Khớp gain LS (`12` trial) & đo prefix (`results/e2_gain_ls.json`) | Không chuẩn hóa: `2/12` PASS (`×0,75` hai phía). Khớp LS: `6/12` PASS (phục hồi trọn `6/6` trial `×0,25 / 0,5 / 0,75`). Đỉnh gốc `0,979289` (`stego`) / `0,983132` (`ref`) nên `×1,25` gây clip `883` (`443` kênh `L`) / `877` (`438` kênh `L`) mẫu, cả raw lẫn LS đều FAIL (`12/39` và `7/39`; `×1,5` clip `3.898`/`3.884`, `×1,75` clip `9.376`/`9.387`). Prefix `0..1728`: nhạc `8 kHz` trên `stego_right = 0,000000` (`rms 0,000001`), `orig_left[:1729] = 0,000004` vs sóng mang `sym 0 = 0,001982`, `sym 1 = 0,005007` (gấp `1.186,1` lần). | LS phục hồi hoàn toàn suy hao tuyến tính; clipping phi tuyến (`>1,0`) không thể khử bằng nhân vô hướng; prefix sạch về mặt năng lượng `8 kHz`. |
| **E3** | Ma trận độ bền Blue 3 & Sleepy Alarm (`results/robustness/blue3_extended_robustness.json`, `sleepy_alarm_robustness_matrix.json`) | **Blue 3:** baseline tách riêng `1/1` (`50/50`), biến thể `1/9` PASS (`blur_0.3 = 50/50` PASS; `brightness_0.9 = 47/50`, `brightness_1.1 = 28/50`, `contrast ±10%`, `crop_16px`, `noise σ=0,5/1/2` đều `0/50` FAIL). **Sleepy Alarm (`23` trial):** baseline tách riêng `1/1` (`39/39`), biến thể `5/22` PASS (`gain_0.75` hai phía, `resample_22050` hai phía, `stego noise_30dB`). Band-pass một phía làm `corr` tụt còn `0,0114`/`0,0134` (`4/39`, `inv=12`/`8`); `noise 20/10 dB` phá hoàn toàn (`0/39`, `inv=92..143`). | `blur_0.3` quá nhẹ không phá được Blue 3; `resample_22050` (`Nyquist 11,025 kHz > 8 kHz`) không phá được Sleepy Alarm; phân biệt rõ mất tương quan vs phá sóng mang. |
| **E4** | Biện pháp làm sạch audio trên tệp stego (`results/robustness/sleepy_e4_mitigation.json`) | `bandstop_7.5_8.5k`: `BER = 87,18%` (`272/312`), `0/39`, chuỗi `""`, `mean_8khz_amp = 0,000327` (`-89,6%`), `corr = 0,999842`; `lowpass_7.5k`: `BER = 5,45%` (`3/39`, `amp = 0,001150`); `mp3_128k`: `BER = 0,00%` (`39/39`, **còn đọc nguyên**); `mp3_96k`: `BER = 1,28%` (`14/39`, lộ `ictF{1_sl33py_NYuKi_alarma634dcbb2}` trên `ffmpeg 8.1.1`; đối chiếu `ffmpeg 6.1.1` cho `BER = 0,96%`, `25/39`); `mp3_64k`: `BER = 5,13%` (`4/39`). | `bandstop_7.5_8.5k` đáng tin cậy nhất; nén lại MP3 đơn thuần không đủ an toàn (`128k`/`64k` giữ nguyên kết quả giữa các bản `ffmpeg`, còn `96k` dao động nhẹ theo phiên bản encoder nhưng vẫn rò rỉ flag). |
| **E5** | Biện pháp làm sạch ảnh thay thế `blur_0.3` (`results/robustness/blue3_e5_mitigation.json`) | `blur_0.5`: **PASS (`50/50`)**; `blur_1.0`: FAIL (`0/50`); `jpeg_q95_png`: FAIL (`0/50`); `jpeg_q75_png`: FAIL (`0/50`); `resize_99pct_back`: FAIL (`20/50`). | `blur_0.5` vẫn không phá được flag (giải đúng `50/50`); `jpeg_q95_png` (tối ưu chất lượng), `jpeg_q75_png` và `blur_1.0` thay thế triệt để `blur_0.3`. |
| **E6** | Steganalysis tách biệt train/test (`results/steganalysis/benchmark.json`) | Khóa ngưỡng lúc `2026-12-02 16:42:00` từ train `6+6` (ảnh `dom >= 0,90`, `0,01 < std <= 3,0`; audio cục bộ `20 ms` `p90 >= 50,0`). Kiểm tra độc lập (`10` pos + `12` neg thật mỗi loại): **Ảnh** `P=1,0000`, `R=1,0000`, `F1=1,0000` (`TP=10, FP=0`); **Audio bản cũ** (ngưỡng toàn file `>= 1%`) `P=0,0000`, `R=0,0000`, `F1=0,0000` (`TP=0, FP=1, FN=10`); **Audio bản mới** (`20 ms`) `P=0,9091`, `R=1,0000`, `F1=0,9524` (`TP=10, FP=1` do `Chimes.m4r`, `FN=0`). | Đặc trưng cục bộ `20 ms` khắc phục triệt để điểm mù `0%` Recall của bản cũ, nhưng gặp `1` báo động giả tự nhiên với nhạc cụ chuông gió có hòa âm `8 kHz`. |

---

## 7. Phân tích kỹ thuật & Phòng thủ

Mục này trả lời đầy đủ **7 câu hỏi phân tích bắt buộc** cho từng challenge, dẫn chiếu số liệu đã công bố tại Mục 6.

### 7.1. Challenge 1 — Blue 3 (Ảnh PNG)

1. **Cơ chế bị khai thác:** Kênh ẩn lợi dụng tính bảo toàn giá trị pixel tuyệt đối của định dạng nén không mất mát PNG và ngưỡng nhạy cảm màu sắc hạn chế của mắt người. Thay vì giấu vào bit thấp nhất (LSB) dễ lộ trên `zsteg`, bộ tạo cộng lặp `+1` vào một kênh RGB ngẫu nhiên trên các pixel thuộc khối vuông đường chéo chính sao cho tổng độ lệch tuyệt đối bằng đúng mã ASCII ký tự; mắt thường vẫn thấy nền xanh phẳng vì sai khác mỗi pixel rất nhỏ.
2. **Điều kiện thành công:** (a) Ảnh phải giữ nguyên ở định dạng không mất mát và chưa qua biến đổi hình học/làm tròn mạnh; (b) nền ảnh đủ đồng nhất để xác định chính xác màu nền theo mode pixel; (c) tồn tại điều kiện ràng buộc định dạng (`byuctf{[0-9a-zA-Z_]*}`) để lọc đúng kích thước lưới `n` khi quét `n = 2..512`.
3. **Giới hạn kỹ thuật:** Cực kỳ mong manh trước mọi thao tác thay đổi giá trị pixel hoặc tọa độ lưới: chỉ cần lệch tọa độ `crop_16px`, thay đổi tương phản `±10%`, hoặc thêm nhiễu Gaussian `σ = 0,5` là toàn bộ tổng khối sụp đổ (`0/50`, Mục 6.3 — E3). Ngoài ra, với ảnh thật nhiều màu sắc, màu nền không còn đồng nhất nên giả định lấy mode màu không còn đúng.
4. **Rủi ro hệ thống thật & dung lượng ước tính:** Trong hệ thống thực tế, kênh ẩn kiểu cộng delta không gian có thể dùng để tuồn khóa ngắn, mã kích hoạt hoặc dữ liệu cấu hình qua các ảnh đồ họa/biểu trưng (logo, banner nền phẳng) trên cổng tải tệp không chuẩn hóa ảnh. Với ảnh `512×512` chia lưới `n × n` đường chéo chính, dung lượng tối đa xấp xỉ `n` byte (tối đa `512` byte nếu khối `1×1`, thực tế ~`50–128` byte để giữ sai khác mỗi pixel nhỏ và khó thấy).
5. **Dấu hiệu phát hiện:** Ảnh có tỷ lệ màu chủ đạo rất cao nhưng độ lệch chuẩn kênh lớn hơn `0` một lượng rất nhỏ, kèm tập trung bất thường các pixel khác nền theo dải đường chéo (`|x - y| <= 9`, Mục 6.1). Bộ phát hiện kết hợp hai đặc trưng thống kê đơn giản ở E6 đạt `Precision = 1,0000`, `Recall = 1,0000` trên `22` ảnh độc lập (Mục 6.3 — E6).
6. **Biện pháp giảm thiểu đã kiểm chứng:** Không nên dùng làm mờ quá nhẹ (`blur_0.3` ở E3 và `blur_0.5` ở E5 đều giữ nguyên `50/50` khối do làm tròn số nguyên uint8). Biện pháp khuyến nghị và đã kiểm chứng ở E5 là **chuyển mã có mất mát nhẹ `jpeg_q95_png`** (xóa `0/50` khối trong khi bảo toàn chất lượng thị giác cao), hoặc `blur_1.0` / `jpeg_q75_png` (Mục 6.3 — E5).
7. **So sánh các phương án giải:** Khảo sát thủ công (Aperi'Solve + thống kê pixel + tính tay khối 0–1) cần thiết ở bước khám phá quy luật đường chéo nhưng tốn ~`3` giờ và dễ nhầm nếu lặp đủ 50 khối; script tự động (`src/stegano/image.py`) chạy `< 0,4 s`, lặp lại `100%` và chỉ cần tệp ảnh kèm định dạng flag (Mục 6.1).

### 7.2. Challenge 2 — Sleepy Alarm (Âm thanh MP3)

1. **Cơ chế bị khai thác:** Kênh ẩn khai thác hiện tượng **che lấp tâm thính học (psychoacoustic masking)** và băng thông dư ở vùng tần số cao (`8 kHz`): một sóng mang ASK biên độ rất nhỏ (`<= 0,005`, chỉ chiếm `0,0257%` tổng công suất tệp ở Mục 6.2) được cộng duy nhất vào kênh trái nên gần như không nghe thấy dưới giai điệu chuông báo thức (`~1,6 kHz`), đồng thời vẫn sống sót qua bộ mã hóa MP3 `128 kbps` (được xác nhận thêm tại E4).
2. **Điều kiện thành công (gồm lý giải vùng prefix 2 symbol):** Giải mã chính xác đòi hỏi khử được nền nhạc ở dải `8 kHz` (bằng trừ tệp gốc đã căn chỉnh ở `lag = 1.729` mẫu hoặc trừ kênh `L - R` khi nhạc nền đặt ở giữa hai kênh như E1) và giữ nguyên tính tuyến tính biên độ không bị clipping (E2). Riêng vùng tiền tố `0..1728` mẫu chưa trừ được reference vẫn giải đúng 2 symbol đầu tiên vì tại đoạn này nhạc nền chưa phát lên ở `8 kHz` (`stego_right = 0,000000`, `orig_left[:1729] = 0,000004`), nhỏ hơn biên độ sóng mang `sym 1` tới `1.186,1` lần (Mục 6.3 — E2).
3. **Giới hạn kỹ thuật:** Phụ thuộc vào khả năng triệt nền nhạc: nếu chỉ lọc band-pass kênh trái không có reference và không trừ kênh `R`, nhiễu nhạc làm hỏng `10–14` nhóm byte (Mục 6.2 và E1). Ngoài ra, phương pháp dễ hỏng trước méo cắt ngọn phi tuyến (`gain >= 1,25`, E2), nhiễu nền mạnh (`SNR <= 20 dB`, E3) hoặc bộ lọc triệt dải quanh `8 kHz` (E4).
4. **Rủi ro hệ thống thật & dung lượng ước tính:** Kênh ẩn sóng mang tần số cao có thể dùng để rò rỉ dữ liệu bí mật (token, khóa phiên, nhật ký ngắn) qua bản ghi âm cuộc gọi, tệp podcast hoặc tin nhắn thoại nén MP3 đi qua hệ thống kiểm duyệt không lọc phổ. Với tốc độ `50` symbol/s và quy ước `8` bit dữ liệu + `1` separator mỗi ký tự (`9` symbol/byte), tốc độ truyền thực đạt `50 / 9 ≈ 5,56` byte/s (`~44,4` bps) trên mỗi kênh; một đoạn âm thanh dài `60` giây có thể mang khoảng `333` byte dữ liệu.
5. **Dấu hiệu phát hiện:** Ngưỡng tỷ lệ năng lượng toàn tệp dễ bị qua mặt hoàn toàn (`Recall = 0,0000` ở E6) do nhạc nền áp đảo ở tần số thấp. Dấu hiệu tin cậy hơn là xuất hiện vạch ngang hẹp kéo dài trên spectrogram (`8 kHz`, kênh trái) và tỷ số đỉnh phổ trên nền lân cận trong từng cửa sổ `20 ms` tăng vọt hàng nghìn lần; detector cục bộ ở E6 đạt `Recall = 1,0000`, `F1 = 0,9524` trên tập kiểm tra độc lập (Mục 6.3 — E6).
6. **Biện pháp giảm thiểu đã kiểm chứng:** Nén lại MP3 đơn thuần ở `128 kbps` hoàn toàn vô hiệu (`BER = 0,00%`), còn `96/64 kbps` vẫn rò rỉ gần trọn chuỗi; lọc `lowpass_7.5k` bậc 4 còn sót biên độ do dốc cắt sát `8 kHz` (Mục 6.3 — E4). Biện pháp phòng thủ đáng tin cậy nhất đã kiểm chứng ở E4 là **lọc chặn dải `bandstop_7.5_8.5k`** (đẩy `BER = 87,18%`, xóa rỗng hoàn toàn chuỗi `""` trong khi vẫn giữ tương quan âm thanh `0,999842`), hoặc rộng hơn trong hệ thống thực tế là áp dụng bộ lọc thông thấp/tái lấy mẫu ở băng thoại (`<= 4–6 kHz`) kết hợp trộn mono khi không cần stereo.
7. **So sánh các phương án giải:**
   - *Thủ công trên GUI (Audacity/Wavacity):* hữu ích để phát hiện nhanh vạch `8 kHz`; theo quy trình thủ công mô tả ở `[10]` và cấu trúc `350` khung `20 ms`, việc đọc tay toàn bộ chuỗi bit bằng mắt sẽ mất nhiều công sức và dễ nhầm ranh giới mức `separator`/`bit 0` (đồ án chỉ dùng GUI ở S2 để quan sát phổ, không giải tay trọn 350 symbol trên Audacity).
   - *Script có `--reference` (S7):* tổng quát cho mọi bản thu stereo bất đối xứng, đạt `39/39` (`0` lỗi), nhưng đòi hỏi có tệp nhạc gốc (cần khớp gain LS như E2 nếu lệch âm lượng tuyến tính).
   - *Script không `--reference` bằng `L - R` (E1):* đạt `39/39` (`0` lỗi) ngay cả khi không có tệp gốc, nhưng chỉ hiệu quả khi nhạc nền đồng nhất giữa hai kênh còn sóng mang chèn một kênh.

---

## 8. Phần mở rộng (E1–E6) & So sánh với nguồn ngoài

### 8.1. Tổng hợp giá trị khoa học của các thí nghiệm mở rộng E1–E6
Sáu thí nghiệm mở rộng (số liệu chi tiết tại Mục 6.3) đi từ câu hỏi thực tiễn trong điều kiện thi thật cho đến bài toán phòng thủ hệ thống:
- **Khả năng giải khi thiếu tệp gốc và lệch biên độ (E1–E2):** E1 chứng minh trên bài thi thật (khi thí sinh không có `morning_n_breakfast_original.mp3`), phép trừ `L - R` tự nó đạt `39/39` mà không cần tìm bản gốc, đồng thời giải thích định lượng vì sao chỉ lọc band-pass lại thất bại. E2 tiếp tục chỉ ra hai giới hạn vật lý then chốt của phép trừ nền: khớp gain LS giải quyết triệt để sai lệch tuyến tính (`2/12 → 6/12`), nhưng không cứu được méo cắt ngọn phi tuyến (`×1,25` hỏng dù cùng lệch `25%` như `×0,75`), đồng thời cung cấp chứng cứ định lượng cho vùng prefix `1.729` mẫu.
- **Đánh giá độ bền & kiểm chứng phòng thủ thực tế (E3–E5):** Ma trận E3 phơi bày hai ngoại lệ quan trọng — `blur_0.3` không phá được Blue 3 và `resample_22050` không phá được Sleepy Alarm — từ đó dẫn trực tiếp tới E4 và E5 để kiểm chứng biện pháp thay thế đáng tin cậy (`bandstop_7.5_8.5k` cho audio và `jpeg_q95_png`/`blur_1.0` cho ảnh), đồng thời bác bỏ ngộ nhận rằng nén lại MP3 `128 kbps` hay `blur_0.5` đủ sức xóa kênh ẩn.
- **Phát hiện ẩn tin có kiểm soát rò rỉ dữ liệu (E6):** Việc tách biệt rạch ròi tập huấn luyện (khóa ngưỡng trước lúc `16:42:00`) và tập kiểm tra độc lập gồm ảnh nền và nhạc chuông/âm thanh hệ thống macOS chứng minh detector cục bộ `20 ms` giải quyết điểm mù `0%` Recall của phương pháp toàn tệp, đồng thời ghi nhận trung thực ca dương tính giả `Chimes.m4r` do hòa âm tự nhiên của nhạc cụ kim loại.

### 8.2. Bảng so sánh chuẩn hóa với nguồn ngoài (`[1]`, `[2]`, `[10]`)

| Tiêu chí | Đồ án — Blue 3 (`src/stegano/image.py`) | Nguồn `[1]` — README & `solve.py` Blue 3 | Đồ án — Sleepy Alarm (S7 có ref / E1 `L - R`) | Nguồn `[2]` — Record & `createsignal.m` Sleepy Alarm | Nguồn `[10]` — Writeup Cook1e (Sleepy Alarm) |
| --- | --- | --- | --- | --- | --- |
| **Cần tệp gốc?** | Không (tự dò màu nền) | Không (dùng góc ảnh hoặc nền biết trước) | S7: Có (`--reference`); E1: Không (`L - R`) | Kho lưu trữ công bố kèm bản gốc sau thi (`src/`) | Không (tách trực tiếp từ tệp stego) |
| **Phương pháp cốt lõi** | Quét `n = 2..512`, cộng sai khác RGB đường chéo, lọc regex | Thử kích thước lưới `n`, cộng độ lệch RGB từng khối | S7: Cross-corr + trừ nền + I/Q + `k-means 1D`; E1: `L - R` + I/Q + `k-means 1D` | Tài liệu mô tả cơ chế sinh sóng mang `8 kHz`, `50 baud`, 3 mức ASK (MATLAB) | Thủ công hoàn toàn: lọc EQ trong Audacity, loại kênh giữa ("remove center") và đọc chuỗi bit bằng mắt |
| **Thời gian chạy** | `< 0,4 s` / lần | Script ngắn (không benchmark trực tiếp trong đồ án) | `< 1,0 s` / lần (tự động hoàn toàn) | Không phải bộ giải tự động | Thao tác thủ công từng bước theo mô tả của `[10]` (không đo thời gian chạy tay trực tiếp) |
| **Độ lặp lại** | `100%` (unit test & clean repro `0` diff) | Cao về mặt logic script (không chạy benchmark lại script ngoài) | `100%` (unit test, prefix test & clean repro `0` diff) | Tham chiếu đặc tả nguồn phát | Phụ thuộc thao tác chỉnh bộ lọc & đọc mắt thủ công |
| **Điều kiện thành công** | PNG nguyên vẹn, nền đồng nhất, biết định dạng `byuctf{...}` | PNG nguyên vẹn, biết định dạng flag | S7: Có bản gốc không clip; E1: Nhạc nền đồng nhất hai kênh `L`/`R` | Không áp dụng (bên sinh đề) | Sóng mang `8 kHz` nổi rõ sau khi khử nhạc (`remove center` hoặc EQ) |
| **Rủi ro nhầm / điểm yếu** | Nhạy với mọi nhiễu/nén mất mát (`E3`, `E5`); chọn sai `n` nếu thiếu regex | Thiếu kiểm thử độ bền, giả định sẵn quy luật từ tác giả | S7 mất 2 symbol đầu nếu quên giữ prefix (`S6`); E1 giảm hiệu quả nếu stereo lệch kênh mạnh | Chỉ phản ánh góc nhìn sinh tín hiệu, không đánh giá phòng thủ | Dễ nhầm ranh giới symbol `20 ms` hoặc mức `separator`/`bit 0` khi còn sót nhạc nền |

---

## 9. Đánh giá, bài học tự học & Hạn chế

### 9.1. Đánh giá kết quả và bài học tự học
- **Kiểm chứng giả thuyết bằng dữ liệu thật thay vì trực giác:** Các kết quả ở E1 (`L - R` tự giải được `39/39` không cần bản gốc), E2 (`×1,25` hỏng do clipping dù cùng lệch `25%` như `×0,75`), E4 (`mp3_128k` vẫn để lọt `100%` flag) và E5 (`blur_0.5` vẫn giữ `50/50`) đều chứng tỏ trực giác kỹ thuật chỉ đáng tin khi được đo kiểm định lượng.
- **Kỷ luật tái hiện và chống rò rỉ dữ liệu:** Việc khóa phiên bản qua `requirements-lock.txt`, chạy sạch hai lần độc lập trong `/tmp/steg-clean-1` và `/tmp/steg-clean-2` (`0` khác biệt) và tách rạch ròi pha khóa ngưỡng `--calibrate-train` trước khi chấm `--eval-test` ở E6 giúp mọi kết luận trong báo cáo có tính khoa học và kiểm chứng được.

### 9.2. Các hạn chế hiện tại (có số liệu cụ thể)
1. **Phụ thuộc giả định đối xứng hai kênh hoặc sự hiện diện của bản gốc trên Sleepy Alarm:** Khi không có tệp reference và không trừ kênh `R` (chỉ lọc band-pass `7,5–8,5 kHz` trên kênh `L`), bộ giải chỉ khớp `5/39` ký tự và sinh `14` nhóm byte hỏng (Mục 6.3 — E1). Nếu kẻ giấu nhúng sóng mang vào bản thu stereo có nhạc nền lệch mạnh giữa hai kênh `L`/`R`, cách `L - R` sẽ suy giảm hiệu quả.
2. **Không phục hồi được méo cắt ngọn phi tuyến (clipping):** Khớp gain bằng bình phương tối thiểu tuy nâng tỷ lệ phục hồi từ `2/12` lên `6/12` trial, nhưng hoàn toàn bất lực ở mọi mức tăng biên độ `>= 1,25×` (`stego ×1,25` chỉ còn `12/39`, `reference ×1,25` chỉ còn `7/39`) vì tệp gốc đã sát ngưỡng `±1,0`, dẫn tới `883`–`9.387` mẫu bị cắt ngọn (Mục 6.3 — E2).
3. **Báo động giả tự nhiên và cỡ mẫu tập kiểm tra ở E6:** Bộ phát hiện audio cục bộ `20 ms` tuy nâng Recall từ `0,0000` lên `1,0000` (`F1 = 0,9524`) nhưng vẫn phát sinh `FP = 1/12` trên clip âm tính thật `Chimes.m4r` (`p90 = 234,096`, `6,05%` công suất quanh `8 kHz`; ca này cũng kích hoạt bộ phát hiện toàn tệp cũ, giữ `FP = 1` nhất quán trên cả hai bộ phát hiện) do hòa âm kim loại tự nhiên; đồng thời tập kiểm tra độc lập mới dừng ở `22` ảnh và `22` clip âm thanh khai thác từ kho phương tiện hệ thống macOS nên không tái hiện được nguyên vẹn bên ngoài macOS (Mục 6.3 — E6).
4. **Độ nhạy tuyệt đối của bộ giải Blue 3 trước nhiễu số học:** Chỉ cần nhiễu Gaussian `σ = 0,5` hoặc đổi tương phản `±10%` là decoder Blue 3 sụp hoàn toàn về `0/50` vị trí (Mục 6.3 — E3), do thuật toán hiện chưa có cơ chế hiệu chỉnh màu nền cục bộ hoặc ước lượng sai số làm tròn.

---

## 10. Kết luận

Đồ án đã hoàn thành toàn bộ chu trình phân tích, giải mã, đánh giá độ bền và phòng thủ cho hai thử thách ẩn tin đa phương tiện *Blue 3* và *Sleepy Alarm*. Hai bộ giải tự động trong `src/stegano/` khôi phục chính xác `50/50` ký tự của `byuctf{more_blue_steganography_da_ba_dee_nkiY9CyP}` và `39/39` ký tự của `ictf{1_sl33py_NaYuKi_alarm_2a634dc1bb2}`, đạt `9/9` kiểm thử đơn vị PASS và tái hiện `0` sai lệch trong môi trường sạch. Sáu thí nghiệm mở rộng (`E1–E6`) làm rõ đồng thời giới hạn vật lý của phép trừ nền (clipping phi tuyến vs suy hao tuyến tính), hai biện pháp làm sạch kênh ẩn đáng tin cậy nhất (`bandstop 7,5–8,5 kHz` cho âm thanh và `jpeg_q95_png` cho ảnh) và hiệu quả vượt trội của bộ phát hiện cục bộ cửa sổ `20 ms` (`F1 = 0,9524`) so với ngưỡng toàn tệp (`F1 = 0,0000`). Hướng phát triển tiếp theo là mở rộng tập kiểm tra đa nền tảng cho bộ phát hiện ẩn tin và kết hợp thêm đặc trưng nhịp chuyển mức `50 baud` để loại bỏ ca dương tính giả từ nhạc cụ kim loại tần số cao.

---

<div class="page-break"></div>

## 11. Tài liệu tham khảo (IEEE)

- `[1]` BYU-CSA, "old-ctf-challenges: forensics-steganography/blue-3 (README.md, create.py, solve.py)," GitHub repository. [Online]. Available: https://github.com/BYU-CSA/old-ctf-challenges/blob/master/forensics-steganography/blue-3/README.md
- `[2]` ImaginaryCTF, "ImaginaryCTF-2024-Challenges: Forensics/Sleepy Alarm (readme.md, src/createsignal.m)," GitHub repository, 2024. [Online]. Available: https://github.com/ImaginaryCTF/ImaginaryCTF-2024-Challenges/blob/main/Forensics/Sleepy%20Alarm/readme.md
- `[3]` W3C / ISO/IEC, *Portable Network Graphics (PNG) Specification (Second Edition)*, ISO/IEC 15948:2004, Nov. 2003. [Online]. Available: https://www.w3.org/TR/PNG/
- `[4]` ISO/IEC, *Information Technology — Coding of Moving Pictures and Associated Audio for Digital Storage Media at up to about 1,5 Mbit/s — Part 3: Audio*, ISO/IEC 11172-3, 1993.
- `[5]` J. G. Proakis and M. Salehi, *Digital Communications*, 5th ed. New York, NY, USA: McGraw-Hill, 2008.
- `[6]` S. P. Lloyd, "Least squares quantization in PCM," *IEEE Transactions on Information Theory*, vol. 28, no. 2, pp. 129–137, Mar. 1982.
- `[7]` C. R. Harris *et al.*, "Array programming with NumPy," *Nature*, vol. 585, pp. 357–362, Sep. 2020.
- `[8]` P. Virtanen *et al.*, "SciPy 1.0: Fundamental algorithms for scientific computing in Python," *Nature Methods*, vol. 17, pp. 261–272, Feb. 2020.
- `[9]` FFmpeg Developers, "FFmpeg Multimedia Framework," 2026. [Online]. Available: https://ffmpeg.org/
- `[10]` Cook1e, "ImaginaryCTF 2024 — Sleepy Alarm Writeup (Audacity EQ and remove-center approach)," CTF community writeup, 2024. [Online]. Available: https://cookie.is-a.dev/posts/imaginaryctf24/ (chuyển hướng từ https://0xcook1e.github.io/posts/imaginaryctf24/)

---

## Phụ lục: Danh mục bằng chứng thực nghiệm

Toàn bộ `19` ảnh chứng cứ (vượt mức tối thiểu `16` ảnh) được chụp trực tiếp trên máy trong quá trình thực hiện từ `29/11/2026` đến `03/12/2026` và lưu tại `evidence/manual/` (`4` ảnh) và `evidence/terminal/` (`15` ảnh):

| STT | Bước | Loại | Đường dẫn tệp bằng chứng | Nội dung chứng minh |
| ---: | --- | --- | --- | --- |
| 1 | A1 | Terminal | [2026-11-29-common-a1-setup.png](../evidence/terminal/2026-11-29-common-a1-setup.png) | Khởi tạo `.venv/repro314`, `Python 3.14.10`, `pip check` sạch |
| 2 | A2 | Terminal | [2026-11-29-common-a2-verify.png](../evidence/terminal/2026-11-29-common-a2-verify.png) | Kiểm chứng SHA-256 đạt `3/3 artifacts verified` |
| 3 | B2 | Manual | [2026-11-29-blue3-b2-aperisolve.png](../evidence/manual/2026-11-29-blue3-b2-aperisolve.png) | Ảnh bit-plane Aperi'Solve lộ vệt đường chéo chính trên `blue.png` |
| 4 | B3 | Terminal | [2026-11-29-blue3-b3-stats.png](../evidence/terminal/2026-11-29-blue3-b3-stats.png) | Thống kê `49` màu, nền `(64,77,205)` (`98,77%`), dải `\|x-y\|<=9` |
| 5 | B4 | Terminal | [2026-11-30-blue3-b4-block0.png](../evidence/terminal/2026-11-30-blue3-b4-block0.png) | Tính tay khối 0 cho tổng `98` (`'b'`) |
| 6 | B5 | Terminal | [2026-11-30-blue3-b5-decode.png](../evidence/terminal/2026-11-30-blue3-b5-decode.png) | Giải mã tự động Blue 3 ra flag `50` ký tự & `unittest` PASS |
| 7 | S1 | Terminal | [2026-11-30-sleepy-s1-cli.png](../evidence/terminal/2026-11-30-sleepy-s1-cli.png) | So sánh CLI 2 tệp MP3 (`441.840` vs `438.912` mẫu, `LAME3.101` vs `3.97`) |
| 8 | S2 | Manual | [2026-11-30-sleepy-s2-spectrogram.png](../evidence/manual/2026-11-30-sleepy-s2-spectrogram.png) | Spectrogram GUI (`0–12 kHz`) lộ vạch `8 kHz` kênh trái `0–7 s` |
| 9 | S3 | Terminal | [2026-11-30-sleepy-s3-periodogram.png](../evidence/terminal/2026-11-30-sleepy-s3-periodogram.png) | Periodogram 7 s đầu: băng `7,9–8,1 kHz` chiếm `0,0257%` |
| 10 | S4 | Terminal | [2026-12-01-sleepy-s4-align.png](../evidence/terminal/2026-12-01-sleepy-s4-align.png) | Căn chỉnh tương quan `lag = 1.729`, `corr = 0,999873`, RMS giảm `98,01%` |
| 11 | S5 | Manual | [2026-12-01-sleepy-s5-psd-compare.png](../evidence/manual/2026-12-01-sleepy-s5-psd-compare.png) | Biểu đồ so sánh phổ trước (`0,0257%`) và sau trừ nền (`52,40%`) |
| 12 | S6 | Terminal | [2026-12-01-sleepy-s6-iq-clusters.png](../evidence/terminal/2026-12-01-sleepy-s6-iq-clusters.png) | Đối chiếu I/Q không prefix (`38` ký tự) vs có prefix (`39` ký tự) |
| 13 | S7 | Manual | [2026-12-01-sleepy-s7-ask-histogram.png](../evidence/manual/2026-12-01-sleepy-s7-ask-histogram.png) | Histogram 350 biên độ ASK tách biệt hoàn toàn thành 3 cụm |
| 14 | S8 | Terminal | [2026-12-01-sleepy-s8-ask-params.png](../evidence/terminal/2026-12-01-sleepy-s8-ask-params.png) | Đo kiểm lại tham số ASK (`7.999,98 Hz`, `49,69 baud`, tắt `7,0019 s`) |
| 15 | Clean 1 | Terminal | [2026-12-01-common-clean1-unittest.png](../evidence/terminal/2026-12-01-common-clean1-unittest.png) | Chạy sạch lần 1 trong `/tmp/steg-clean-1`: `3/3` artifacts & `9/9` tests PASS |
| 16 | E1 | Terminal | [2026-12-02-sleepy-e1-noref.png](../evidence/terminal/2026-12-02-sleepy-e1-noref.png) | Đối chiếu 3 biến thể không reference (`L - R` `39/39` vs band-pass `5/39`) |
| 17 | E2 | Terminal | [2026-12-02-sleepy-e2-gain-ls.png](../evidence/terminal/2026-12-02-sleepy-e2-gain-ls.png) | Bảng 12 trial khớp gain LS (`2/12 → 6/12`) & đo biên độ `8 kHz` vùng prefix |
| 18 | E3–E5 | Terminal | [2026-12-02-common-e3-e5-summary.png](../evidence/terminal/2026-12-02-common-e3-e5-summary.png) | Bảng tóm tắt tổng hợp độ bền và biện pháp phòng thủ E3–E5 |
| 19 | Clean 2 | Terminal | [2026-12-03-common-clean2-repro.png](../evidence/terminal/2026-12-03-common-clean2-repro.png) | Chạy sạch lần 2 trong `/tmp/steg-clean-2`: `3/3` artifacts, `9/9` tests & `0` diff toàn bộ pipeline |

### Hình ảnh bằng chứng đính kèm

#### Nhóm A — Ảnh khảo sát GUI & biểu đồ trực quan (`evidence/manual/`, bố cục 2 cột)

<div class="gallery-2col">
<figure><img src="../evidence/manual/2026-11-29-blue3-b2-aperisolve.png" alt="B2 AperiSolve" /><figcaption>#3 (B2): Bit-plane Aperi'Solve lộ dải đường chéo chính</figcaption></figure>
<figure><img src="../evidence/manual/2026-11-30-sleepy-s2-spectrogram.png" alt="S2 Spectrogram" /><figcaption>#8 (S2): Spectrogram 0–12 kHz lộ vạch 8 kHz kênh trái 0–7 s</figcaption></figure>
<figure><img src="../evidence/manual/2026-12-01-sleepy-s5-psd-compare.png" alt="S5 PSD Compare" /><figcaption>#11 (S5): So sánh phổ công suất trước và sau trừ nền</figcaption></figure>
<figure><img src="../evidence/manual/2026-12-01-sleepy-s7-ask-histogram.png" alt="S7 Histogram" /><figcaption>#13 (S7): Histogram 350 biên độ ASK tách thành 3 cụm</figcaption></figure>
</div>

#### Nhóm B — Ảnh chụp kết quả terminal (`evidence/terminal/`, bố cục 1 cột giữ nguyên độ rõ chữ)

<div class="gallery-1col">
<figure><img src="../evidence/terminal/2026-11-29-common-a1-setup.png" alt="A1 Setup" /><figcaption>#1 (A1): Khởi tạo .venv/repro314, Python 3.14.10 và pip check sạch</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-29-common-a2-verify.png" alt="A2 Verify" /><figcaption>#2 (A2): Kiểm chứng SHA-256 đạt 3/3 artifacts verified</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-29-blue3-b3-stats.png" alt="B3 Stats" /><figcaption>#4 (B3): Thống kê 49 màu, nền (64,77,205) chiếm 98,77% và dải |x - y| <= 9</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-30-blue3-b4-block0.png" alt="B4 Block 0" /><figcaption>#5 (B4): Tính tay tổng độ lệch khối 0 trên lưới n = 50 cho mã 98 ('b')</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-30-blue3-b5-decode.png" alt="B5 Decode" /><figcaption>#6 (B5): Giải mã tự động Blue 3 ra flag 50 ký tự và unittest PASS</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-30-sleepy-s1-cli.png" alt="S1 CLI" /><figcaption>#7 (S1): So sánh thông số CLI giữa bản stego và bản gốc MP3</figcaption></figure>
<figure><img src="../evidence/terminal/2026-11-30-sleepy-s3-periodogram.png" alt="S3 Periodogram" /><figcaption>#9 (S3): Periodogram 7 s đầu trên kênh trái tệp stego</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-01-sleepy-s4-align.png" alt="S4 Align" /><figcaption>#10 (S4): Căn chỉnh tương quan chéo lag = 1.729, corr = 0,999873</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-01-sleepy-s6-iq-clusters.png" alt="S6 IQ" /><figcaption>#12 (S6): Đối chiếu I/Q khi bỏ prefix (38 ký tự lỗi) vs giữ prefix (39 ký tự)</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-01-sleepy-s8-ask-params.png" alt="S8 ASK Params" /><figcaption>#14 (S8): Đo kiểm lại tham số ASK độc lập từ phần dư</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-01-common-clean1-unittest.png" alt="Clean Repro 1" /><figcaption>#15 (Clean 1): Chạy sạch lần 1 trong /tmp/steg-clean-1</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-02-sleepy-e1-noref.png" alt="E1 No-Ref" /><figcaption>#16 (E1): So sánh 3 biến thể giải mã không reference (L - R đạt 39/39)</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-02-sleepy-e2-gain-ls.png" alt="E2 Gain LS" /><figcaption>#17 (E2): Bảng 12 trial khớp gain LS và đo biên độ 8 kHz vùng prefix</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-02-common-e3-e5-summary.png" alt="E3-E5 Summary" /><figcaption>#18 (E3–E5): Tóm tắt ma trận độ bền và biện pháp phòng thủ E3–E5</figcaption></figure>
<figure><img src="../evidence/terminal/2026-12-03-common-clean2-repro.png" alt="Clean Repro 2" /><figcaption>#19 (Clean 2): Chạy sạch lần 2 trong /tmp/steg-clean-2, 0 sai lệch trên toàn bộ pipeline</figcaption></figure>
</div>
