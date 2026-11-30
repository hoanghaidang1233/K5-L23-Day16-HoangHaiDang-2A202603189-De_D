# Đề cương · Day 16 · Đề D: lỗ hổng độ phủ do ảnh gần trùng

Phần 1.1–1.4. Các tham số chốt ở đây cũng nằm trong `config.json`, và script của nhóm đọc thẳng từ file đó.

## 1. Câu hỏi

Trong kho 339 ảnh, khi đếm theo **ảnh** thì độ phủ của 12 ô điều kiện có bị thổi phồng so với khi đếm theo **cảnh** (sau khi gộp ảnh gần trùng) không? Sau khi gộp, mỗi ô còn thiếu bao nhiêu cảnh so với chỉ tiêu, và cần thu bù gì?

## 2. Giả thuyết

| # | Giả thuyết | Bác bỏ khi |
| --- | --- | --- |
| H1 | Số cảnh sau khi gộp nhỏ hơn hẳn số ảnh, vì ảnh được trích từ các chuỗi khung hình liên tiếp. | Tỷ lệ gộp nhỏ hơn 10 %. |
| H2 | Có ít nhất 1 ô "đủ theo ảnh nhưng thiếu theo cảnh": ≥ 3 ảnh nhưng < 3 cảnh. | Mọi ô có kết luận đủ/thiếu giống nhau ở cả hai cách đếm. |
| H3 | Hai điều kiện `day_rain` và `night` thiếu nhiều nhất; có thể có ô 0 ảnh. | Dữ liệu cho thấy các ô này đủ chỉ tiêu. |
| H4 | Ngưỡng pHash ≤ 10 gộp sai nhiều hơn ở ảnh đêm hoặc ảnh ít tương phản. | Mẫu kiểm bằng mắt không có ca gộp sai nào ở ô `night`. |

## 3. Đối chứng

| | Baseline | Proposed |
| --- | --- | --- |
| Cách đếm | Đếm ảnh trước khi gộp: mỗi ảnh là 1 lượt trong ô của nó. | Đếm cảnh sau khi gộp: các ảnh có pHash cách nhau ≤ 10 bit được nối lại; mỗi thành phần liên thông (union-find) là 1 cảnh. |
| Dữ liệu | Toàn bộ 339 ảnh, cùng 12 ô | Giống baseline |
| Seed | `null` (tất định) | `null` (tất định) |

**Kiểm chứng:** nếu nguồn có mã chuỗi hoặc mã chuyến thu gốc, đối chiếu cụm pHash với mã đó (`scene_basis = verified`). Nếu không có mã gốc thì cụm chỉ là ước lượng (`scene_basis = estimate`) và phải ghi giới hạn này trong báo cáo. Ngoài ra kiểm bằng mắt các cặp ảnh theo mục 7.

## 4. Trục độ phủ và ô (1.2)

`coverage_axes = ["category", "dieu_kien"]`. Mỗi trục là 1 nhãn của ảnh; tên ô là `{category}_{dieu_kien}`.

| category \ dieu_kien | day_clear | day_rain | night |
| --- | --- | --- | --- |
| city | city_day_clear | city_day_rain | city_night |
| residential | residential_day_clear | residential_day_rain | residential_night |
| road | road_day_clear | road_day_rain | road_night |
| campus | campus_day_clear | campus_day_rain | campus_night |

Ảnh chưa rõ category hoặc điều kiện thì ghi `cell_id = unknown` và báo riêng, không dồn vào ô nào.

## 5. Chỉ tiêu (1.3)

**3 cảnh mỗi ô × 12 ô = 36 lượt cảnh.** Đã ghi vào `evidence/quota.csv`. Mọi ô đều được giữ, kể cả ô chưa có ảnh nào.

Lý do chọn 3: đây là mức tối thiểu để một ô có nhiều hơn một ví dụ độc lập, và vẫn đủ nhỏ để kế hoạch thu bù làm được trong lab. Nếu sau này nhóm đổi chỉ tiêu thì chỉ cần sửa `quota.csv` và `config.json`.

## 6. Chỉ số

| Chỉ số | Công thức |
| --- | --- |
| Số ảnh, số cảnh | `N_img`, `N_scene`: tính trên toàn kho và trên từng ô |
| Tỷ lệ gộp | `(N_img − N_scene) / N_img`, ghi cả tử số và mẫu số |
| Thiếu mỗi ô | `max(0, 3 − số cảnh trong ô)` |
| Tổng thiếu | Tổng số thiếu của các ô, tính theo lượt cảnh trong ô, trên 36 |
| Số ô đạt | `x/12` khi đếm theo ảnh so với `y/12` khi đếm theo cảnh. Đây là con số chính chứng minh lỗ hổng. |
| Độ chính xác gộp | `số cặp (grouped = true và near_duplicate = true) / số cặp grouped đã kiểm` |
| Ca gộp sai | Số cặp `grouped = true` nhưng `near_duplicate = false` |
| Ca bỏ sót | Số cặp `grouped = false` nhưng `near_duplicate = true` (lấy trong dải 11–14) |
| Unknown | Số ảnh có `cell_id = unknown`; số ảnh có `scene_id = unknown` |

## 7. Tham số chạy (1.4)

| Tham số | Giá trị |
| --- | --- |
| Hash | `imagehash.phash`, `hash_size = 8` (64 bit), ImageHash 4.3.2 |
| Ngưỡng | Hamming **≤ 10** thì coi là gần trùng (khoảng 16 % số bit) |
| Gộp | Union-find trên mọi cặp đạt ngưỡng (339 × 338 / 2 = 57 291 cặp) |
| Lấy mẫu | **Dùng hết 339 ảnh**, không lấy 1/5 |
| Seed | **42**, chỉ dùng để chọn ngẫu nhiên cặp cần kiểm bằng mắt |
| Kiểm bằng mắt | Nếu có ≤ 100 cặp đã gộp: kiểm hết. Nếu nhiều hơn: chọn ngẫu nhiên 50 cặp. Cộng thêm mọi cặp có khoảng cách 9–10 (sát ngưỡng) và 20 cặp ngẫu nhiên có khoảng cách 11–14 (để tìm ca bỏ sót). |

**Vì sao dùng hết 339 ảnh thay vì lấy 1/5:**
1. Lấy 1 trên 5 khung hình đã là một kiểu khử trùng thô. Làm vậy thì baseline "trước khi gộp" không còn đúng nghĩa, và che mất chính hiện tượng mà đề bài muốn đo.
2. Ô ít ảnh (rain, night) có thể mất hẳn những cảnh hiếm, khiến số thiếu bị tính cao hơn thực tế.
3. 57 291 cặp so sánh pHash chỉ mất vài giây, nên không có lý do về chi phí để lấy mẫu.

Đánh đổi: số cặp cần kiểm bằng mắt nhiều hơn. Phần này được xử lý bằng mẫu ngẫu nhiên seed 42 ở trên.

Nếu nhóm vẫn chọn lấy 1/5: lấy khung hình đầu của mỗi nhóm 5 khung theo thứ tự tên file (cách tất định), và báo đây là đối chứng phụ, không phải baseline.

**Rủi ro của union-find:** cụm có thể bị nối dây chuyền. A giống B, B giống C, nên A và C bị gộp chung dù khác nhau. Khi kiểm, cần xem cả cặp xa nhất trong mỗi cụm lớn, và ghi ca nào gặp vào phần phân tích lỗi.

## 8. Trạng thái các mục mở (cập nhật 2026-11-30, sau khi chạy `poc.py`)

- [ ] `group_id` của nhóm trong `submission.json`: **vẫn còn trống**
- [x] Pool: KITTI raw, 3 drive 2011_09_26 (0001, 0002, 0005), camera `image_02`, 339 ảnh
- [x] Giấy phép: CC BY-NC-SA 3.0, ghi ở `data_manifest.csv`
- [x] Cảnh có mã gốc là `drive_id`, nên giữ `scene_basis = verified`. Cụm pHash chỉ là phương pháp đề xuất, được đem đối chiếu với mã này.
- [x] Category lấy theo danh sách KITTI raw; điều kiện thời tiết/thời điểm gán bằng mắt, xem `config/drive_labels.csv`

**Ghi chú sau khi đo**
- Dải biên 9–10 ở mục 7 trên thực tế chỉ có Hamming = 10. Mỗi pHash 64 bit có đúng 32 bit 1 (vì so với trung vị), nên khoảng cách giữa hai hash luôn là số chẵn.
- Toàn bộ 339 ảnh rơi vào một ô `city_day_clear`, nên H2 chưa kiểm được. H3 và H4 cũng không phân biệt được vì không có ảnh mưa hay đêm. Kết quả đo xem `evidence/phan_tich_loi_va_thu_bu.md`.
- Chỉ tiêu 3 cảnh/ô được chốt **trước** khi xem dữ liệu, không được sửa lại cho khớp kết quả.

Tài liệu tham khảo: Zauner (2010), *Implementation and Benchmarking of Perceptual Image Hash Functions*; tài liệu thư viện ImageHash (https://github.com/JohannesBuchner/imagehash).
