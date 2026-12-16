# mif – chương trình nạp vào ROM

ROM (`ip/rom256x32.vhd`) luôn đọc **`mif/program.mif`**. Muốn chạy chương trình nào thì chép đè file đó lên `program.mif` rồi biên dịch lại (Start Compilation hoặc Analysis & Synthesis).

## Chương trình mô phỏng (revision `mips_pipeline`, VWF trong `sim/top/`)

| File | Kiểm tra | Kết quả mong đợi |
|---|---|---|
| `test0_nop.mif` | Pipeline thô, không xung đột | `sim/top/README.md` |
| `test1_forwarding.mif` | Forwarding EX/MEM (10) và MEM/WB (01) | 〃 |
| `test2_loaduse.mif` | Load-use: stall 1 chu kỳ | 〃 |
| `test3_branch.mif` | beq/bne nhảy và không nhảy, xóa 2 lệnh | 〃 |
| `test4_array.mif` | Tổng hợp: tổng và max của mảng | 〃 |
| `test5_jump.mif` | j: xóa 1 lệnh | 〃 |
| `test6_logic_shift.mif` | andi, ori, nor, sll, srl | 〃 |
| `lab6_ce118.mif` | Chương trình Lab 06 | R01 … R07 = 0, 2, 8, A, B, C, E |
| `test8_loop.mif` | Vòng lặp: bne/j nhảy lùi, beq nhảy tới | R01 … R07 = 3, 3, 6, 14, 0, 8, 7 |
| `test9_jump2.mif` | Nhảy xa giữa 6 khối lệnh | R01 … R07 = 1, 2, 3, 4, 5, 6, 7 |

## Chương trình nạp kit DE2 (revision `de2_top`)

| File | Nội dung |
|---|---|
| `demo8_de2.mif` | **Chính.** 16 lệnh, đủ 8 trường hợp xung đột. \$1 … \$7 = 5, 3, 8, 8, 3, 7, F |
| `lab6_de2.mif` | Lab 06 + vòng dừng `beq $0, $0, done` |
| `test4_de2.mif` | test4 + vòng dừng (bản cũ, kết quả ở \$8 – \$17 nên không xem được trên kit) |

Hướng dẫn nạp và bảng đối chiếu từng lần nhấn: `docs/de2_kit/`.

## Khác

- `data_zero.mif`: nội dung khởi tạo RAM (toàn 0).
- `program.mif`: bản đang nạp, đổi theo từng lần chạy – không cần commit mỗi lần đổi.
