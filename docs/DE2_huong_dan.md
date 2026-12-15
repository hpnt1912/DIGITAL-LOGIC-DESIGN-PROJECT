# Nạp CPU lên kit DE2

Project có 2 revision (Project → Revisions):
- `mips_pipeline`: để mô phỏng bằng các file VWF (không gán chân).
- `de2_top`: để nạp kit. Bọc `mips_pipeline` bên trong, chỉ đưa ra 83 chân của nút, công tắc, đèn và LED 7 đoạn.

## Cách dùng trên kit

| Trên kit | Chức năng |
|---|---|
| KEY[0] (nhấn) | reset |
| KEY[1] (mỗi lần nhấn) | chạy 1 chu kỳ clock |
| SW[4..0] | chọn giá trị hiện trên 8 LED 7 đoạn HEX7…HEX0 (hệ 16) |
| LEDR[9..0] | PC |
| LEDR[14..10] | thanh ghi đang được ghi (o_WB_WriteReg) |
| LEDG[0] / [1] / [2] / [3] | Stall / Taken / RegWrite / MemWrite |
| LEDG[8] | sáng khi đang nhấn KEY[1] (clock) |

| SW[4..0] | HEX hiển thị | SW[4..0] | HEX hiển thị |
|---|---|---|---|
| 0 (00000) | PC | 8 (01000) | \$5 |
| 1 (00001) | lệnh ở tầng ID | 9 (01001) | \$6 |
| 2 (00010) | kết quả ALU | 10 (01010) | \$7 |
| 3 (00011) | WB_Data | 11 (01011) | số chu kỳ (o_cycle) |
| 4 (00100) | \$1 | 12 (01100) | địa chỉ ghi RAM |
| 5 (00101) | \$2 | 13 (01101) | dữ liệu ghi RAM |
| 6 (00110) | \$3 | 14 (01110) | ForwardA, ForwardB |
| 7 (00111) | \$4 | 15–31 | 0 |

## Gán chân (đã có sẵn trong `de2_top.qsf`)

| Tín hiệu | Chân FPGA |
|---|---|
| KEY[1..0] | G26, N23 |
| SW[4..0] | N25, N26, P25, AE14, AF14 |
| LEDR[14..0] | AE23, AF23, AB21, AC22, AD22, AD23, AD21, AC21, AA14, Y13, AA13, AC14, AD15, AE15, AF13 |
| LEDG[3..0], LEDG[8] | AE22, AF22, W19, V18, Y12 |
| HEX0[6..0] | AF10, AB12, AC12, AD11, AE11, V14, V13 |
| HEX1[6..0] | V20, V21, W21, Y22, AA24, AA23, AB24 |
| HEX2[6..0] | AB23, V22, AC25, AC26, AB26, AB25, Y24 |
| HEX3[6..0] | Y23, AA25, AA26, Y26, Y25, U22, W24 |
| HEX4[6..0] | U9, U1, U2, T4, R7, R6, T3 |
| HEX5[6..0] | T2, P6, P7, T9, R5, R4, R3 |
| HEX6[6..0] | R2, P4, P3, M2, M3, M5, M4 |
| HEX7[6..0] | L3, L2, L9, L6, L7, P9, N9 |

(Thứ tự chân trong mỗi dòng là bit 0, 1, 2, …)

## Chương trình demo: `mif/lab6_de2.mif`
Lab 06 (24 lệnh) thêm lệnh `beq $0, $0, done` ở địa chỉ 0x60 để CPU dừng tại chỗ khi chạy xong.
Kết quả nằm ở $1 – $7 nên đọc trực tiếp bằng SW = 4 … 10. (Không dùng `test4_de2.mif` để demo vì kết quả nằm ở $8 – $17, kit không hiển thị được.)

## Các bước nạp
0. Chuẩn bị: kit DE2, adapter 9 V, cáp USB. Nếu máy chưa nhận USB-Blaster: Device Manager → Update driver → trỏ tới `C:\altera\13.0sp1\quartus\drivers`.
1. Chép nội dung `mif/lab6_de2.mif` đè lên `mif/program.mif`.
2. Project → Revisions → chọn `de2_top` → Set Current → Processing → Start Compilation (phải biên dịch lại toàn bộ thì ROM mới nhận chương trình mới).
3. Kiểm tra Assignments → Pin Planner: KEY, SW, LEDR, LEDG, HEX0…HEX7 đều có Location.
4. Cắm nguồn và cáp USB vào cổng USB Blaster của kit, gạt RUN/PROG sang RUN, bật nguồn.
5. Tools → Programmer → Hardware Setup chọn USB-Blaster, Mode JTAG → Add File `output_files/de2_top.sof` → tích Program/Configure → Start, chờ Progress 100 %.
6. Reset: giữ KEY[0], nhấn KEY[1] một lần rồi thả KEY[0].
7. Nhấn – thả KEY[1] khoảng 30 lần (mỗi lần 1 chu kỳ), rồi gạt SW để đọc kết quả.

## Kết quả mong đợi (lab6_de2.mif, sau khi chạy xong)

| SW[4..0] | Giá trị | HEX hiển thị |
|---|---|---|
| 4 | \$1 | 00000000 |
| 5 | \$2 | 00000002 |
| 6 | \$3 | 00000008 |
| 7 | \$4 | 0000000A |
| 8 | \$5 | 0000000B |
| 9 | \$6 | 0000000C |
| 10 | \$7 | 0000000E |
| 0 | PC | 00000060 → 00000064 → 00000068 lặp lại |

Khi đã dừng ở vòng `done`, cứ 3 lần nhấn KEY[1] thì LEDG[1] (Taken) sáng 1 lần (flush 2 lệnh của beq).

## Lỗi thường gặp
- Programmer báo "No Hardware" / "Can't access JTAG chain": chưa cài driver, chưa gạt RUN, hoặc kit chưa bật nguồn.
- Nhấn KEY[1] mà không có gì thay đổi: nạp nhầm `.sof` của `mips_pipeline` – kiểm tra lại bước 2.
- Giá trị khác bảng trên: `program.mif` chưa thay hoặc chưa biên dịch lại sau khi thay.

## Gán chân
Toàn bộ 83 phép gán trong `de2_top.qsf` đã được đối chiếu với `DE2_pin_assignments.csv` của kit DE2 (khớp 83/83).

Muốn mô phỏng lại bằng VWF thì chuyển revision về `mips_pipeline` và chép lại `test4_array.mif` (hoặc test cần chạy) vào `program.mif`.
