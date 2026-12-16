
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
