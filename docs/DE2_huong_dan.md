# Nạp CPU lên kit DE2

Hướng dẫn từng bước nạp bộ xử lý MIPS pipeline lên kit DE2 (Cyclone II EP2C35F672C6) và chạy chương trình demo đủ **8 trường hợp xung đột**.
Khi bấm kit, mở song song file **`docs/DE2_doi_chieu_khi_test_kit.md`**: file đó có bảng giá trị cho từng lần nhấn, giải thích tại sao kit hiện như vậy, bảng chân đầy đủ và bảng chẩn đoán lỗi.

## 1. Project có 2 revision (Project → Revisions)

| Revision | Top-level | Dùng để |
|---|---|---|
| `mips_pipeline` | `mips_pipeline.bdf` | Mô phỏng bằng các file VWF (không gán chân, 440 chân quan sát) |
| `de2_top` | `de2_top.bdf` | Nạp kit: bọc `mips_pipeline` bên trong, chỉ đưa ra **83 chân** (nút, công tắc, đèn, LED 7 đoạn) |

## 2. Chương trình dùng trên kit

| File | Nội dung | Kiểm tra được | Số lần nhấn KEY[1] |
|---|---|---|---|
| **`mif/demo8_de2.mif`** (chính) | 16 lệnh, kết quả ở \$1 – \$7 | **Đủ 8 trường hợp**: TH1 – TH8 | ≥ 20 |
| `mif/lab6_de2.mif` (phụ) | Lab 06 + vòng dừng | TH1, 2, 3, 4, 5, 7 | ≈ 30 |

Cả hai đều kết thúc bằng `done: beq $0, $0, done` để CPU dừng tại chỗ, và chỉ dùng \$1 – \$7 vì kit chỉ xem được 7 thanh ghi này.

## 3. Các bước từ A đến Z

**A. Chuẩn bị**
1. Kit DE2, adapter 9 V, cáp USB.
2. Driver USB-Blaster: nếu Programmer không thấy kit, vào Device Manager → Update driver → trỏ tới `C:\altera\13.0sp1\quartus\drivers`.

**B. Đưa chương trình vào ROM**
3. Mở `mif/demo8_de2.mif`, chép toàn bộ nội dung **đè lên `mif/program.mif`** (ROM luôn đọc `mif/program.mif`).

**C. Biên dịch revision kit**
4. Project → Revisions → chọn **`de2_top`** → Set Current.
5. Processing → Start Compilation (phải biên dịch đầy đủ thì ROM mới nhận chương trình mới).
6. Kiểm tra Assignments → Pin Planner: KEY, SW, LEDR, LEDG, HEX0 … HEX7 đều có số ở cột Location. Gán chân đã có sẵn trong `de2_top.qsf`, không cần import thêm file.

**D. Nạp lên kit**
7. Cắm nguồn, cắm USB vào cổng **USB Blaster** (cổng bên trái), gạt công tắc **RUN/PROG sang RUN**, bật nguồn.
8. Tools → Programmer → Hardware Setup → chọn **USB-Blaster** → Close. Mode: **JTAG**.
9. Add File → `output_files/de2_top.sof` → tích **Program/Configure** → **Start**, chờ Progress 100 %.

**E. Chạy**
10. **Reset:** giữ KEY[0], nhấn rồi thả KEY[1] một lần, rồi thả KEY[0]. Gạt SW = 11 (01011): HEX phải hiện 00000000.
11. Mỗi lần **nhấn rồi thả** KEY[1] là 1 chu kỳ (LEDG[8] sáng khi đang giữ). **Đọc giá trị sau khi thả nút.**
12. Theo dõi từng lần nhấn bằng bảng ở mục 6 của file đối chiếu; sau ≥ 20 lần nhấn đọc kết quả cuối (mục 5 bên dưới).

**F. Hoàn thiện**
13. Quay video các mốc chính (mục 6), điền mục IX của báo cáo.
14. Muốn mô phỏng lại: đổi revision về `mips_pipeline` và chép lại chương trình cần chạy (ví dụ `test4_array.mif`) vào `program.mif`.

## 4. Chức năng nút, công tắc, đèn

| Trên kit | Chức năng |
|---|---|
| KEY[0] (nhấn) | reset |
| KEY[1] (nhấn – thả) | 1 chu kỳ clock (nhấn = cạnh lên, thả = cạnh xuống) |
| SW[4..0] | chọn giá trị hiện trên HEX7 … HEX0 (hệ 16) |
| LEDR[9..0] | PC (nhị phân) |
| LEDR[14..10] | số thanh ghi đang được ghi ở WB (o_WB_WriteReg) |
| LEDG[0] / [1] / [2] / [3] | Stall / Taken / RegWrite ở WB / MemWrite ở MEM |
| LEDG[8] | clk (sáng khi đang giữ KEY[1]) |

| SW[4..0] | HEX hiển thị | SW[4..0] | HEX hiển thị |
|---|---|---|---|
| 0 (00000) | PC | 8 (01000) | \$5 |
| 1 (00001) | lệnh ở tầng ID | 9 (01001) | \$6 |
| 2 (00010) | kết quả ALU (tầng EX) | 10 (01010) | \$7 |
| 3 (00011) | WB_Data | 11 (01011) | số chu kỳ (o_cycle) |
| 4 (00100) | \$1 | 12 (01100) | địa chỉ ghi RAM |
| 5 (00101) | \$2 | 13 (01101) | dữ liệu ghi RAM |
| 6 (00110) | \$3 | 14 (01110) | ForwardA × 4 + ForwardB |
| 7 (00111) | \$4 | 15 – 31 | 0 |

## 5. Kết quả mong đợi

**demo8_de2.mif** (sau ≥ 20 lần nhấn):

| SW | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| Thanh ghi | \$1 | \$2 | \$3 | \$4 | \$5 | \$6 | \$7 |
| HEX | 00000005 | 00000003 | 00000008 | 00000008 | 00000003 | 00000007 | 0000000F |

PC (SW = 0) lặp 3C → 40 → 44; LEDG[1] sáng mỗi 3 lần nhấn.

**Các mốc chính** (o_cycle = số lần đã nhấn, xem ở SW = 11):

| o_cycle | Trường hợp | Thấy trên kit |
|---|---|---|
| 4 | TH4 + TH5 | SW 14 = 6 (A từ MEM/WB, B từ EX/MEM), SW 2 = 00000008 |
| 5 | TH4 (sw) | SW 14 = 2 |
| 6 | TH6 + TH1 | LEDG[0] Stall sáng, LEDG[3] MemWrite sáng (SW 12 = 0, SW 13 = 8) |
| 7 | TH6 | PC vẫn 18, SW 1 vẫn 00812822 (sub bị giữ lại) |
| 8 | TH5, TH8 | SW 14 = 4; SW 1 = 08000009 (j ở ID) |
| 9 | TH8 | PC = 24 (nhảy qua 20), SW 1 = 00000000 (lệnh 1C bị xóa) |
| 10 | TH2 | WB ghi \$5 = 3, beq ở ID đọc được ngay |
| 11 | TH7 + TH3 | LEDG[1] Taken sáng |
| 12 | TH7 | PC = 34 (nhảy qua 30), SW 1 = 00000000 |
| 15 | TH4 | SW 14 = 8, SW 2 = 0000000F |
| 17 | – | WB ghi \$7 = F, chương trình xong |

**lab6_de2.mif** (sau ≈ 30 lần nhấn): \$1 … \$7 = 00000000, 00000002, 00000008, 0000000A, 0000000B, 0000000C, 0000000E; PC lặp 60 → 64 → 68.

## 6. Gán chân (có sẵn trong `de2_top.qsf`)

Cả 83 phép gán đã được đối chiếu với `DE2_pin_assignments.csv` của kit DE2 (khớp 83 / 83). Bảng từng bit kèm ý nghĩa xem mục 3 của file đối chiếu.

| Tín hiệu | Chân FPGA (thứ tự bit 0, 1, 2, …) |
|---|---|
| KEY[1..0] | KEY[0] = G26, KEY[1] = N23 |
| SW[4..0] | N25, N26, P25, AE14, AF14 |
| LEDR[14..0] | AE23, AF23, AB21, AC22, AD22, AD23, AD21, AC21, AA14, Y13, AA13, AC14, AD15, AE15, AF13 |
| LEDG[3..0], LEDG[8] | AE22, AF22, W19, V18; LEDG[8] = Y12 |
| HEX0[6..0] | AF10, AB12, AC12, AD11, AE11, V14, V13 |
| HEX1[6..0] | V20, V21, W21, Y22, AA24, AA23, AB24 |
| HEX2[6..0] | AB23, V22, AC25, AC26, AB26, AB25, Y24 |
| HEX3[6..0] | Y23, AA25, AA26, Y26, Y25, U22, W24 |
| HEX4[6..0] | U9, U1, U2, T4, R7, R6, T3 |
| HEX5[6..0] | T2, P6, P7, T9, R5, R4, R3 |
| HEX6[6..0] | R2, P4, P3, M2, M3, M5, M4 |
| HEX7[6..0] | L3, L2, L9, L6, L7, P9, N9 |

## 7. Lỗi thường gặp

| Hiện tượng | Cách sửa |
|---|---|
| "No Hardware" / "Can't access JTAG chain" | Cài driver, gạt RUN, bật nguồn, cắm đúng cổng USB Blaster |
| Nhấn KEY[1] mà không có gì thay đổi | Đang nạp `.sof` của `mips_pipeline` – kiểm tra bước 4 |
| Giá trị khác bảng | `program.mif` chưa thay hoặc chưa biên dịch lại sau khi thay |
| Lệch 1 nhịp so với bảng | Reset lại đúng bước 10; đọc sau khi thả nút |
| Có \$ bằng FF, AA, EE, DD, CC hoặc FFFFFFFB | Một cơ chế xử lý xung đột bị lỗi – tra bảng chẩn đoán (mục 11 file đối chiếu) |
