# Mở rộng tập lệnh theo Lab 06 (CE118)

Lab 06 yêu cầu 14 lệnh. Đồ án đã có 9 lệnh (add, sub, and, or, slt, lw, sw, beq, bne, addi, j),
nên chỉ thêm **5 lệnh**: `nor`, `sll`, `srl`, `andi`, `ori`. Bộ xử lý sau khi mở rộng chạy **16 lệnh**.

| Lệnh | Loại | Opcode / funct | Phép toán |
|---|---|---|---|
| nor | R | 0 / 27hex | rd = ~(rs \| rt) |
| sll | R | 0 / 00hex | rd = rt << shamt |
| srl | R | 0 / 02hex | rd = rt >> shamt (logic, chèn 0) |
| andi | I | 0Chex | rt = rs & ZeroExt(imm) |
| ori | I | 0Dhex | rt = rs \| ZeroExt(imm) |

`andi` và `ori` **mở rộng 0** cho số tức thời (theo MIPS Reference Data), khác `addi`/`lw`/`sw`/nhánh là mở rộng dấu.

## 1. Những khối thay đổi

| Khối | Trạng thái | Nội dung |
|---|---|---|
| `decode_opcode` | sửa | Thêm 2 đường giải mã AND6: `ANDI` (001100), `ORI` (001101) |
| `control_unit` | sửa | Phương trình mới (mục 2), thêm chân ra `ExtOp` |
| `ext16` | **mới** | Mở rộng 16 → 32 bit: ExtOp = 1 mở rộng dấu, ExtOp = 0 mở rộng 0. 16 cổng AND2 + 16 WIRE |
| `id_stage` | sửa | Dùng `ext16` thay `sign_ext`; thêm chân ra `R01…R07` (giá trị $1…$7) |
| `reg_file` | sửa nhẹ | Thêm 7 chân ra `R01…R07` nối theo tên vào các thanh ghi có sẵn (không đổi mạch) |
| `alu_control` | **viết lại** | Thêm ngõ vào `IsR`, ngõ ra `ResSel[1..0]`, `ShDir` (mục 3) |
| `not32` | **mới** | 32 cổng NOT – tạo kết quả nor = NOT(a OR b) |
| `shifter32` | **mới** | Bộ dịch thùng (barrel shifter) 32 bit, dịch trái/phải 0…31 bit (mục 4) |
| `ex_stage` | sửa | Thêm `not32`, `shifter32` và MUX 4:1 chọn kết quả |
| `eq5`, `nz5` | **sửa lỗi** | Quartus không có cổng AND5/OR5 (chỉ có AND2/3/4/6/8/12, OR2/3/4/6/8/12). `eq5` dùng AND6 với 1 ngõ nối VCC; `nz5` dùng 2 cổng OR3 |

**Không đổi:** ALU 32 bit của TV2 (`alu1`, `alu4`, `alu32`), 4 thanh ghi pipeline, forwarding, hazard, branch, `if_stage`, `mem_stage`, `wb_stage`.
Bus điều khiển vẫn **10 bit** nên ID/EX, EX/MEM, MEM/WB giữ nguyên; bảng nối top-level chỉ thêm các chân debug.

`sign_ext` (TV3) vẫn nằm trong project nhưng không còn được dùng.

## 2. Bảng tín hiệu điều khiển mới

Ý nghĩa ALUOp đổi lại để đủ chỗ cho andi/ori mà **không tăng số bit**. Lệnh R nhận biết bằng `RegDst` (= `ctrl[0]`), bit này được đưa thêm vào ALU Control với tên `IsR`.

| ALUOp[1..0] | Ý nghĩa (khi IsR = 0) |
|---|---|
| 00 | cộng (lw, sw, addi) |
| 01 | trừ (beq, bne) |
| 10 | AND (andi) |
| 11 | OR (ori) |

| Lệnh | RegDst [0] | ALUSrc [1] | ALUOp0 [2] | ALUOp1 [3] | Branch [4] | BranchNE [5] | MemRead [6] | MemWrite [7] | MemtoReg [8] | RegWrite [9] | ctrl (hex) | Jump | ExtOp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R (add…srl) | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 201 | 0 | 1 |
| lw | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 342 | 0 | 1 |
| sw | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 082 | 0 | 1 |
| beq | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 014 | 0 | 1 |
| bne | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 024 | 0 | 1 |
| addi | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 202 | 0 | 1 |
| andi | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 20A | 0 | **0** |
| ori | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 20E | 0 | **0** |
| j | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 000 | 1 | 1 |

Phương trình (mỗi tên lệnh là ngõ ra AND6 của `decode_opcode`):

```
RegDst   = R                     ALUOp1   = ANDI + ORI
ALUSrc   = LW + SW + ADDI + ANDI + ORI
ALUOp0   = BEQ + BNE + ORI       ExtOp    = NOT(ANDI + ORI)
RegWrite = R + LW + ADDI + ANDI + ORI
Branch = BEQ, BranchNE = BNE, MemRead = MemtoReg = LW, MemWrite = SW, Jump = J
```

**Lưu ý cho mô phỏng `control_unit`:** giá trị `ctrl` của lệnh R đổi từ 209 thành **201** (ALUOp1 không còn bằng R). File VWF cũ của `control_unit` cần sửa lại giá trị mong đợi.

## 3. ALU Control mới

Ngõ vào: `ALUOp[1..0]`, `F[5..0]` (funct), `IsR` (= RegDst). Ngõ ra:
- `ALUCtrl[2..0]` cho ALU của TV2 (Binvert, Op1, Op0 – không đổi ý nghĩa)
- `ResSel[1..0]` chọn kết quả tầng EX: 00 = ALU, 01 = NOT(ALU) cho nor, 10 = bộ dịch
- `ShDir` = hướng dịch (0 trái, 1 phải)

| Lệnh | IsR | ALUOp | funct | ALUCtrl | ResSel | ShDir |
|---|---|---|---|---|---|---|
| lw, sw, addi | 0 | 00 | x | 010 (cộng) | 00 | x |
| beq, bne | 0 | 01 | x | 110 (trừ) | 00 | x |
| andi | 0 | 10 | x | 000 (AND) | 00 | x |
| ori | 0 | 11 | x | 001 (OR) | 00 | x |
| add | 1 | 00 | 100000 | 010 | 00 | x |
| sub | 1 | 00 | 100010 | 110 | 00 | x |
| and | 1 | 00 | 100100 | 000 | 00 | x |
| or | 1 | 00 | 100101 | 001 | 00 | x |
| slt | 1 | 00 | 101010 | 111 | 00 | x |
| **nor** | 1 | 00 | 100111 | 001 (OR) | **01** | x |
| **sll** | 1 | 00 | 000000 | x | **10** | 0 |
| **srl** | 1 | 00 | 000010 | x | **10** | 1 |

```
ALUCtrl[2] = IsR·F1·F0' + ALUOp0·ALUOp1'
ALUCtrl[1] = IsR·F2'    + IsR'·ALUOp1'
ALUCtrl[0] = IsR·(F0 + F3) + ALUOp1·ALUOp0
ResSel[0]  = IsR·F2·F1·F0        (chỉ nor có 3 bit cuối = 111)
ResSel[1]  = IsR·F5'             (chỉ sll/srl có F5 = 0)
ShDir      = F1
```

Lệnh nop `0x00000000` thực chất là `sll $0, $0, 0`: ghi vào $0 nên vô hại (Register File và Forwarding đều bỏ qua $0).

## 4. Tầng EX sau khi mở rộng

```
             ┌────────┐ ALUr ┌───────┐
 A, B ──────►│ alu32  ├──┬──►│ I0    │
             └────────┘  │   │       │
                         └──►│not32→I1 MUX 4:1 ──► ALU (vào EX/MEM)
 Bfwd (rt) ─►┌──────────┐    │       │   S = ResSel
 shamt ─────►│shifter32 ├───►│ I2    │
 ShDir ─────►└──────────┘    └───────┘
```

- Toán hạng của sll/srl là **rt sau forwarding** (`Bfwd`), số bit dịch là `shamt` = `Imm[10..6]` (bit 10..6 của lệnh).
- `shifter32`: 2 chuỗi, mỗi chuỗi 5 tầng `mux21_32bit` dịch 1, 2, 4, 8, 16 bit (chọn bởi `sh[0]…sh[4]`), một chuỗi dịch trái, một chuỗi dịch phải; MUX cuối chọn theo `dir`. Bit trống được chèn 0 (dây `gb` nối GND). Tổng 11 khối `mux21_32bit`.
- Cờ `Zero` vẫn lấy từ ALU nên beq/bne không bị ảnh hưởng.

Vì sll/srl/nor ghi kết quả ở tầng EX như lệnh R khác, **forwarding và stall hoạt động y như cũ**: kết quả lệnh dịch được forward cho lệnh sau, và `lw` rồi `sll` dùng ngay thanh ghi vừa nạp sẽ stall 1 chu kỳ.

## 5. Chương trình kiểm thử

### 5.1. `mif/lab6_ce118.mif` – đúng chương trình của Lab 06 (24 lệnh)

Mã máy trùng với file dump của MARS (ví dụ `sll $4, $2, 2` = `00022080`, `nor $7, $2, $5` = `00453827`, `srl $7, $7, 3` = `000738C2`).

Chuỗi ghi mong đợi khi `o_WB_RegWrite = 1` (chu kỳ đếm từ lúc lệnh đầu ở IF = 1):

| Chu kỳ | Ghi | | Chu kỳ | Ghi |
|---|---|---|---|---|
| 5 | $1 = 1 | | 15 | $7 = 0x1FFFFFFF; RAM[4] = 8 |
| 6 | $2 = 2 | | 17 | $3 = 8 |
| 7 | $3 = 3 | | 18 | $1 = 0 |
| 8 | $4 = 8 | | 22 | $4 = 10 |
| 9 | $5 = 5 | | 24 | $5 = 11 |
| 10 | $6 = 10 | | 25 | $6 = 12 |
| 11 | $7 = −8 (0xFFFFFFF8) | | 26 | $7 = 13 |
| 12 | $6 = 2 | | 27 | $7 = 14 |

- Chu kỳ 13, 14: `or $0…` và `sub $0…` ghi vào $0 nên không có lần ghi nào (đúng).
- `bne $7, $3, next` **nhảy** (0x1FFFFFFF ≠ 8): bỏ qua 3 lệnh `addi $1/$2/$3`, mất 2 chu kỳ (flush).
- `beq $4, $5, next2` **không nhảy** (10 ≠ 5): chạy tiếp `addi $5, $6`.
- Không có stall. Tổng **27 chu kỳ** = 4 + 21 lệnh thực thi + 2 (một lần nhánh nhảy).
- Giá trị cuối: **$0 = 0, $1 = 0, $2 = 2, $3 = 8, $4 = 10, $5 = 11, $6 = 12, $7 = 14**; RAM[4] = 8.

Trên waveform cho Lab 06: `clk`, `o_PC`, `o_ALU`, `R01` … `R07` (đặt radix Signed Decimal hoặc Hex).

### 5.2. `mif/test6_logic_shift.mif` – kiểm tra kỹ 5 lệnh mới (18 lệnh)

Kiểm tra: andi/ori **mở rộng 0** với số tức thời có bit 15 = 1, nor, dịch 4/16/31 bit, forwarding vào lệnh dịch, load-use với lệnh dịch (1 stall), bne nhảy.

| Chu kỳ | Ghi | Chu kỳ | Ghi |
|---|---|---|---|
| 5 | $t0 = 0xFFFFFFFF | 13 | $s0 = 0x00000F00 |
| 6 | $t1 = 0x0000FFFF (mở rộng dấu sẽ ra 0xFFFFFFFF) | 14 | $s1 = 0x00000FFF; RAM[0] = 0x0000FFFF |
| 7 | $t2 = 0x00008000 | 16 | $s2 = 0x0000FFFF |
| 8 | $t3 = 0xFFFF0000 | 18 | $s3 = 0x00FFFF00 (sau 1 stall) |
| 9 | $t4 = 0x000FFFF0 | 19 | $s4 = 0xFF0000FF |
| 10 | $t5 = 0x0000FFFF | 24 | $s5 = 0x0FF0000F |
| 11 | $t6 = 0x80000000 | | |
| 12 | $t7 = 0x00000001 | | |

`addi $s5, $zero, 99` nằm sau `bne` bị xóa nên **không** xuất hiện trong chuỗi ghi.

## 6. Cách đã kiểm tra

Không có Quartus khi soạn, nên mạch được kiểm tra bằng cách đọc thẳng các file .bdf và mô phỏng ở mức cổng:
- Từng khối mới: `ext16`, `alu_control` (mọi tổ hợp), `not32`, `shifter32` (mọi số bit dịch, cả 2 chiều), `control_unit`, `eq5`, `nz5`.
- Ghép 12 khối theo đúng `docs/ghi_chu/GHEP_TOP_LEVEL.md` rồi chạy cả 8 chương trình (test0–test5, lab6, test6): mọi lần ghi thanh ghi và bộ nhớ **khớp giá trị, thứ tự và số chu kỳ** với mô hình tham chiếu.

Khi mở bằng Quartus vẫn cần: biên dịch, đọc Warning, và mô phỏng VWF lại `control_unit`, `alu_control`, `ext16`, `shifter32` trước khi ghép.
