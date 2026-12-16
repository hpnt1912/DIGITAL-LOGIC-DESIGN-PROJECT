# Nạp CPU lên kit DE2

Hướng dẫn từng bước nạp bộ xử lý MIPS pipeline lên kit DE2 (Cyclone II EP2C35F672C6) và chạy chương trình demo đủ **8 trường hợp xung đột**.
Khi bấm kit, mở song song file **`docs/de2_kit/DE2_doi_chieu_khi_test_kit.md`**: file đó có bảng giá trị cho từng lần nhấn, giải thích tại sao kit hiện như vậy, bảng chân đầy đủ và bảng chẩn đoán lỗi.

## 1. Project có 2 revision (Project → Revisions)

| Revision | Top-level | Dùng để |
|---|---|---|
| `mips_pipeline` | `mips_pipeline.bdf` | Mô phỏng bằng các file VWF (không gán chân, 440 chân quan sát) |
| `de2_top` | `de2_top.bdf` | Nạp kit: bọc `mips_pipeline` bên trong, chỉ đưa ra **87 chân** (nút, công tắc, đèn, LED 7 đoạn) |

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

**E. Chạy – quy trình thao tác trên kit**

Ba quy tắc: (1) **chỉ KEY[1] làm CPU chạy**, gạt SW bao nhiêu cũng được vì SW chỉ chọn giá trị hiển thị; (2) **nhấn rồi thả hẳn KEY[1] rồi mới đọc** vì Register File và ROM cập nhật ở lúc thả (cạnh xuống); (3) **không chạm KEY[0]** khi đang chạy vì đó là reset.

Đổi địa chỉ sang dòng trong file: **ô .mif = PC ÷ 4**, **dòng trong `demo8_de2.mif` = 12 + ô** (ô đổi sang thập phân). Ví dụ PC = 18 → ô 06 → dòng 18 (`j 0x24`).

| Bước | Thao tác | Phải thấy | Tại sao |
|---|---|---|---|
| C1 | Gạt SW4 … SW0 xuống hết (SW = 0) | HEX = PC | SW = 0 chọn PC |
| C2 | Giữ KEY[0] | – | reset = 1: xóa PC, pipeline, o_cycle, \$1 … \$7 |
| C3 | Vẫn giữ KEY[0], nhấn – thả KEY[1] một lần | LEDG[8] chớp | ROM đồng bộ cần 1 cạnh xuống để chốt địa chỉ 0 (dòng 12) |
| C4 | Thả KEY[0] | – | hết reset, CPU ở chu kỳ 1 |
| C5 | SW = 11, rồi SW = 0, rồi SW = 4 … 10 | 00000000 cả 3 | o_cycle = 0, PC = 0, \$1 … \$7 = 0 |

Sau đó mỗi dòng dưới đây là **1 lần nhấn – thả KEY[1]**, rồi gạt SW để kiểm tra (o_cycle = số lần đã nhấn, xem ở SW = 11):

| Nhấn lần | Gạt SW (SW4…SW0) → phải thấy | Đèn | Dòng .mif · lệnh đang xem | Trường hợp |
|---|---|---|---|---|
| 1 | 1 (00001) → 20010005; 0 → 00000004 | – | 12 · `addi $1` vào ID | – |
| 2 | 2 (00010) → 00000005 | – | 12 · `addi $1` ở EX | – |
| 3 | 2 → 00000003; 1 → 00221820 | G2 (nop ở WB) | 13 · `addi $2` ở EX | – |
| 4 | **14 (01110) → 6**; 2 → 00000008; 4 (00100) → 00000005 | G2 | 14 · `add $3, $1, $2` ở EX | **TH4 + TH5** |
| 5 | **14 → 2**; 5 (00101) → 00000003 | G2 | 15 · `sw $3` ở EX | **TH4** |
| 6 | 1 → 00812822; 12 (01100) → 0; 13 (01101) → 8; 6 (00110) → 8 | **G0** G2 **G3** | 16 · `lw` ở EX, 17 · `sub` ở ID, 15 · `sw` ở MEM | **TH6 + TH1** |
| 7 | **0 → 00000018 (không đổi)**; 1 → 00812822 (không đổi) | – | 17 · `sub` bị giữ ở ID | **TH6** |
| 8 | 14 → 4; 2 → 00000003; 7 (00111) → 8; **1 → 08000009**; 0 → 0000001C | G2 | 17 · `sub` ở EX, 18 · `j` ở ID | **TH5, TH8** |
| 9 | **0 → 00000024**; **1 → 00000000** | – | dòng 19 bị xóa, dòng 20 bị nhảy qua | **TH8** |
| 10 | 1 → 10A20003; 8 (01000) → 00000003 | G2 | 21 · `beq` ở ID, 17 · `sub` ở WB | **TH2** |
| 11 | 2 → 00000000; 1 → 200200EE; 0 → 0000002C | **G1** | 21 · `beq` ở EX | **TH7 + TH3** |
| 12 | **0 → 00000034**; **1 → 00000000** | G2 | dòng 22, 23 bị xóa, dòng 24 bị nhảy qua | **TH7** |
| 13 | 1 → 20A60004 | – | 25 · `addi $6` vào ID | – |
| 14 | 2 → 00000007; 1 → 00C33825 | – | 25 · `addi $6` ở EX | – |
| 15 | **14 → 8**; 2 → 0000000F; 1 → 1000FFFF | G2 | 26 · `or $7` ở EX | **TH4** |
| 16 | 9 (01001) → 00000007 | **G1** G2 | 27 · `done` ở EX nhảy | TH7 |
| 17 | 10 (01010) → 0000000F; 0 → 0000003C | G2 | 26 · `or` ghi \$7 – **chương trình xong** | – |
| 18 – 20 | 0 → 40, 44, 3C lặp lại | G1 ở lần 19, 22 … | 27 · vòng `done` | TH7 |

Giải thích chi tiết **tại sao** ở từng lần nhấn: mục 0.4 của `docs/de2_kit/DE2_doi_chieu_khi_test_kit.md`.

Giản đồ pipeline dạng CC1, CC2 … (như hình trong báo cáo) cho toàn chương trình và cho từng trường hợp: thư mục `docs/de2_kit/hinh/`, giải thích ở mục 8, 9 của file đối chiếu. **Lần nhấn k = cột CC(k+1)** trong hình.

![Giản đồ pipeline toàn chương trình demo8](hinh/hinh_0_toan_chuong_trinh.png)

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

Diễn biến từng lần nhấn: bảng ở bước E phía trên.

**lab6_de2.mif** (sau ≈ 30 lần nhấn): \$1 … \$7 = 00000000, 00000002, 00000008, 0000000A, 0000000B, 0000000C, 0000000E; PC lặp 60 → 64 → 68.

## 6. Gán chân (có sẵn trong `de2_top.qsf`)

Cả 87 phép gán đã được đối chiếu với `DE2_pin_assignments.csv` của kit DE2 (khớp 87 / 87). Bảng từng bit kèm ý nghĩa xem mục 3 của file đối chiếu.

| Tín hiệu | Chân FPGA (thứ tự bit 0, 1, 2, …) |
|---|---|
| KEY[1..0] | KEY[0] = G26, KEY[1] = N23 |
| SW[4..0] | N25, N26, P25, AE14, AF14 |
| LEDR[14..0] | AE23, AF23, AB21, AC22, AD22, AD23, AD21, AC21, AA14, Y13, AA13, AC14, AD15, AE15, AF13 |
| LEDG[8..0] | AE22, AF22, W19, V18, U18, U17, AA20, Y18, Y12 (LEDG[4..7] không dùng, luôn tắt) |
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
