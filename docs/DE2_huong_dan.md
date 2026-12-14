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

## Các bước nạp
1. Project → Revisions → chọn `de2_top` → Set Current.
2. Chép chương trình cần chạy vào `mif/program.mif`, rồi Processing → Start Compilation.
3. Cắm nguồn và cáp USB vào cổng USB Blaster của kit, gạt RUN/PROG sang RUN, bật nguồn.
4. Tools → Programmer → Hardware Setup chọn USB-Blaster, Mode JTAG → Add File `output_files/de2_top.sof` → tích Program/Configure → Start.
5. Nhấn KEY[0] để reset, nhấn KEY[1] để chạy từng chu kỳ, gạt SW để xem giá trị.

Muốn mô phỏng lại bằng VWF thì chuyển revision về `mips_pipeline`.
