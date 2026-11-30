# Phân tích lỗi, giới hạn và kế hoạch thu bù (bước 4.4–4.6)

Mọi tham số lấy từ `config.json`: pHash 64 bit, Hamming ≤ 10, union-find, dùng đủ 339 ảnh, seed 42, target 3 cảnh/ô.
Nguồn số liệu: `evidence/grouping_metrics.json`, `evidence/cell_summary.csv`, `evidence/pairs.csv`, `evidence/pairs_detail.csv`.

## 1. Kết quả chính

| Ô | Số ảnh (baseline) | Số cảnh sau gộp pHash (proposed) | Số drive (đối chiếu) | Target | Thiếu |
|---|---|---|---|---|---|
| `city_day_clear` | 339 | 8 | 3 | 3 | 0 |
| 11 ô còn lại | 0 | 0 | 0 | 3 mỗi ô | 3 mỗi ô |

- **Tỷ lệ gộp:** 331/339 ảnh. 339 ảnh chỉ còn 8 cảnh theo pHash, và 3 cảnh theo drive.
- **Số ô đạt:** 1/12 khi đếm theo ảnh, 1/12 khi đếm theo cảnh pHash, 1/12 khi đếm theo drive.
- **Tổng thiếu:** 33/36 lượt cảnh.

Đối chiếu với các giả thuyết trong `docs/01_de_cuong.md`:

| Giả thuyết | Kết quả | Lý do |
|---|---|---|
| H1 | **Chấp nhận** | Tỷ lệ gộp 331/339, lớn hơn rất nhiều ngưỡng 10% |
| H2 | **Chưa kiểm được** | 339 ảnh chỉ nằm trong 1 ô. Ô đó có 8 cụm pHash và 3 drive, đều ≥ 3. Các ô khác có 0 ảnh nên thiếu theo cả hai cách. Không có ô nào để so "đủ theo ảnh nhưng thiếu theo cảnh" |
| H3 | **Đúng nhưng không phân biệt được** | `day_rain` và `night` có 0 ảnh. Nhưng các ô `residential`, `road`, `campus` ban ngày trời quang cũng có 0 ảnh |
| H4 | **Không kiểm được** | Không có ảnh đêm |

## 2. Đối chiếu cụm pHash với drive_id

- **Cặp cùng cụm nhưng khác drive:** 0/11694. Không có cụm nào chứa ảnh của 2 drive.
- **Cặp cùng drive nhưng khác cụm:** 8791/20485. Drive 0005 bị tách thành 6 cụm, còn drive 0001 và 0002 mỗi drive 1 cụm.
  - Vì vậy con số "8 cảnh" của pHash lớn hơn 3 drive. Đó là do drive 0005 đi qua nhiều góc phố.
- **Frame liền kề có khoảng cách vượt ngưỡng:** 10/336.
- **Hamming nhỏ nhất giữa hai drive khác nhau:** 14.

## 3. Kiểm bằng mắt 530 cặp

Quy tắc kiểm xem `evidence/quy_tac_kiem_bang_mat.md`. Kết quả theo từng nhóm cặp:

| Nhóm cặp | Trùng thật (`near_duplicate=true`) | Ghi chú |
|---|---|---|
| 50 cặp gộp ngẫu nhiên | **18/50** | Độ chính xác gộp ước lượng 36%. Có **32/50 cặp gộp sai**, Hamming 18–34 |
| 460 cặp biên Hamming 10 | **351/460** | Theo drive: 0001 là 148/150, 0002 là 108/210, 0005 là 95/100 |
| 20 cặp gần ngưỡng 11–14 | 14/20 | 18/20 cặp này đã được gộp nhờ chuỗi. Cặp không gộp chỉ có 2, đều khác drive. Bỏ sót: **0/2** |

Tỷ lệ trùng thật theo khoảng cách frame (528 cặp đã gộp):

| Khoảng cách frame | 1–3 | 4–6 | 7–10 | 11–15 | 16–30 | > 30 |
|---|---|---|---|---|---|---|
| Trùng thật | 133/133 | 138/147 | 83/117 | 22/63 | 7/43 | 0/25 |

## 4. Ca thất bại

**Ca 1. Gộp theo chuỗi.** Đây là nguyên nhân chính của 32/50 ca gộp sai.
- Union-find nối A~B~C…, nên ảnh đầu và ảnh cuối của một drive rơi vào cùng cụm. Ví dụ:
  - `evidence/pairs/d0001_f0000__d0001_f0107.jpg`: Hamming 24, cách nhau 107 frame.
  - `evidence/pairs/d0002_f0016__d0002_f0067.jpg`: Hamming 28.
- Rủi ro này đã được ghi trước trong đề cương mục 7.
- Hướng sửa: dùng complete-linkage (mọi cặp trong cụm phải ≤ ngưỡng), hoặc cắt cụm theo cửa sổ thời gian, hoặc định nghĩa cảnh theo vị trí GPS trong `oxts`.

**Ca 2. Ngay tại ngưỡng, pHash nhầm khi xe chạy nhanh.**
- Trong dải Hamming = 10, drive 0002 chỉ có 108/210 cặp là trùng thật.
- Ví dụ `evidence/pairs/d0002_f0002__d0002_f0018.jpg`: cận cảnh đổi từ cổng sắt sang tường dây thường xuân, nhưng pHash vẫn chỉ cách 10 bit.
- pHash chỉ nhìn cấu trúc tần số thấp: mặt đường, bầu trời, đường chân trời. Những thứ này gần như không đổi khi xe chạy thẳng.

**Ca 3. Biên mỏng giữa hai drive.**
- Ví dụ `evidence/pairs/d0001_f0099__d0002_f0054.jpg`: Hamming 14, hai cảnh khác nhau nhưng cùng tuyến đường.
- Nếu nới ngưỡng lên ≥ 14, pHash sẽ gộp nhầm hai drive.

## 5. Giới hạn

- **Nhãn kiểm bằng mắt** do Claude (AI) điền. Tiêu chí cận cảnh được làm rõ trong lúc kiểm. Nhóm cần kiểm lại các ca giáp ranh.
- **Dải 9–10 chỉ có Hamming = 10**, vì khoảng cách pHash luôn chẵn. Dải gần ngưỡng 11–14 phần lớn đã được gộp nhờ chuỗi, nên số đo bỏ sót (0/2) gần như không có thông tin.
- **Dữ liệu hẹp:** 3 drive, cùng một buổi sáng, cùng một category. Category lấy theo danh sách KITTI raw, điều kiện gán bằng mắt.
- **Target 3 cảnh/ô** là giả định của nhóm, không lấy từ tiêu chuẩn nào.

## 6. Kế hoạch thu bù

Thiếu tổng cộng 33/36 lượt cảnh.

| Ưu tiên | Ô | Thiếu | Cách thu |
|---|---|---|---|
| 1 | `city_night`, `residential_night`, `road_night` | 3 mỗi ô | Chạy sau hoàng hôn, ≥ 3 tuyến khác nhau mỗi khu vực |
| 2 | `city_day_rain`, `residential_day_rain`, `road_day_rain` | 3 mỗi ô | Đặt lịch theo dự báo mưa, ≥ 3 ngày mưa khác nhau |
| 3 | `residential_day_clear`, `road_day_clear` | 3 mỗi ô | Tải thêm 3 drive mỗi loại từ KITTI raw (Residential, Road) |
| 4 | `campus_day_clear`, `campus_day_rain`, `campus_night` | 3 mỗi ô | Ô trời quang lấy từ KITTI raw Campus. Ô mưa và đêm phải tự thu |

Quy tắc khi thu:
- Các cảnh trong cùng một ô cách nhau ≥ 500 m (kiểm bằng GPS) hoặc khác ngày.
- Mỗi cảnh lấy tối đa 1 frame/giây.
- Sau khi thu, chạy lại `poc.py` và đếm theo số cảnh.
- Các ô mưa và đêm cần nguồn khác ngoài KITTI, ví dụ BDD100K (cần kiểm điều khoản) hoặc tự thu.
