# sim/top – waveform kiểm thử CPU (mips_pipeline)

Mỗi file `.vwf` ứng với một chương trình trong `mif/`. Trong VWF chỉ đặt **ngõ vào**: `clk` chu kỳ 20 ns (cạnh lên đầu tiên ở 10 ns), `reset` = 1 từ 0–20 ns. Các ngõ ra để X, Quartus tự điền khi mô phỏng. Kiểm tra bằng chuỗi `o_WB_RegWrite / o_WB_WriteReg / o_WB_Data` (mọi lần ghi thanh ghi đều đi qua đây), `o_MemWrite / o_MemAddr / o_MemWData`, `o_Stall`, `o_Taken`; riêng lab6 xem thêm `R01..R07`.

## Cách chạy

1. Chép file chương trình cần thử đè lên `mif/program.mif` (ROM nạp file này: `init_file => "mif/program.mif"` trong `ip/rom256x32.vhd`). Ví dụ thử load-use: chép `mif/test2_loaduse.mif` thành `mif/program.mif`.
2. Compile lại toàn bộ (Processing → Start Compilation) để ROM nhận nội dung mới.
3. Mở `sim/top/test2_loaduse.vwf` → Simulation → Run Functional Simulation.
4. So waveform Quartus với ảnh `sim/top/png/<tên test>.png` và bảng bên dưới.

Nếu `o_Instr` toàn 0 suốt thời gian mô phỏng thì trình mô phỏng không tìm thấy file mif: chép thư mục `mif` vào `simulation/qsim/` (thư mục Quartus tạo ra khi mô phỏng) rồi chạy lại.

Lưu ý khi đọc: `o_Instr` là lệnh đang ở tầng ID (IF/ID), nên trễ `o_PC` một chu kỳ. `nop` (0x00000000) là `sll $zero,$zero,0` nên `o_WB_RegWrite` = 1 với thanh ghi `$zero`, đó là bình thường. Thời điểm ghi trong bảng là khoảng `o_WB_RegWrite` = 1 tính theo ns trên waveform (thanh ghi được ghi thật ở cạnh xuống giữa khoảng đó).

Ảnh trong `png/` là waveform **mong đợi** lấy từ mô phỏng mức cổng các file .bdf (không phải ảnh chụp Quartus), dùng để so sánh.

| Test | Số lệnh | Thời gian VWF | Kiểm tra gì |
|---|---|---|---|
| test0_nop | 8 | 400 ns | Không xung đột (có nop chen giữa) |
| test1_forwarding | 16 | 500 ns | Forwarding EX/MEM (10) và MEM/WB (01) |
| test2_loaduse | 13 | 500 ns | Load-use: stall 1 chu kỳ, sw/lw |
| test3_branch | 12 | 800 ns | beq/bne nhảy và không nhảy, xóa 2 lệnh |
| test4_array | 23 | 1500 ns | Vòng lặp mảng: sw/lw, slt, beq, bne, stall |
| test5_jump | 7 | 300 ns | j: xóa 1 lệnh |
| lab6_ce118 | 24 | 700 ns | Chương trình Lab06 ($1..$7, đọc thêm trên R01..R07) |
| test6_logic_shift | 18 | 600 ns | andi, ori, nor, sll, srl |
| test8_loop | 15 | 1000 ns | Vòng lặp: bne nhảy lùi, j nhảy lùi, beq nhảy tới để thoát |
| test9_jump2 | 20 | 600 ns | Nhảy xa giữa 6 khối lệnh (j, beq lùi, bne, j lùi, j) |

## test0_nop

Waveform mong đợi: `png/test0_nop*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 5 | 0x00000005 |
| $t1 (9) | 3 | 0x00000003 |
| $t2 (10) | 8 | 0x00000008 |
| $t3 (11) | 5 | 0x00000005 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 5 (0x00000005) |
| 110–130 ns | 9 ($t1) | 3 (0x00000003) |
| 170–190 ns | 10 ($t2) | 8 (0x00000008) |
| 230–250 ns | 11 ($t3) | 5 (0x00000005) |

**o_Stall = 1:** không có (ns)

**o_Taken = 1 :** không có (ns)

## test1_forwarding

Waveform mong đợi: `png/test1_forwarding*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 5 | 0x00000005 |
| $t1 (9) | 3 | 0x00000003 |
| $t2 (10) | 8 | 0x00000008 |
| $t3 (11) | 5 | 0x00000005 |
| $t4 (12) | 0 | 0x00000000 |
| $t5 (13) | 13 | 0x0000000D |
| $t6 (14) | 1 | 0x00000001 |
| $t7 (15) | 0 | 0x00000000 |
| $s0 (16) | 12 | 0x0000000C |
| $s1 (17) | 12 | 0x0000000C |
| $s2 (18) | 0 | 0x00000000 |
| $s3 (19) | -1 | 0xFFFFFFFF |
| $s4 (20) | 1 | 0x00000001 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 5 (0x00000005) |
| 110–130 ns | 9 ($t1) | 3 (0x00000003) |
| 130–150 ns | 10 ($t2) | 8 (0x00000008) |
| 150–170 ns | 11 ($t3) | 5 (0x00000005) |
| 170–190 ns | 12 ($t4) | 0 (0x00000000) |
| 190–210 ns | 13 ($t5) | 13 (0x0000000D) |
| 210–230 ns | 14 ($t6) | 1 (0x00000001) |
| 230–250 ns | 15 ($t7) | 0 (0x00000000) |
| 250–270 ns | 16 ($s0) | 6 (0x00000006) |
| 270–290 ns | 16 ($s0) | 9 (0x00000009) |
| 290–310 ns | 16 ($s0) | 12 (0x0000000C) |
| 310–330 ns | 17 ($s1) | 12 (0x0000000C) |
| 350–370 ns | 18 ($s2) | 0 (0x00000000) |
| 370–390 ns | 19 ($s3) | -1 (0xFFFFFFFF) |
| 390–410 ns | 20 ($s4) | 1 (0x00000001) |

**o_Stall = 1:** không có (ns)

**o_Taken = 1 :** không có (ns)

## test2_loaduse

Waveform mong đợi: `png/test2_loaduse*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 7 | 0x00000007 |
| $t1 (9) | 7 | 0x00000007 |
| $t2 (10) | 14 | 0x0000000E |
| $t3 (11) | 14 | 0x0000000E |
| $t4 (12) | 14 | 0x0000000E |
| $t5 (13) | 1 | 0x00000001 |
| $t6 (14) | 15 | 0x0000000F |
| $s0 (16) | 7 | 0x00000007 |
| $s1 (17) | 14 | 0x0000000E |
| $s2 (18) | 1 | 0x00000001 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 7 (0x00000007) |
| 130–150 ns | 9 ($t1) | 7 (0x00000007) |
| 170–190 ns | 10 ($t2) | 14 (0x0000000E) |
| 210–230 ns | 11 ($t3) | 14 (0x0000000E) |
| 270–290 ns | 12 ($t4) | 14 (0x0000000E) |
| 290–310 ns | 13 ($t5) | 1 (0x00000001) |
| 310–330 ns | 14 ($t6) | 15 (0x0000000F) |
| 330–350 ns | 16 ($s0) | 7 (0x00000007) |
| 350–370 ns | 17 ($s1) | 14 (0x0000000E) |
| 390–410 ns | 18 ($s2) | 1 (0x00000001) |

**Ghi bộ nhớ (o_MemWrite = 1):**

| Khoảng thời gian | o_MemAddr | o_MemWData |
|---|---|---|
| 90–110 ns | 0 | 7 |
| 170–190 ns | 4 | 14 |
| 230–250 ns | 8 | 14 |

**o_Stall = 1:** 90–110, 170–190, 310–330 (ns)

**o_Taken = 1 :** không có (ns)

## test3_branch

Waveform mong đợi: `png/test3_branch*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 5 | 0x00000005 |
| $t1 (9) | 5 | 0x00000005 |
| $t2 (10) | 10 | 0x0000000A |
| $t5 (13) | 1 | 0x00000001 |
| $t6 (14) | 2 | 0x00000002 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 0 (0x00000000) |
| 110–130 ns | 9 ($t1) | 5 (0x00000005) |
| 130–150 ns | 10 ($t2) | 0 (0x00000000) |
| 150–170 ns | 10 ($t2) | 0 (0x00000000) |
| 170–190 ns | 8 ($t0) | 1 (0x00000001) |
| 250–270 ns | 10 ($t2) | 1 (0x00000001) |
| 270–290 ns | 8 ($t0) | 2 (0x00000002) |
| 350–370 ns | 10 ($t2) | 3 (0x00000003) |
| 370–390 ns | 8 ($t0) | 3 (0x00000003) |
| 450–470 ns | 10 ($t2) | 6 (0x00000006) |
| 470–490 ns | 8 ($t0) | 4 (0x00000004) |
| 550–570 ns | 10 ($t2) | 10 (0x0000000A) |
| 570–590 ns | 8 ($t0) | 5 (0x00000005) |
| 670–690 ns | 13 ($t5) | 1 (0x00000001) |
| 710–730 ns | 14 ($t6) | 2 (0x00000002) |

**o_Stall = 1:** không có (ns)

**o_Taken = 1 :** 150–170, 250–270, 350–370, 450–470, 570–590 (ns) – các lần sau cùng là vòng `done: beq $zero,$zero,done` lặp tại chỗ

## test4_array

Waveform mong đợi: `png/test4_array*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 7 | 0x00000007 |
| $t1 (9) | 20 | 0x00000014 |
| $t2 (10) | 20 | 0x00000014 |
| $t3 (11) | 7 | 0x00000007 |
| $t4 (12) | 0 | 0x00000000 |
| $s0 (16) | 21 | 0x00000015 |
| $s1 (17) | 9 | 0x00000009 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 3 (0x00000003) |
| 130–150 ns | 8 ($t0) | -2 (0xFFFFFFFE) |
| 170–190 ns | 8 ($t0) | 9 (0x00000009) |
| 210–230 ns | 8 ($t0) | 4 (0x00000004) |
| 250–270 ns | 8 ($t0) | 7 (0x00000007) |
| 290–310 ns | 16 ($s0) | 0 (0x00000000) |
| 310–330 ns | 17 ($s1) | 3 (0x00000003) |
| 330–350 ns | 9 ($t1) | 0 (0x00000000) |
| 350–370 ns | 10 ($t2) | 20 (0x00000014) |
| 370–390 ns | 11 ($t3) | 3 (0x00000003) |
| 410–430 ns | 16 ($s0) | 3 (0x00000003) |
| 430–450 ns | 12 ($t4) | 0 (0x00000000) |
| 510–530 ns | 9 ($t1) | 4 (0x00000004) |
| 590–610 ns | 11 ($t3) | -2 (0xFFFFFFFE) |
| 630–650 ns | 16 ($s0) | 1 (0x00000001) |
| 650–670 ns | 12 ($t4) | 0 (0x00000000) |
| 730–750 ns | 9 ($t1) | 8 (0x00000008) |
| 810–830 ns | 11 ($t3) | 9 (0x00000009) |
| 850–870 ns | 16 ($s0) | 10 (0x0000000A) |
| 870–890 ns | 12 ($t4) | 1 (0x00000001) |
| 910–930 ns | 17 ($s1) | 9 (0x00000009) |
| 930–950 ns | 9 ($t1) | 12 (0x0000000C) |
| 1010–1030 ns | 11 ($t3) | 4 (0x00000004) |
| 1050–1070 ns | 16 ($s0) | 14 (0x0000000E) |
| 1070–1090 ns | 12 ($t4) | 0 (0x00000000) |
| 1150–1170 ns | 9 ($t1) | 16 (0x00000010) |
| 1230–1250 ns | 11 ($t3) | 7 (0x00000007) |
| 1270–1290 ns | 16 ($s0) | 21 (0x00000015) |
| 1290–1310 ns | 12 ($t4) | 0 (0x00000000) |
| 1370–1390 ns | 9 ($t1) | 20 (0x00000014) |

**Ghi bộ nhớ (o_MemWrite = 1):**

| Khoảng thời gian | o_MemAddr | o_MemWData |
|---|---|---|
| 90–110 ns | 0 | 3 |
| 130–150 ns | 4 | -2 |
| 170–190 ns | 8 | 9 |
| 210–230 ns | 12 | 4 |
| 250–270 ns | 16 | 7 |
| 1390–1410 ns | 20 | 21 |
| 1410–1430 ns | 24 | 9 |

**o_Stall = 1:** 330–350, 550–570, 770–790, 970–990, 1190–1210 (ns)

**o_Taken = 1 :** 410–430, 490–510, 630–650, 710–730, 910–930, 1050–1070, 1130–1150, 1270–1290 (ns) – các lần sau cùng là vòng `done: beq $zero,$zero,done` lặp tại chỗ

## test5_jump

Waveform mong đợi: `png/test5_jump*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | 1 | 0x00000001 |
| $t1 (9) | 2 | 0x00000002 |
| $t2 (10) | 3 | 0x00000003 |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | 1 (0x00000001) |
| 150–170 ns | 9 ($t1) | 2 (0x00000002) |
| 210–230 ns | 10 ($t2) | 3 (0x00000003) |

**o_Stall = 1:** không có (ns)

**o_Taken = 1 :** không có (ns)

## lab6_ce118

Waveform mong đợi: `png/lab6_ce118*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $at (1) | 0 | 0x00000000 |
| $v0 (2) | 2 | 0x00000002 |
| $v1 (3) | 8 | 0x00000008 |
| $a0 (4) | 10 | 0x0000000A |
| $a1 (5) | 11 | 0x0000000B |
| $a2 (6) | 12 | 0x0000000C |
| $a3 (7) | 14 | 0x0000000E |

Với lab6 các giá trị này cũng hiện trên `R01..R07` sau khi chạy xong.

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 1 ($at) | 1 (0x00000001) |
| 110–130 ns | 2 ($v0) | 2 (0x00000002) |
| 130–150 ns | 3 ($v1) | 3 (0x00000003) |
| 150–170 ns | 4 ($a0) | 8 (0x00000008) |
| 170–190 ns | 5 ($a1) | 5 (0x00000005) |
| 190–210 ns | 6 ($a2) | 10 (0x0000000A) |
| 210–230 ns | 7 ($a3) | -8 (0xFFFFFFF8) |
| 230–250 ns | 6 ($a2) | 2 (0x00000002) |
| 290–310 ns | 7 ($a3) | 536870911 (0x1FFFFFFF) |
| 330–350 ns | 3 ($v1) | 8 (0x00000008) |
| 350–370 ns | 1 ($at) | 0 (0x00000000) |
| 430–450 ns | 4 ($a0) | 10 (0x0000000A) |
| 470–490 ns | 5 ($a1) | 11 (0x0000000B) |
| 490–510 ns | 6 ($a2) | 12 (0x0000000C) |
| 510–530 ns | 7 ($a3) | 13 (0x0000000D) |
| 530–550 ns | 7 ($a3) | 14 (0x0000000E) |

**Ghi bộ nhớ (o_MemWrite = 1):**

| Khoảng thời gian | o_MemAddr | o_MemWData |
|---|---|---|
| 290–310 ns | 4 | 8 |

**o_Stall = 1:** không có (ns)

**o_Taken = 1 :** 330–350 (ns) – các lần sau cùng là vòng `done: beq $zero,$zero,done` lặp tại chỗ

## test6_logic_shift

Waveform mong đợi: `png/test6_logic_shift*.png`

**Giá trị cuối của các thanh ghi** (= lần ghi cuối cùng vào thanh ghi đó trên `o_WB_*`):

| Thanh ghi | Thập phân | Hex |
|---|---|---|
| $t0 (8) | -1 | 0xFFFFFFFF |
| $t1 (9) | 65535 | 0x0000FFFF |
| $t2 (10) | 32768 | 0x00008000 |
| $t3 (11) | -65536 | 0xFFFF0000 |
| $t4 (12) | 1048560 | 0x000FFFF0 |
| $t5 (13) | 65535 | 0x0000FFFF |
| $t6 (14) | -2147483648 | 0x80000000 |
| $t7 (15) | 1 | 0x00000001 |
| $s0 (16) | 3840 | 0x00000F00 |
| $s1 (17) | 4095 | 0x00000FFF |
| $s2 (18) | 65535 | 0x0000FFFF |
| $s3 (19) | 16776960 | 0x00FFFF00 |
| $s4 (20) | -16776961 | 0xFF0000FF |
| $s5 (21) | 267386895 | 0x0FF0000F |

**Các lần ghi thanh ghi (o_WB_RegWrite = 1, bỏ qua $zero):**

| Khoảng thời gian | o_WB_WriteReg | o_WB_Data |
|---|---|---|
| 90–110 ns | 8 ($t0) | -1 (0xFFFFFFFF) |
| 110–130 ns | 9 ($t1) | 65535 (0x0000FFFF) |
| 130–150 ns | 10 ($t2) | 32768 (0x00008000) |
| 150–170 ns | 11 ($t3) | -65536 (0xFFFF0000) |
| 170–190 ns | 12 ($t4) | 1048560 (0x000FFFF0) |
| 190–210 ns | 13 ($t5) | 65535 (0x0000FFFF) |
| 210–230 ns | 14 ($t6) | -2147483648 (0x80000000) |
| 230–250 ns | 15 ($t7) | 1 (0x00000001) |
| 250–270 ns | 16 ($s0) | 3840 (0x00000F00) |
| 270–290 ns | 17 ($s1) | 4095 (0x00000FFF) |
| 310–330 ns | 18 ($s2) | 65535 (0x0000FFFF) |
| 350–370 ns | 19 ($s3) | 16776960 (0x00FFFF00) |
| 370–390 ns | 20 ($s4) | -16776961 (0xFF0000FF) |
| 470–490 ns | 21 ($s5) | 267386895 (0x0FF0000F) |

**Ghi bộ nhớ (o_MemWrite = 1):**

| Khoảng thời gian | o_MemAddr | o_MemWData |
|---|---|---|
| 270–290 ns | 0 | 65535 |

**o_Stall = 1:** 270–290 (ns)

**o_Taken = 1 :** 370–390 (ns) – các lần sau cùng là vòng `done: beq $zero,$zero,done` lặp tại chỗ

## test8_loop – vòng lặp (PC nhảy lùi/nhảy tới)

Chương trình: `mif/test8_loop.mif` · VWF: `sim/top/test8_loop.vwf` (1000 ns) · Ảnh mong đợi: `png/test8_loop.png`

- Vòng 1 (`bne` nhảy lùi): $1 đếm 1 → 3, $3 cộng dồn 0+1+2+3 = 6. Trên `o_PC`: `0C 10 14 18 1C` rồi quay về `0C` (2 lần).
- Vòng 2 (`j` nhảy lùi, `beq` nhảy tới để thoát): $5 đếm ngược 4 → 0, $6 tăng 2 → 8. Trên `o_PC`: `1C 20 24 28 2C` rồi quay về `1C` (4 lần), lần cuối `beq` nhảy tới `30`.
- Kết thúc: $4 = $3 + $6 = 14, $7 = 7. Lệnh bẫy `addi $7,$0,99` ở 0x2C luôn bị xóa, nên R07 không bao giờ bằng 99.

| R01 | R02 | R03 | R04 | R05 | R06 | R07 |
|---|---|---|---|---|---|---|
| 3 | 3 | 6 | 14 | 0 | 8 | 7 |

`o_Taken` = 1 tại 150–170, 250–270 ns (bne), 790–810 ns (beq thoát vòng), sau đó là lệnh dừng `beq $0,$0,halt`. `o_Stall` luôn 0.

## test9_jump2 – nhảy xa giữa các khối

Chương trình: `mif/test9_jump2.mif` · VWF: `sim/top/test9_jump2.vwf` (600 ns) · Ảnh mong đợi: `png/test9_jump2.png`

Code đặt thành 6 khối ở các địa chỉ cách xa nhau, chạy theo thứ tự 00 → 80 → 40 → C0 → 20 → E0, mỗi khối ghi một thanh ghi rồi nhảy bằng một loại lệnh khác nhau:

| Khối | Ghi | Nhảy bằng | o_PC thấy trên waveform |
|---|---|---|---|
| 0x00 | $1 = 1 | `j` tới 0x80 | 00 04 08 → **80** |
| 0x80 | $2 = 2 | `beq` lùi về 0x40 | 80 84 88 8C → **40** |
| 0x40 | $3 = 3 | `bne` tới 0xC0 | 40 44 48 4C → **C0** |
| 0xC0 | $6 = 6 | `j` lùi về 0x20 | C0 C4 C8 → **20** |
| 0x20 | $4 = 4, $5 = 5 | `j` tới 0xE0 | 20 24 28 2C → **E0** |
| 0xE0 | $7 = 7 | dừng | E0 E4 E8 EC E4 … |

Sau mỗi lệnh nhảy đều có lệnh bẫy `addi $7,$0,99`; nếu xóa lệnh sai thì R07 sẽ thành 99. Kết quả đúng: R01..R07 = 1, 2, 3, 4, 5, 6, 7 (thứ tự ghi: $1, $2, $3, $6, $4, $5, $7).
