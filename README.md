# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

Số liệu dưới đây là số đo thật, chạy `python poc.py` với tham số đã chốt trong [config.json](config.json): pHash 64 bit, Hamming ≤ 10, union-find, dùng đủ 339 ảnh, seed 42, target 3. Đề cương và giả thuyết nằm ở [docs/01_de_cuong.md](docs/01_de_cuong.md). Minh chứng nằm trong `evidence/`.

### Vấn đề và nghiên cứu

**Phạm vi.** Nhóm thu thập báo cáo đã đủ ảnh, nhưng phần lớn là các frame liên tiếp của cùng một chuyến xe. Câu hỏi: sau khi gộp ảnh gần trùng và đếm theo cảnh, những ô điều kiện nào thực sự còn thiếu?

**Giả thuyết.** Gồm H1–H4, xem đề cương mục 2. Ý chính:
- Số cảnh sau khi gộp nhỏ hơn hẳn số ảnh (H1).
- Có ô "đủ theo ảnh nhưng thiếu theo cảnh" (H2).
- Hai điều kiện mưa và đêm thiếu nhiều nhất (H3).

**Tài liệu đã đọc**
- C. Zauner, *Implementation and Benchmarking of Perceptual Image Hash Functions*, 2010. Đây là nền tảng của pHash dựa trên DCT.
- Tài liệu thư viện ImageHash (github.com/JohannesBuchner/imagehash).
- A. Geiger và cộng sự, *Vision meets Robotics: The KITTI Dataset*, IJRR 2013. Tài liệu này cho biết cấu trúc drive và tốc độ 10 frame/giây.

**Lý do chọn phương pháp**
- pHash chạy trên CPU, chạy tất định và không cần trọng số mô hình.
- Mã drive của KITTI cho một nhãn cảnh độc lập để kiểm thuật toán gộp. Nhờ vậy `scene_basis=verified`.

### Dữ liệu và quyền sử dụng

**Dữ liệu**
- KITTI raw gồm 3 drive ngày 2011-09-26: `0001` (108 frame), `0002` (77 frame), `0005` (154 frame). Tổng **339 ảnh** camera `image_02`, 1242×375, chụp 10 frame/giây.
- Đây đúng là tình huống của đề: nhiều frame liên tiếp từ cùng một chuyến xe.

**Chia tập.** Không chia tập. Cả 339 ảnh có `role=pool`.

**Nhãn ô.** Ghi trong [config/drive_labels.csv](config/drive_labels.csv): category lấy theo danh sách KITTI raw, điều kiện gán bằng mắt trên 1 frame mỗi drive. Cả 3 drive là `city_day_clear`. Không có ảnh `unknown`.

**Quyền sử dụng**
- KITTI dùng giấy phép CC BY-NC-SA 3.0: phải ghi nguồn, không dùng thương mại, giữ cùng giấy phép.
- Mục đích sử dụng: bài lab, phi thương mại.
- `rights_status=allowed`. `share_allowed=yes` cho các ảnh minh họa đã thu nhỏ trong `evidence/pairs/`.
- Ảnh gốc không đưa lên repo vì `data/` nằm trong `.gitignore`. Muốn tải lại thì chạy `scripts/download_kitti.py`.
- Trang KITTI yêu cầu đăng ký tài khoản trước khi tải.
- Không dùng mô hình học máy.

**Giới hạn của dữ liệu.** Chỉ có 3 drive, cùng một buổi sáng và cùng một category. Danh sách category nằm sau trang đăng nhập nên chưa đối chiếu trực tiếp.

### Cài đặt và chạy lại

- Python 3.13.0. Thư viện cài theo `requirements.txt`: ImageHash 4.3.2, Pillow 13.0.0, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, matplotlib 3.11.2.
- `poc.py` đọc mọi tham số từ `config.json` và không có tham số nào gõ tay trong code.
- Cấu hình đã chạy được lưu tự động ở `evidence/run_config.json`.

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python scripts\download_kitti.py
.venv\Scripts\python poc.py
```

**Bước demo chạy lại.** Chạy `python poc.py`, mất khoảng 1 phút. Các nhãn `near_duplicate` đã điền trong `evidence/pairs.csv` được giữ nguyên, và `grouping_metrics.json` được tính lại.

### Đối chứng và kết quả

- **Baseline:** đếm ảnh trước khi gộp.
- **Proposed:** đếm cảnh sau khi gộp bằng pHash (Hamming ≤ 10, union-find).
- **Kiểm chứng:** đối chiếu cụm pHash với `drive_id` và kiểm bằng mắt.
- **Đơn vị so sánh:** số cảnh. Cùng 339 ảnh, cùng 12 ô. Xem `evidence/cell_summary.csv`.

| Ô | Số ảnh (baseline) | Số cảnh sau gộp pHash | Số drive (đối chiếu) | Target | Thiếu |
|---|---|---|---|---|---|
| city_day_clear | 339 | 8 | 3 | 3 | 0 |
| 11 ô còn lại | 0 | 0 | 0 | 3 mỗi ô | 3 mỗi ô |

| Chỉ số | Giá trị |
|---|---|
| Tỷ lệ gộp | **331/339** |
| Số ô đạt: theo ảnh / theo cảnh pHash / theo drive | 1/12 · 1/12 · 1/12 |
| Tổng thiếu | **33/36** lượt cảnh, giống nhau ở cả ba cách đếm |
| Cặp cùng cụm nhưng khác drive | 0/11694 |
| Cặp cùng drive nhưng khác cụm | 8791/20485. Drive 0005 bị tách thành 6 cụm |
| Độ chính xác gộp (50 cặp gộp ngẫu nhiên) | **18/50** |
| Ca gộp sai (`grouped=true`, `near_duplicate=false`) | 32/50 trong mẫu ngẫu nhiên; 145/528 trên mọi cặp gộp đã kiểm |
| Biên Hamming 10 | 351/460 cặp trùng thật. Riêng drive 0002 chỉ 108/210 |
| Bỏ sót (`grouped=false`, `near_duplicate=true`) | 0/2 |

**Hình minh họa** (trong `evidence/figures/`)
- `heatmap_truoc_gop.png`: số ảnh theo ô.
- `heatmap_sau_gop.png`: số cảnh sau gộp pHash theo ô.
- `heatmap_drive.png`: số drive theo ô.
- `heatmap_thieu_canh.png`: số cảnh còn thiếu theo ô.
- `bar_anh_cum_canh.png`: so sánh số ảnh, số cảnh sau gộp và số drive.
- `hist_hamming.png`: phân bố khoảng cách Hamming.

**Kết luận**
- H1 được chấp nhận: 331/339 ảnh bị gộp.
- H2 chưa kiểm được vì 339 ảnh chỉ nằm trong 1 ô. Ô đó đạt target 3 ở cả ba cách đếm, còn 11 ô còn lại thiếu vì có 0 ảnh. Như vậy không có ô nào để so "đủ theo ảnh nhưng thiếu theo cảnh". Bước tiếp theo là thêm 1 drive ban ngày cho mỗi loại residential, road, campus từ KITTI raw, rồi chạy lại `poc.py` với chỉ tiêu giữ nguyên.
- Lỗ hổng độ phủ thật là **33/36 lượt cảnh**: thiếu toàn bộ mưa, đêm, residential, road và campus.
- pHash kết hợp union-find **không dùng được làm bộ đếm cảnh**: vừa gộp sai (chỉ 18/50 cặp gộp ngẫu nhiên là trùng thật), vừa tách thừa (8 cụm so với 3 drive; riêng drive 0005 bị tách thành 6 cụm). Nếu chỉ tiêu là 4–8 cảnh/ô, đếm theo pHash sẽ báo ô `city_day_clear` đạt, trong khi đếm theo drive đã xác minh thì ô đó vẫn thiếu. Vì vậy số thiếu chính thức tính theo `drive_id`.

### Phân tích lỗi và bước tiếp theo

Chi tiết xem [evidence/phan_tich_loi_va_thu_bu.md](evidence/phan_tich_loi_va_thu_bu.md). Quy tắc kiểm xem [evidence/quy_tac_kiem_bang_mat.md](evidence/quy_tac_kiem_bang_mat.md).

**Ca sai 1: gộp theo chuỗi.** Ví dụ `evidence/pairs/d0001_f0000__d0001_f0107.jpg`, Hamming 24, cách nhau 107 frame.
- Union-find nối các frame thành chuỗi nên ảnh đầu và ảnh cuối của một drive rơi vào cùng cụm. Đây là nguyên nhân của 32/50 ca gộp sai.
- Tỷ lệ trùng thật giảm theo khoảng cách frame: 133/133 khi cách 1–3 frame, 22/63 khi cách 11–15, 0/25 khi cách hơn 30.
- Hướng sửa: complete-linkage, cửa sổ thời gian, hoặc định nghĩa cảnh theo GPS.

**Ca sai 2: pHash nhầm ngay tại ngưỡng khi xe chạy nhanh.** Ví dụ `evidence/pairs/d0002_f0002__d0002_f0018.jpg`.
- Cận cảnh đã đổi từ cổng sắt sang tường dây thường xuân, nhưng khoảng cách vẫn là 10.
- pHash chủ yếu nhìn mặt đường và bầu trời, những thứ gần như không đổi khi xe chạy thẳng.

**Ca sai 3: biên mỏng giữa hai drive.** Ví dụ `evidence/pairs/d0001_f0099__d0002_f0054.jpg`, Hamming 14.
- Nếu nới ngưỡng lên ≥ 14 thì pHash sẽ gộp nhầm hai drive.

**Giới hạn**
- Nhãn kiểm bằng mắt do AI điền và cần nhóm kiểm lại.
- Dải 9–10 chỉ gồm Hamming = 10, vì khoảng cách pHash luôn chẵn.
- Số đo bỏ sót gần như không có thông tin, chỉ dựa trên 2 cặp.
- H4 không kiểm được vì không có ảnh đêm.

**Kế hoạch thu bù** (thiếu 33 lượt cảnh)
1. **Đêm:** city, residential, road.
2. **Mưa:** city, residential, road.
3. **Ban ngày trời quang:** residential, road, campus. Tải thêm từ KITTI raw.
4. **Campus mưa và đêm:** phải tự thu.

Quy tắc thu:
- Mỗi ô 3 cảnh, các cảnh cách nhau ≥ 500 m hoặc khác ngày.
- Tối đa 1 frame mỗi giây.

### Demo và đóng góp

| Thành viên (MSSV) | Việc đã làm |
|---|---|
| Nguyễn Khánh Trình (2A202603026) | Bước 1.1–1.4: đề cương, giả thuyết, trục độ phủ, chỉ tiêu, tham số và quy tắc kiểm (`docs/01_de_cuong.md`, `config.json`) |
| Hoàng Hải Đăng (2A202603189) | Tải dữ liệu, kiểm quyền, `drive_labels.csv`, manifest,`poc.py`: pHash, gộp, bảng thiếu, hình, Xem lại nhãn 530 cặp, phân tích lỗi, kế hoạch thu bù |

**Bước demo**
1. Chạy `python poc.py`.
2. Mở `heatmap_truoc_gop.png` và `heatmap_sau_gop.png` để so sánh 339 ảnh với 8 cảnh.
3. Mở ca gộp theo chuỗi `d0001_f0000__d0001_f0107.jpg` và giải thích vì sao union-find gộp hai ảnh khác nhau.

**Sử dụng AI.**
- Công cụ: Claude Code.
- Đã hỗ trợ: viết `poc.py` và `scripts/download_kitti.py`, điền lượt đầu cột `near_duplicate` cho 530 cặp (xem `evidence/quy_tac_kiem_bang_mat.md`), soạn nháp báo cáo.
- Nhóm đã xem lại nhãn và kết quả. Mọi thành viên giải thích được phương pháp.