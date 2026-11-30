# Quy tắc kiểm bằng mắt (bước 4.3)

## Chọn cặp

Cặp được chọn đúng theo `config.json → audit` (xem `docs/01_de_cuong.md` mục 7). Kết quả là **530 cặp** trong `evidence/pairs.csv`. Loại của từng cặp ghi trong `evidence/pairs_detail.csv`.

| Nhóm cặp | Quy tắc | Số cặp |
|---|---|---|
| `gop_ngau_nhien` | Có 11694 cặp đã gộp, nhiều hơn 100, nên chọn ngẫu nhiên 50 cặp (seed 42) | 50 |
| `bien_9_10` | Mọi cặp có Hamming 9–10. Hash pHash 64 bit có đúng 32 bit 1, nên khoảng cách luôn là số chẵn và cả dải này chỉ gồm Hamming = 10 | 460 |
| `gan_nguong_11_14` | Chọn ngẫu nhiên 20 cặp có Hamming 11–14 (seed 42) | 20 |

## Tiêu chí

- `near_duplicate=true`: cùng vị trí và cùng hướng nhìn. Phần lớn khung cảnh tĩnh trùng nhau. Khác biệt chỉ do xe tiến vài mét hoặc do người, xe khác di chuyển.
- `near_duplicate=false`: các trường hợp còn lại.

**Cách áp dụng cụ thể.** Phần này được làm rõ trong lúc kiểm, khi gặp các đoạn đường thẳng dài. Xe chạy thẳng thì ảnh sau luôn là một phần phóng to của ảnh trước, nên câu "phần lớn khung cảnh trùng nhau" không đủ để phân biệt.

Vì vậy dùng thêm tiêu chí sau: **vật tĩnh lớn nhất ở cận cảnh** phải nhận ra được trong cả hai ảnh, với kích thước chênh nhau không quá khoảng 1,5 lần. Vật tĩnh cận cảnh là cổng sắt, cổng vòm, cột điện, mặt tường hoặc xe đỗ. Ghi `false` khi:
- cận cảnh đổi sang vật khác, ví dụ cổng sắt thành tường dây thường xuân, hoặc tường thành cột điện lớn;
- hoặc cùng một vật nhưng ở ảnh này nhỏ ở xa, ở ảnh kia chiếm phần lớn khung hình.

Người đi xe đạp và xe đang chạy không tính, vì chúng không phải vật tĩnh.

## Người kiểm và độ tin cậy

- **Người kiểm:** toàn bộ 530 cặp do Claude (trợ lý AI) xem và điền ngày 2026-11-30. Ảnh được ghép 12 cặp mỗi tờ. Nhóm cần xem lại và chịu trách nhiệm về nhãn cuối cùng.
- **Ca giáp ranh** tập trung ở drive 0002, đoạn đường thẳng dọc tường có cổng vòm (frame 40–60), với các cặp cách nhau 4–9 frame. Nên có 2 người xem độc lập các cặp này rồi so độ đồng thuận.
- **Sửa nhãn:** nếu sửa trong `evidence/pairs.csv` thì chạy lại `python poc.py`. Nhãn đã điền được giữ nguyên, các chỉ số được tính lại.
