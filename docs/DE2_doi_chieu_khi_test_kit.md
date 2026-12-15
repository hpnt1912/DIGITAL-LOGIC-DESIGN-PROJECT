# Đối chiếu khi test kit DE2 – CPU MIPS pipeline 5 tầng

File này để **mở song song khi bấm kit**. Mỗi lần nhấn KEY[1] bạn so giá trị trên kit với bảng ở mục 6, đồng thời đọc mục 7 để hiểu **tại sao** kit hiện như vậy.

Chương trình dùng: `mif/demo8_de2.mif` – 16 lệnh, chạy đủ **8 trường hợp xung đột** mà bộ xử lý tự xử lý bằng phần cứng.
Cách nạp: xem `docs/DE2_huong_dan.md`.

**Mục lục**
0. **Quy trình thao tác đầy đủ trên kit (làm theo từng bước)**
1. Kit chạy như thế nào và tại sao làm như vậy
2. Sơ đồ khối `de2_top`
3. Bảng chân đầy đủ (input / output, từng bit)
4. Cách đọc giá trị trên kit
5. Chương trình demo8_de2 và 8 trường hợp
6. Bảng đối chiếu từng lần nhấn KEY[1]
7. Giải thích từng lần nhấn – tại sao kit hiện như vậy
8. Giản đồ pipeline (hình CC1, CC2 … như báo cáo)
9. Giải thích từng trường hợp xung đột trên kit
10. Bảng tự kiểm tra kết quả cuối
11. Kit ra sai thì sai ở đâu (bảng chẩn đoán)
12. Lỗi khi nạp / hiển thị
13. Chương trình phụ lab6_de2

Quy ước: **o_cycle** là số hiện trên HEX khi gạt SW = 11. Sau khi reset, mỗi lần nhấn rồi thả KEY[1] thì o_cycle tăng 1, nên **o_cycle = số lần đã nhấn KEY[1]**. Bảng giá trị được tính bằng mô hình chu kỳ của chính mạch này; mô hình đã chạy lại 8 chương trình test và khớp 100 % với kết quả mô phỏng trên Quartus (tổng chu kỳ, chu kỳ stall, chu kỳ nhảy, giá trị ghi). Mô hình nằm ở `sim/model/pipe_model.py` (chạy: `python sim/model/pipe_model.py mif/demo8_de2.mif 25`).

---

## 0. Quy trình thao tác đầy đủ trên kit (làm theo từng bước)

### 0.1 Ba quy tắc cần nhớ trước khi bấm

| Quy tắc | Tại sao |
|---|---|
| **Chỉ KEY[1] làm CPU chạy.** Gạt SW bao nhiêu lần cũng được, không ảnh hưởng chương trình. | SW chỉ nối vào chân chọn của MUX hiển thị trong `de2_top`, không đi vào CPU. Vì vậy sau mỗi lần nhấn có thể gạt SW qua nhiều vị trí để xem nhiều giá trị của **cùng một chu kỳ**. |
| **Nhấn rồi thả hẳn KEY[1], sau đó mới đọc.** | Nhấn là cạnh lên: PC, thanh ghi pipeline và o_cycle cập nhật. Thả là cạnh xuống: Register File mới ghi, ROM mới chốt lệnh. Đọc lúc đang giữ nút thì \$1 … \$7 chưa đổi. |
| **Không chạm KEY[0] khi đang chạy.** | KEY[0] là reset: PC, pipeline, o_cycle, \$1 … \$7 về 0, phải chạy lại từ đầu. |

### 0.2 Cách đọc địa chỉ ↔ dòng trong file `.mif`

File `.mif` đánh số theo **ô nhớ** (mỗi ô 1 lệnh 32 bit), còn PC đếm theo **byte** (mỗi lệnh 4 byte). Vì vậy:

> **ô trong .mif = PC ÷ 4**, và **dòng trong file `demo8_de2.mif` = 12 + ô** (ô đổi sang thập phân; 11 dòng đầu là chú thích và khai báo).

| PC (SW 0) | Ô trong .mif | Dòng | Lệnh | PC (SW 0) | Ô trong .mif | Dòng | Lệnh |
|---|---|---|---|---|---|---|---|
| 00 | 00 | 12 | `addi $1, $0, 5` | 20 | 08 | 20 | `addi $4, $0, 0xAA` (bị nhảy qua) |
| 04 | 01 | 13 | `addi $2, $0, 3` | 24 | 09 | 21 | `beq $5, $2, 3` |
| 08 | 02 | 14 | `add $3, $1, $2` | 28 | 0A | 22 | `addi $2, $0, 0xEE` (bị xóa) |
| 0C | 03 | 15 | `sw $3, 0($0)` | 2C | 0B | 23 | `addi $4, $0, 0xDD` (bị xóa) |
| 10 | 04 | 16 | `lw $4, 0($0)` | 30 | 0C | 24 | `addi $1, $0, 0xCC` (bị nhảy qua) |
| 14 | 05 | 17 | `sub $5, $4, $1` | 34 | 0D | 25 | `addi $6, $5, 4` |
| 18 | 06 | 18 | `j 0x24` | 38 | 0E | 26 | `or $7, $6, $3` |
| 1C | 07 | 19 | `addi $1, $0, 0xFF` (bị xóa) | 3C | 0F | 27 | `done: beq $0, $0, done` |

Mã máy hiện ở SW 1 cũng chính là cột thứ hai của dòng đó trong file `.mif` (ví dụ SW 1 = 00812822 là dòng 17).

### 0.3 Chuẩn bị (sau khi Programmer báo 100 %)

| Bước | Thao tác | Phải thấy | Tại sao |
|---|---|---|---|
| C1 | Gạt **SW4 … SW0 xuống hết** (SW = 0). SW5 – SW17 để tùy ý. | HEX hiện PC | SW = 0 chọn PC, là giá trị dễ theo dõi nhất. Các SW từ 5 trở lên không được dùng. |
| C2 | Chưa nhấn gì. | Đèn và HEX đứng yên | CPU chỉ chạy khi có cạnh clock từ KEY[1]; nạp xong kit đứng chờ. |
| C3 | **Giữ KEY[0]** (không thả). | – | Bật reset = 1: PC, 4 thanh ghi pipeline, bộ đếm o_cycle và Register File bị xóa. |
| C4 | Trong lúc vẫn giữ KEY[0]: **nhấn rồi thả KEY[1] một lần**. | LEDG[8] chớp | ROM là bộ nhớ đồng bộ: phải có 1 cạnh xuống thì ROM mới chốt địa chỉ 0 và đưa lệnh đầu tiên (dòng 12) ra. Giống waveform mô phỏng: reset = 1 trong 2 chu kỳ đầu. |
| C5 | **Thả KEY[0].** | – | Kết thúc reset; CPU ở chu kỳ 1. |
| C6 | Gạt SW = 11 (`01011`). | 00000000 | o_cycle = 0: chưa nhấn lần nào sau reset. |
| C7 | Gạt SW = 0 (`00000`). | 00000000 | PC = 0: IF đang đọc ô 00 (dòng 12). |
| C8 | Gạt SW = 4 (`00100`) … 10 (`01010`). | 00000000 | \$1 … \$7 = 0 sau reset. Nếu có số khác 0 thì reset chưa ăn, làm lại C3 – C5. |

### 0.4 Chạy từng lần nhấn

Mỗi lần nhấn ứng với một cột trong giản đồ: **lần nhấn k = cột CC(k+1)**. Hình toàn chương trình ở mục 8.2; hình chi tiết: lần 4 – 5 → *hinh_1_forwarding*, lần 6 – 8 → *hinh_2_stall*, lần 8 – 9 → *hinh_3_jump*, lần 10 – 12 → *hinh_4_beq*, lần 15 – 20 → *hinh_5_vong_done* (mục 9).

Mỗi lần: **nhấn – thả KEY[1] một lần**, rồi gạt SW theo thứ tự ghi trong bảng (số trong ngoặc là SW4 … SW0). Nếu muốn chắc không nhấn nhầm, gạt SW = 11 (`01011`): HEX phải bằng số lần đã nhấn.

**Lần nhấn 1 → o_cycle 1**
- Lệnh: ô 00 · dòng 12 · `addi $1, $0, 5` vừa vào **ID**.
- SW 1 (`00001`) → **20010005**. SW 0 (`00000`) → **00000004**.
- Tại sao: lúc nhấn, IF/ID nhận lệnh IF vừa đọc (dòng 12), PC tăng 4 để IF đọc ô 01 (dòng 13).

**Lần nhấn 2 → o_cycle 2**
- Lệnh: dòng 12 `addi $1` ở **EX**; dòng 13 `addi $2` ở ID.
- SW 2 (`00010`) → **00000005**. SW 1 → **20020003**.
- Tại sao: ALU tính \$0 + 5 = 5. Kết quả chưa vào \$1 vì còn phải qua MEM, WB: SW 4 vẫn = 0.

**Lần nhấn 3 → o_cycle 3**
- Lệnh: dòng 13 `addi $2` ở EX; dòng 14 `add` ở ID.
- SW 2 → **00000003**. SW 1 → **00221820**. **LEDG[2] sáng.**
- Tại sao LEDG[2] sáng mà \$1 … \$7 vẫn 0: lệnh đang ở WB là nop (00000000 có sẵn trong IF/ID lúc reset). nop là lệnh R nên RegWrite = 1, nhưng nó ghi vào \$0.

**Lần nhấn 4 → o_cycle 4 · TH4 + TH5**
- Lệnh: dòng 14 `add $3, $1, $2` ở **EX**; dòng 12 `addi $1` ở WB.
- SW 14 (`01110`) → **6**. SW 2 → **00000008**. SW 4 (`00100`) → **00000005**.
- Tại sao: add đọc thanh ghi ở lần nhấn 3, lúc đó \$1 và \$2 chưa được ghi. Forwarding unit lấy \$1 từ MEM/WB (ForwardA = 01, vì dòng 12 đã tới WB) và \$2 từ EX/MEM (ForwardB = 10, vì dòng 13 đang ở MEM). 01·4 + 10 = 6, ALU = 5 + 3 = 8. Cùng chu kỳ, dòng 12 ghi xong \$1 = 5.

**Lần nhấn 5 → o_cycle 5 · TH4**
- Lệnh: dòng 15 `sw $3, 0($0)` ở EX; dòng 13 ở WB.
- SW 14 → **2**. SW 5 (`00101`) → **00000003**.
- Tại sao: dữ liệu sw cần ghi là \$3, do dòng 14 vừa tính xong (đang ở MEM), nên ForwardB = 10. Forwarding dùng được cả cho dữ liệu ghi bộ nhớ, không chỉ cho phép tính.

**Lần nhấn 6 → o_cycle 6 · TH6 (phát hiện) + TH1**
- Lệnh: dòng 16 `lw $4` ở EX; dòng 17 `sub $5, $4, $1` ở ID; dòng 15 `sw` ở MEM; dòng 14 ở WB.
- **LEDG[0] sáng** (Stall). **LEDG[3] sáng** (MemWrite).
- SW 1 → **00812822**. SW 12 (`01100`) → **00000000**. SW 13 (`01101`) → **00000008**. SW 6 (`00110`) → **00000008**.
- Tại sao: sub cần \$4 mà lw chỉ có \$4 sau khi đọc RAM ở MEM, quá muộn để forward, nên Hazard unit bật Stall. Cùng lúc sw ghi RAM[0] = 8 trong khi IF vẫn đọc ROM (TH1: hai bộ nhớ riêng nên không tranh nhau). \$3 = 8 vừa được ghi.

**Lần nhấn 7 → o_cycle 7 · TH6 (kết quả)**
- Lệnh: dòng 17 `sub` **vẫn ở ID**; EX là bubble; dòng 16 `lw` ở MEM.
- SW 0 → **00000018** (giống lần 6). SW 1 → **00812822** (giống lần 6). LEDG[0] tắt.
- Tại sao: PCWrite = 0 nên PC đứng yên, IF/ID giữ sub, ID/EX bị xóa phần điều khiển thành bubble. Đây là 1 chu kỳ chờ. SW 14 có thể hiện 8: bubble còn giữ Rs = 4 của sub, nhưng nó không ghi gì nên không ảnh hưởng.

**Lần nhấn 8 → o_cycle 8 · TH5 + TH8 (phát hiện)**
- Lệnh: dòng 17 `sub` ở EX; dòng 18 `j 0x24` ở **ID**; dòng 19 đang ở IF; dòng 16 `lw` ở WB.
- SW 14 → **4**. SW 2 → **00000003**. SW 7 (`00111`) → **00000008**. SW 1 → **08000009**. SW 0 → **0000001C**.
- Tại sao: lw đã tới WB nên \$4 = 8 đi vào sub qua MEM/WB (ForwardA = 01): 8 − 5 = 3. j được nhận ra ngay ở ID vì địa chỉ đích nằm sẵn trong lệnh. Lúc này IF đã lỡ nạp dòng 19 (`addi $1, 0xFF`).

**Lần nhấn 9 → o_cycle 9 · TH8 (kết quả)**
- SW 0 → **00000024**: nhảy tới ô 09 (dòng 21). **Không** qua 20 (dòng 20 bị nhảy qua).
- SW 1 → **00000000**: dòng 19 đã bị xóa thành nop. LEDG[2] tắt (bubble của stall đang ở WB).
- Tại sao: IFID_Flush = Jump · Stall′ = 1 xóa IF/ID; MUX Jump chọn JTarget. Chỉ mất 1 chu kỳ.

**Lần nhấn 10 → o_cycle 10 · TH2**
- Lệnh: dòng 21 `beq $5, $2, 3` ở ID; dòng 17 `sub` ở WB.
- SW 1 → **10A20003**. SW 8 (`01000`) → **00000003**.
- Tại sao: sub ghi \$5 ở nửa đầu chu kỳ (cạnh xuống), beq đọc \$5 ở nửa sau, nên nhận ngay 3. sub cách beq 3 vị trí (sub, j, nop, beq) nên không có đường forward nào; chỉ TH2 giúp được.

**Lần nhấn 11 → o_cycle 11 · TH7 (phát hiện) + TH3**
- Lệnh: dòng 21 `beq` ở **EX**; dòng 22 ở ID; dòng 23 ở IF.
- **LEDG[1] sáng** (Taken). SW 2 → **00000000**. SW 1 → **200200EE**. SW 0 → **0000002C**.
- Tại sao: ALU tính 3 − 3 = 0, Zero = 1, Branch = 1 nên Taken = 1. Cùng chu kỳ, add32 tính đích 0x28 + 3 × 4 = 0x34 và incre32 tính 0x2C + 4 = 0x30 (TH3: 3 bộ cộng riêng). Dòng 22 và 23 đã được nạp theo dự đoán "không nhảy", giờ phải xóa.

**Lần nhấn 12 → o_cycle 12 · TH7 (kết quả)**
- SW 0 → **00000034**: tới ô 0D (dòng 25); **không** qua 30 (dòng 24 bị nhảy qua).
- SW 1 → **00000000**; EX là bubble: dòng 22 và 23 đã bị xóa. Mất 2 chu kỳ.

**Lần nhấn 13 → o_cycle 13**
- SW 1 → **20A60004** (dòng 25 `addi $6, $5, 4` ở ID). LEDG[2] tắt: beq đang ở WB, beq không ghi thanh ghi.

**Lần nhấn 14 → o_cycle 14**
- SW 2 → **00000007** (dòng 25 ở EX: 3 + 4). SW 1 → **00C33825** (dòng 26 `or` ở ID).

**Lần nhấn 15 → o_cycle 15 · TH4**
- Lệnh: dòng 26 `or $7, $6, $3` ở EX; dòng 25 ở MEM; dòng 27 `done` ở ID.
- SW 14 → **8**. SW 2 → **0000000F**. SW 1 → **1000FFFF**.
- Tại sao: \$6 do dòng 25 vừa tính, đang ở MEM, nên ForwardA = 10: 7 OR 8 = F.

**Lần nhấn 16 → o_cycle 16**
- **LEDG[1] sáng**: dòng 27 `done` ở EX nhảy về chính nó. SW 9 (`01001`) → **00000007**.

**Lần nhấn 17 → o_cycle 17 · chương trình xong**
- SW 10 (`01010`) → **0000000F**: dòng 26 ghi \$7, đây là lần ghi cuối. SW 0 → **0000003C**.

**Lần nhấn 18, 19, 20 … → vòng `done`**
- SW 0 lặp **40 → 44 → 3C**; LEDG[1] sáng ở o_cycle 19, 22, 25 … (cứ 3 lần nhấn 1 lần).
- Tại sao: mỗi vòng, `done` (dòng 27) đi IF → ID → EX rồi nhảy, xóa 2 nop ở ô 10, 11 (PC 40, 44). \$1 … \$7 không đổi nữa.

### 0.5 Kiểm tra kết quả cuối (sau ≥ 20 lần nhấn)

| Gạt SW | SW4 … SW0 | Phải thấy | Do dòng nào ghi |
|---|---|---|---|
| 4 | 00100 | 00000005 | \$1 – dòng 12 |
| 5 | 00101 | 00000003 | \$2 – dòng 13 |
| 6 | 00110 | 00000008 | \$3 – dòng 14 |
| 7 | 00111 | 00000008 | \$4 – dòng 16 (lw đọc RAM[0] do dòng 15 ghi) |
| 8 | 01000 | 00000003 | \$5 – dòng 17 |
| 9 | 01001 | 00000007 | \$6 – dòng 25 |
| 10 | 01010 | 0000000F | \$7 – dòng 26 |

Có giá trị FF, AA, EE, DD, CC hoặc FFFFFFFB → tra mục 11. Ví dụ \$1 = FF nghĩa là dòng 19 đã chạy, tức flush khi gặp j bị hỏng.

### 0.6 Chạy lại / quay video

- **Chạy lại từ đầu:** làm lại C3 – C5. Register File cũng bị xóa, nên \$1 … \$7 về 0. RAM không bị xóa (RAM[0] vẫn 8), nhưng không sao vì dòng 15 ghi lại RAM[0] trước khi dòng 16 đọc.
- **Quay video (khoảng 2 phút):** quay 4 đoạn:
  1. Lần nhấn 4 với SW 14 = 6 (forwarding 2 nguồn).
  2. Lần 6 → 7: LEDG[0] sáng, PC đứng ở 18 (stall).
  3. Lần 8 → 9: PC 1C → 24 (j).
  4. Lần 11 → 12: LEDG[1] sáng, PC 2C → 34 (beq).

  Cuối video gạt SW 4 → 10 để đọc kết quả.
- **Chạy nhanh để chỉ xem kết quả:** reset (C3 – C5), nhấn KEY[1] 20 lần, rồi làm mục 0.5.

---

## 1. Kit chạy như thế nào và tại sao làm như vậy

| Cách làm | Tại sao |
|---|---|
| **Clock bấm tay bằng KEY[1]**, không dùng CLOCK_50 | Ở 50 MHz, chương trình 20 chu kỳ chạy xong trong 0,4 µs – mắt không thấy gì. Bấm tay: mỗi lần nhấn – thả là **đúng 1 chu kỳ**, nên quan sát được từng bước của pipeline. Nút KEY trên DE2 đã có mạch chống dội (Schmitt trigger), nhấn 1 lần chỉ ra 1 xung. Fmax 45,98 MHz cũng không còn ảnh hưởng. |
| **clk = NOT KEY[1], reset = NOT KEY[0]** | Nút KEY trên DE2 ra mức **1 khi thả, 0 khi nhấn** (tích cực mức thấp). CPU cần clk = 1 và reset = 1 khi nhấn, nên phải đảo. |
| **Nhấn = cạnh lên, thả = cạnh xuống** | Mạch dùng cả 2 cạnh clock. Lúc **nhấn** (cạnh lên): PC và 4 thanh ghi pipeline IF/ID, ID/EX, EX/MEM, MEM/WB nhận giá trị mới, bộ đếm o_cycle tăng 1. Lúc **thả** (cạnh xuống, clk_n lên): Register File ghi kết quả của lệnh ở WB, ROM chốt địa chỉ lệnh, RAM chốt địa chỉ/ghi dữ liệu. → **Luôn đọc giá trị sau khi đã thả KEY[1]**; nếu đang giữ nút, \$1 … \$7 chưa được cập nhật. |
| **Reset: giữ KEY[0], nhấn – thả KEY[1] một lần, rồi thả KEY[0]** | ROM là bộ nhớ đồng bộ, chỉ ra lệnh sau một cạnh xuống. Lần nhấn – thả trong lúc reset giúp ROM chốt địa chỉ 0, đúng như trên waveform (reset = 1 trong 2 chu kỳ đầu). Sau đó o_cycle = 0, PC = 0. |
| **Khối `de2_top` bọc `mips_pipeline`** | `mips_pipeline` có 440 chân quan sát (R01 – R07 đã 224 chân) – kit không đủ chân. `de2_top` gom còn **87 chân**: 2 nút, 5 công tắc, 15 đèn đỏ, 9 đèn xanh, 8 LED 7 đoạn × 7 đoạn. |
| **SW[4..0] chọn 1 trong 15 giá trị 32 bit** | 8 LED 7 đoạn chỉ hiện được 32 bit (8 số hex) một lúc, nên dùng MUX 32-1 (`mux32_32`, chân sel = SW) chọn giá trị cần xem: PC, lệnh, ALU, WB_Data, \$1 – \$7, o_cycle, địa chỉ/dữ liệu ghi RAM, ForwardA/B. |
| **8 khối hex7seg** | Mỗi khối đổi 4 bit thành 7 đoạn của một chữ số hex (0 – F). LED 7 đoạn trên DE2 **sáng ở mức 0**, hex7seg xuất đúng mức này. |
| **Chương trình kết thúc bằng `beq $0, $0, done`** | Nhảy về chính nó → CPU đứng yên, kết quả đứng yên để đọc. Nếu không có lệnh này, PC chạy qua vùng lệnh 0 (nop), hết 256 ô ROM thì quay về 0 và chạy lại chương trình, giá trị đang đọc sẽ đổi. |
| **Kết quả đặt ở \$1 – \$7** | Kit chỉ xem được \$1 – \$7 (SW = 4 … 10). Vì vậy demo8 chỉ dùng \$1 – \$7; test4 dùng \$8 – \$17 nên không dùng để demo. |

---

## 2. Sơ đồ khối `de2_top`

```
                      ┌──────────────────────────────────────────────┐
 KEY[1] ──NOT── clk ──┤clk                                    o_PC ├──────────────── LEDR[9..0]
 KEY[0] ──NOT── rst ──┤reset                        o_WB_WriteReg ├──────────────── LEDR[14..10]
        clk ─────────────────────────────────────────────────────────────────────── LEDG[8]
                      │                       o_Stall / o_Taken ├──────────────── LEDG[0] / LEDG[1]
                      │           mips_pipeline o_WB_RegWrite    ├──────────────── LEDG[2]
                      │                          o_MemWrite      ├──────────────── LEDG[3]
                      │                                          │
                      │  o_PC, o_Instr, o_ALU, o_WB_Data,        │   15 bus 32 bit  ┌───────────┐ D[31..0] ┌──────────┐
                      │  R01 … R07, o_cycle, o_MemAddr,          ├─────────────────►│ mux32_32  ├─────────►│8×hex7seg ├─► HEX7 … HEX0
                      │  o_MemWData, o_FwdA, o_FwdB              │                  │ sel = SW  │          └──────────┘
                      └──────────────────────────────────────────┘                  └───────────┘
                                                                     SW[4..0] ────────────┘
```

Các ngõ vào MUX còn trống (16 – 31) nối hằng 0 (`const0`). Bus ngắn hơn 32 bit được thêm 0 ở phía trên (ví dụ PC 10 bit → `00000` + PC).

---

## 3. Bảng chân đầy đủ (lấy từ `de2_top.qsf`)

Cả 87 phép gán đã được đối chiếu với file `DE2_pin_assignments.csv` của kit DE2: **khớp 87 / 87**. CLOCK_50 (PIN_N2) không dùng.

### 3.1 Ngõ vào (INPUT) – 7 chân

| Chân de2_top | Chân FPGA | Thiết bị trên kit | Nối vào mips_pipeline | Ý nghĩa |
|---|---|---|---|---|
| KEY[0] | PIN_G26 | Nút nhấn KEY0 (thả = 1, nhấn = 0) | qua NOT → `reset` | Nhấn = reset (reset = 1) |
| KEY[1] | PIN_N23 | Nút nhấn KEY1 (thả = 1, nhấn = 0) | qua NOT → `clk` | Nhấn = cạnh lên, thả = cạnh xuống |
| SW[0] | PIN_N25 | Công tắc gạt SW0 (gạt lên = 1) | `sel[0]` của MUX 32-1 (trong de2_top) | Bit 0 của số chọn giá trị hiển thị |
| SW[1] | PIN_N26 | Công tắc gạt SW1 (gạt lên = 1) | `sel[1]` của MUX 32-1 (trong de2_top) | Bit 1 của số chọn giá trị hiển thị |
| SW[2] | PIN_P25 | Công tắc gạt SW2 (gạt lên = 1) | `sel[2]` của MUX 32-1 (trong de2_top) | Bit 2 của số chọn giá trị hiển thị |
| SW[3] | PIN_AE14 | Công tắc gạt SW3 (gạt lên = 1) | `sel[3]` của MUX 32-1 (trong de2_top) | Bit 3 của số chọn giá trị hiển thị |
| SW[4] | PIN_AF14 | Công tắc gạt SW4 (gạt lên = 1) | `sel[4]` của MUX 32-1 (trong de2_top) | Bit 4 của số chọn giá trị hiển thị |

### 3.2 Ngõ ra đèn LED (OUTPUT) – 24 chân

| Chân de2_top | Chân FPGA | Thiết bị trên kit | Lấy từ | Ý nghĩa |
|---|---|---|---|---|
| LEDR[0] | PIN_AE23 | Đèn đỏ LEDR0 | `o_PC[0]` | Bit 0 của PC (tầng IF) |
| LEDR[1] | PIN_AF23 | Đèn đỏ LEDR1 | `o_PC[1]` | Bit 1 của PC (tầng IF) |
| LEDR[2] | PIN_AB21 | Đèn đỏ LEDR2 | `o_PC[2]` | Bit 2 của PC (tầng IF) |
| LEDR[3] | PIN_AC22 | Đèn đỏ LEDR3 | `o_PC[3]` | Bit 3 của PC (tầng IF) |
| LEDR[4] | PIN_AD22 | Đèn đỏ LEDR4 | `o_PC[4]` | Bit 4 của PC (tầng IF) |
| LEDR[5] | PIN_AD23 | Đèn đỏ LEDR5 | `o_PC[5]` | Bit 5 của PC (tầng IF) |
| LEDR[6] | PIN_AD21 | Đèn đỏ LEDR6 | `o_PC[6]` | Bit 6 của PC (tầng IF) |
| LEDR[7] | PIN_AC21 | Đèn đỏ LEDR7 | `o_PC[7]` | Bit 7 của PC (tầng IF) |
| LEDR[8] | PIN_AA14 | Đèn đỏ LEDR8 | `o_PC[8]` | Bit 8 của PC (tầng IF) |
| LEDR[9] | PIN_Y13 | Đèn đỏ LEDR9 | `o_PC[9]` | Bit 9 của PC (tầng IF) |
| LEDR[10] | PIN_AA13 | Đèn đỏ LEDR10 | `o_WB_WriteReg[0]` | Bit 0 của số thanh ghi đang được ghi ở WB |
| LEDR[11] | PIN_AC14 | Đèn đỏ LEDR11 | `o_WB_WriteReg[1]` | Bit 1 của số thanh ghi đang được ghi ở WB |
| LEDR[12] | PIN_AD15 | Đèn đỏ LEDR12 | `o_WB_WriteReg[2]` | Bit 2 của số thanh ghi đang được ghi ở WB |
| LEDR[13] | PIN_AE15 | Đèn đỏ LEDR13 | `o_WB_WriteReg[3]` | Bit 3 của số thanh ghi đang được ghi ở WB |
| LEDR[14] | PIN_AF13 | Đèn đỏ LEDR14 | `o_WB_WriteReg[4]` | Bit 4 của số thanh ghi đang được ghi ở WB |
| LEDG[0] | PIN_AE22 | Đèn xanh LEDG0 | `o_Stall` | Sáng = chu kỳ này có stall load-use (TH6) |
| LEDG[1] | PIN_AF22 | Đèn xanh LEDG1 | `o_Taken` | Sáng = beq/bne ở EX đang nhảy (TH7) |
| LEDG[2] | PIN_W19 | Đèn xanh LEDG2 | `o_WB_RegWrite` | Sáng = lệnh ở WB có ghi thanh ghi |
| LEDG[3] | PIN_V18 | Đèn xanh LEDG3 | `o_MemWrite` | Sáng = lệnh ở MEM đang ghi RAM (sw) |
| LEDG[4] – LEDG[7] | PIN_U18, PIN_U17, PIN_AA20, PIN_Y18 | Đèn xanh LEDG4 – LEDG7 | không nối (Quartus nối GND) | Luôn tắt. Phải có trong chân `LEDG[8..0]` vì một top-level chỉ được có 1 cổng tên LEDG |
| LEDG[8] | PIN_Y12 | Đèn xanh LEDG8 (đứng riêng, giữa HEX3 và HEX4) | `clk` | Sáng trong lúc đang giữ KEY1 |

### 3.3 Ngõ ra LED 7 đoạn (OUTPUT) – 56 chân

Mỗi HEXk[6..0] nối với ngõ `seg[6..0]` của một khối hex7seg; HEX0 hiện 4 bit thấp nhất D[3..0], HEX7 hiện 4 bit cao nhất D[31..28].

```
      ─ 0 ─          (a)
    5│     │1      (f)   (b)
      ─ 6 ─          (g)
    4│     │2      (e)   (c)
      ─ 3 ─          (d)
```

| Đoạn | Vị trí | HEX0 | HEX1 | HEX2 | HEX3 | HEX4 | HEX5 | HEX6 | HEX7 |
|---|---|---|---|---|---|---|---|---|---|
| [0] | a – ngang trên | AF10 | V20 | AB23 | Y23 | U9 | T2 | R2 | L3 |
| [1] | b – dọc phải trên | AB12 | V21 | V22 | AA25 | U1 | P6 | P4 | L2 |
| [2] | c – dọc phải dưới | AC12 | W21 | AC25 | AA26 | U2 | P7 | P3 | L9 |
| [3] | d – ngang dưới | AD11 | Y22 | AC26 | Y26 | T4 | T9 | M2 | L6 |
| [4] | e – dọc trái dưới | AE11 | AA24 | AB26 | Y25 | R7 | R5 | M3 | L7 |
| [5] | f – dọc trái trên | V14 | AA23 | AB25 | U22 | R6 | R4 | M5 | P9 |
| [6] | g – ngang giữa | V13 | AB24 | Y24 | W24 | T3 | R3 | M4 | N9 |

| HEX | Hiện bit | | HEX | Hiện bit |
|---|---|---|---|---|
| HEX0 | D[3..0] | | HEX4 | D[19..16] |
| HEX1 | D[7..4] | | HEX5 | D[23..20] |
| HEX2 | D[11..8] | | HEX6 | D[27..24] |
| HEX3 | D[15..12] | | HEX7 | D[31..28] |

---

## 4. Cách đọc giá trị trên kit

### 4.1 SW[4..0] → giá trị trên HEX7 … HEX0 (hệ 16)

SW gạt **lên = 1**, gạt xuống (phía mép kit) = 0. Đọc SW4 SW3 SW2 SW1 SW0 thành số nhị phân.

| SW (thập phân) | SW4 … SW0 | HEX hiển thị | Tín hiệu trong mips_pipeline | Ghi chú |
|---|---|---|---|---|
| 0 | 00000 | PC | `o_PC` | Địa chỉ lệnh đang **nạp ở IF** |
| 1 | 00001 | Lệnh ở ID | `o_Instr` = IF_ID_Instr | Mã máy của lệnh đang **giải mã**; 00000000 = nop (lệnh bị xóa) |
| 2 | 00010 | Kết quả EX | `o_ALU` | Kết quả ALU/bộ dịch của lệnh **ở EX** |
| 3 | 00011 | WB_Data | `o_WB_Data` | Giá trị **sắp ghi** vào thanh ghi (lệnh ở WB) |
| 4 – 10 | 00100 – 01010 | \$1 … \$7 | `R01` … `R07` | Nội dung Register File |
| 11 | 01011 | o_cycle | `o_cycle` (cnt16) | Số lần đã nhấn KEY[1] từ lúc reset |
| 12 | 01100 | Địa chỉ RAM | `o_MemAddr` = EX_MEM_ALU[9..0] | Chỉ có nghĩa khi LEDG[3] sáng |
| 13 | 01101 | Dữ liệu ghi RAM | `o_MemWData` = EX_MEM_WD | Chỉ có nghĩa khi LEDG[3] sáng |
| 14 | 01110 | ForwardA, ForwardB | `o_FwdA`, `o_FwdB` | Xem 4.2 |
| 15 – 31 | 01111 – 11111 | 00000000 | hằng 0 | Không dùng |

### 4.2 Đọc SW = 14 (ForwardA, ForwardB)

HEX0 = ForwardA × 4 + ForwardB (các HEX khác = 0). Nguồn của mỗi ngõ ALU: **00** = lấy từ Register File, **10** = lấy từ EX/MEM (lệnh ngay trước, TH4), **01** = lấy từ MEM/WB (lệnh cách 2, TH5).

| HEX0 | ForwardA | ForwardB | Nghĩa |
|---|---|---|---|
| 0 | 00 | 00 | Không forward |
| 1 | 00 | 01 | B lấy từ MEM/WB |
| 2 | 00 | 10 | B lấy từ EX/MEM |
| 4 | 01 | 00 | A lấy từ MEM/WB |
| 5 | 01 | 01 | A, B cùng lấy từ MEM/WB |
| 6 | 01 | 10 | A từ MEM/WB, B từ EX/MEM |
| 8 | 10 | 00 | A lấy từ EX/MEM |
| 9 | 10 | 01 | A từ EX/MEM, B từ MEM/WB |
| A | 10 | 10 | A, B cùng lấy từ EX/MEM |

### 4.3 Đọc đèn

- **LEDR[9..0] = PC nhị phân.** Ví dụ PC = 0x18 = 0000011000 → LEDR4, LEDR3 sáng.
- **LEDR[14..10] = số thanh ghi đang ghi ở WB.** Chỉ có nghĩa khi LEDG[2] sáng. Ví dụ ghi \$5 = 00101 → LEDR12, LEDR10 sáng.
- **LEDG[0] Stall, LEDG[1] Taken, LEDG[2] RegWrite ở WB, LEDG[3] MemWrite ở MEM, LEDG[8] = clk.**
- **LEDG[2] sáng mà không thanh ghi nào đổi**: đó là **nop** (00000000 = `sll $0, $0, 0`) đang ở WB. nop là lệnh R nên RegWrite = 1, nhưng ghi vào \$0 nên không có tác dụng. Còn **bubble** (do stall hoặc flush ở ID/EX) có ctrl = 0 nên RegWrite = 0 → LEDG[2] tắt.
- **Không có đèn riêng cho lệnh j**: nhận ra j qua PC nhảy (SW = 0) và lệnh ở ID trở thành 00000000 ở lần nhấn sau (SW = 1).

---

## 5. Chương trình demo8_de2 và 8 trường hợp

| Địa chỉ (PC) | Ô .mif | Dòng | Mã máy | Lệnh | Vai trò |
|---|---|---|---|---|---|
| 00 | 00 | 12 | 20010005 | `addi $1, $0, 5` | \$1 = 5 |
| 04 | 01 | 13 | 20020003 | `addi $2, $0, 3` | \$2 = 3 |
| 08 | 02 | 14 | 00221820 | `add $3, $1, $2` | **TH4** (\$2 từ EX/MEM) + **TH5** (\$1 từ MEM/WB) → \$3 = 8 |
| 0C | 03 | 15 | AC030000 | `sw $3, 0($0)` | **TH4** (dữ liệu ghi \$3 lấy từ EX/MEM) + **TH1** → RAM[0] = 8 |
| 10 | 04 | 16 | 8C040000 | `lw $4, 0($0)` | **TH1** (đọc RAM trong khi IF đọc ROM) → \$4 = 8 |
| 14 | 05 | 17 | 00812822 | `sub $5, $4, $1` | **TH6** stall 1 chu kỳ, rồi **TH5** (\$4 từ MEM/WB) → \$5 = 3 |
| 18 | 06 | 18 | 08000009 | `j 0x24` | **TH8**: nhảy ở ID, xóa 1 lệnh đã nạp |
| 1C | 07 | 19 | 200100FF | `addi $1, $0, 0xFF` | bị j xóa (đã nạp rồi bị xóa) |
| 20 | 08 | 20 | 200400AA | `addi $4, $0, 0xAA` | bị j nhảy qua (không được nạp) |
| 24 | 09 | 21 | 10A20003 | `beq $5, $2, 3` | **TH2** (đọc \$5 vừa ghi cùng chu kỳ) + **TH7** nhảy tới 0x34, xóa 2 lệnh; **TH3** tính địa chỉ đích |
| 28 | 0A | 22 | 200200EE | `addi $2, $0, 0xEE` | bị beq xóa |
| 2C | 0B | 23 | 200400DD | `addi $4, $0, 0xDD` | bị beq xóa |
| 30 | 0C | 24 | 200100CC | `addi $1, $0, 0xCC` | bị beq nhảy qua |
| 34 | 0D | 25 | 20A60004 | `addi $6, $5, 4` | \$6 = 7 |
| 38 | 0E | 26 | 00C33825 | `or $7, $6, $3` | **TH4** (\$6 từ EX/MEM) → \$7 = F |
| 3C | 0F | 27 | 1000FFFF | `done: beq $0, $0, done` | dừng tại chỗ; **TH7** lặp lại mỗi 3 lần nhấn |

**Kết quả cuối:** \$1 = 5, \$2 = 3, \$3 = 8, \$4 = 8, \$5 = 3, \$6 = 7, \$7 = F, RAM[0] = 8. Chạy xong ở o_cycle = 17; sau đó CPU đứng ở vòng `done`.

Các lệnh bị xóa / nhảy qua cố ý ghi giá trị **FF, AA, EE, DD, CC** vào \$1, \$2, \$4: nếu thấy một trong các giá trị này trên kit thì cơ chế flush/nhảy tương ứng đã hỏng (xem mục 11).

| TH | Loại | Cách xử lý | Thấy ở o_cycle |
|---|---|---|---|
| 1 | Cấu trúc | ROM (lệnh) và RAM (dữ liệu) tách riêng | 6 (sw ghi RAM), 7 (lw đọc RAM) |
| 2 | Cấu trúc | Register File ghi nửa đầu, đọc nửa sau | 10 |
| 3 | Cấu trúc | 3 bộ cộng riêng: ALU, PC + 4, địa chỉ nhánh | 11 |
| 4 | Dữ liệu | Forward từ EX/MEM (10) | 4, 5, 15 |
| 5 | Dữ liệu | Forward từ MEM/WB (01) | 4, 8 |
| 6 | Dữ liệu | Stall 1 chu kỳ khi lw rồi dùng ngay | 6 → 7 |
| 7 | Điều khiển | Flush 2 lệnh khi beq/bne nhảy | 11 → 12; 16, 19, 22 … |
| 8 | Điều khiển | Flush 1 lệnh khi gặp j | 8 → 9 |

---

## 6. Bảng đối chiếu từng lần nhấn KEY[1]

Đọc **sau khi thả** KEY[1]. Ô in đậm là chỗ cần chú ý. "–" = giá trị của bubble, không có ý nghĩa, bỏ qua. ¹ = xem giải thích ở o_cycle 7.

| o_cycle (SW=11) | PC (SW=0) | Lệnh ở ID (SW=1) | Lệnh ở EX | ALU (SW=2) | WB_Data (SW=3) | SW=14 | LEDG sáng | \$1 \$2 \$3 \$4 \$5 \$6 \$7 |
|---|---|---|---|---|---|---|---|---|
| 0 (00) | 00000000 | 00000000 | *bubble* | 00000000 | 00000000 | 0 | – | 0 0 0 0 0 0 0 |
| 1 (01) | 00000004 | 20010005 | `nop` | 00000000 | 00000000 | 0 | – | 0 0 0 0 0 0 0 |
| 2 (02) | 00000008 | 20020003 | `addi $1, $0, 5` | 00000005 | 00000000 | 0 | – | 0 0 0 0 0 0 0 |
| 3 (03) | 0000000C | 00221820 | `addi $2, $0, 3` | 00000003 | 00000000 | 0 | G2 | 0 0 0 0 0 0 0 |
| 4 (04) | 00000010 | AC030000 | `add $3, $1, $2` | 00000008 | **00000005 → \$1** | **6** | G2 | 5 0 0 0 0 0 0 |
| 5 (05) | 00000014 | 8C040000 | `sw $3, 0($0)` | 00000000 | **00000003 → \$2** | **2** | G2 | 5 3 0 0 0 0 0 |
| 6 (06) | 00000018 | 00812822 | `lw $4, 0($0)` | 00000000 | **00000008 → \$3** | 0 | **G0** G2 **G3** | 5 3 8 0 0 0 0 |
| 7 (07) | 00000018 | 00812822 | *bubble* | – | 00000000 | 8¹ | – | 5 3 8 0 0 0 0 |
| 8 (08) | 0000001C | 08000009 | `sub $5, $4, $1` | 00000003 | **00000008 → \$4** | **4** | G2 | 5 3 8 8 0 0 0 |
| 9 (09) | 00000024 | 00000000 | `j 0x24` | 00000000 | – | 0 | – | 5 3 8 8 0 0 0 |
| 10 (0A) | 00000028 | 10A20003 | `nop` | 00000000 | **00000003 → \$5** | 0 | G2 | 5 3 8 8 3 0 0 |
| 11 (0B) | 0000002C | 200200EE | `beq $5, $2, 3` | 00000000 | 00000000 | 0 | **G1** | 5 3 8 8 3 0 0 |
| 12 (0C) | 00000034 | 00000000 | *bubble* | – | 00000000 | 0 | G2 | 5 3 8 8 3 0 0 |
| 13 (0D) | 00000038 | 20A60004 | `nop` | 00000000 | 00000000 | 0 | – | 5 3 8 8 3 0 0 |
| 14 (0E) | 0000003C | 00C33825 | `addi $6, $5, 4` | 00000007 | – | 0 | – | 5 3 8 8 3 0 0 |
| 15 (0F) | 00000040 | 1000FFFF | `or $7, $6, $3` | 0000000F | 00000000 | **8** | G2 | 5 3 8 8 3 0 0 |
| 16 (10) | 00000044 | 00000000 | `beq $0, $0, -1` | 00000000 | **00000007 → \$6** | 0 | **G1** G2 | 5 3 8 8 3 7 0 |
| 17 (11) | 0000003C | 00000000 | *bubble* | – | **0000000F → \$7** | 0 | G2 | 5 3 8 8 3 7 F |
| 18 (12) | 00000040 | 1000FFFF | `nop` | 00000000 | 00000000 | 0 | – | 5 3 8 8 3 7 F |
| 19 (13) | 00000044 | 00000000 | `beq $0, $0, -1` | 00000000 | – | 0 | **G1** | 5 3 8 8 3 7 F |

Từ o_cycle 17 trở đi chỉ còn vòng `done` lặp lại theo chu kỳ 3 lần nhấn: PC = 3C → 40 → 44 → 3C …, LEDG[1] sáng ở o_cycle 16, 19, 22, 25 …, \$1 … \$7 không đổi.

---

## 7. Giải thích từng lần nhấn – tại sao kit hiện như vậy

Ký hiệu: lệnh **ở IF** có địa chỉ = PC; lệnh **ở ID** = SW 1; lệnh **ở EX** tính ra SW 2; lệnh **ở WB** ghi SW 3 vào thanh ghi ở cạnh xuống (lúc thả nút).

**o_cycle 0 – vừa reset.** PC = 0, IF đang đọc lệnh 00. Mọi thanh ghi pipeline bị xóa về 0 nên ID có 00000000 (nop), EX là bubble. Tất cả \$1 … \$7 = 0.

**o_cycle 1.** `addi $1` (20010005) lên ID, IF đọc lệnh 04. EX là nop đi xuống từ IF/ID lúc reset.

**o_cycle 2.** `addi $1` ở EX: ALU = \$0 + 5 = **5**. Kết quả này chưa nằm trong Register File, nó còn phải qua MEM, WB.

**o_cycle 3.** `addi $2` ở EX: ALU = **3**. LEDG[2] sáng vì nop (lệnh 0 lúc reset) đang ở WB: RegWrite = 1 nhưng ghi vào \$0 → không có gì thay đổi.

**o_cycle 4 – TH4 và TH5 cùng lúc.** `add $3, $1, $2` ở EX. Lúc add đọc thanh ghi ở ID (o_cycle 3), \$1 và \$2 **chưa được ghi**: `addi $1` mới ở MEM, `addi $2` mới ở EX. Nếu không xử lý, add sẽ tính 0 + 0.
- Ngõ A cần \$1: `addi $1` đang ở WB → forwarding unit thấy MEM_WB_WriteReg = 1 = ID_EX_Rs, RegWrite = 1 → **ForwardA = 01**.
- Ngõ B cần \$2: `addi $2` đang ở MEM → EX_MEM_WriteReg = 2 = ID_EX_Rt → **ForwardB = 10**.
- SW 14 = 01·4 + 10 = **6**, ALU = 5 + 3 = **8**. Cùng chu kỳ, WB ghi **\$1 = 5** (SW 4 hiện 00000005 sau khi thả).

**o_cycle 5 – TH4 với lệnh sw.** `sw $3, 0($0)` ở EX. Dữ liệu cần ghi là \$3 mà add vừa tính xong (đang ở MEM) → **ForwardB = 10** (SW 14 = **2**). ALU = 0 + 0 = 0 là **địa chỉ** ghi. Forwarding không chỉ cho phép tính mà cho cả dữ liệu ghi bộ nhớ. WB ghi **\$2 = 3**.

**o_cycle 6 – phát hiện TH6 + TH1.**
- `lw $4` ở EX (MemRead = 1, Rt = 4); `sub $5, $4, $1` ở ID có Rs = 4. Hazard unit: ID_EX_MemRead · (ID_EX_Rt ≠ 0) · (ID_EX_Rt = IF_ID_Rs) = 1 → **Stall = 1, LEDG[0] sáng**.
- Tại sao không forward được? Giá trị của lw chỉ có **sau khi đọc RAM ở MEM**, tức là cuối chu kỳ sau; trong khi sub cần nó **ngay đầu EX** ở chu kỳ sau. Forward không thể đi ngược thời gian → phải chờ 1 chu kỳ.
- Cùng lúc `sw` ở MEM ghi RAM[0] = 8: **LEDG[3] sáng**, SW 12 = 00000000, SW 13 = 00000008. IF vẫn đang đọc ROM ở địa chỉ 18 → **TH1**: hai việc truy cập bộ nhớ xảy ra cùng chu kỳ mà không tranh nhau, vì lệnh nằm ở ROM, dữ liệu nằm ở RAM.
- WB ghi **\$3 = 8**.

**o_cycle 7 – kết quả của stall.** PC **vẫn = 18** (PCWrite = 0), ID **vẫn là sub** (IF/ID giữ nguyên), EX là **bubble** (IDEX_Flush = Stall xóa ctrl[9..0] của ID/EX → RegWrite = MemWrite = 0). lw ở MEM đọc RAM[0] = 8 (TH1 lần nữa). LEDG[0] tắt vì bubble không có MemRead nên không stall thêm.
¹ SW 14 có thể hiện **8**: bubble chỉ bị xóa phần điều khiển, còn giữ Rs = 4 của sub, trùng với lw ở EX/MEM nên forwarding unit bật ForwardA = 10. Không sao, vì bubble không ghi gì.

**o_cycle 8 – TH5 sau stall và TH8.**
- `sub` ở EX: lw đã tới WB → \$4 lấy từ MEM/WB, **ForwardA = 01** (SW 14 = **4**). ALU = 8 − 5 = **3**. WB ghi **\$4 = 8**.
- `j 0x24` (08000009) ở ID → Jump = 1. Lệnh j được nhận ra ngay ở ID vì địa chỉ đích nằm sẵn trong lệnh ({PC+4[31..28], 26 bit, 00}), không cần ALU. MUX Jump chọn JTarget = 0x24, đồng thời IFID_Flush = Jump · Stall′ = 1.
- Lệnh ở 1C (`addi $1, 0xFF`) đang được IF đọc → sẽ bị xóa.

**o_cycle 9 – kết quả TH8.** PC = **24**, không phải 20: lệnh ở 20 bị nhảy qua (không bao giờ được nạp). ID = **00000000**: lệnh 1C đã bị thay bằng nop. Chỉ mất 1 chu kỳ. j ở EX không làm gì (ctrl = 0). WB là bubble của stall → LEDG[2] tắt.
Tại sao phải xóa 1C? IF luôn nạp lệnh kế tiếp ngay khi j còn đang giải mã (lúc đó chưa biết là j). Khi biết là j thì 1C đã nằm trong pipeline, nên phải hủy, nếu không \$1 sẽ thành FF.

**o_cycle 10 – TH2.** `beq $5, $2` ở ID đọc \$5. Lệnh ghi \$5 là sub, đang ở **WB cùng chu kỳ**. sub cách beq 3 vị trí (sub, j, nop, beq) nên không còn đường forwarding nào: lúc beq tới EX thì sub đã ra khỏi pipeline. Register File ghi ở cạnh xuống (nửa đầu chu kỳ) và đọc ở nửa sau, nên beq nhận ngay \$5 = 3. WB ghi **\$5 = 3**.

**o_cycle 11 – TH7 và TH3.**
- `beq` ở EX: ALU = 3 − 3 = **0** → Zero = 1, Branch = 1 → **Taken = 1, LEDG[1] sáng**.
- **TH3**: trong cùng chu kỳ cần 3 phép cộng: ALU tính 3 − 3, add32 tính địa chỉ đích = (PC+4 của beq = 0x28) + 3 × 4 = **0x34**, incre32 tính PC + 4 = 0x30. Có 3 bộ cộng riêng nên không phải chờ nhau.
- Lúc này `addi $2, 0xEE` (28) đang ở ID, `addi $4, 0xDD` (2C) đang ở IF – cả 2 nạp theo dự đoán "không nhảy". Dự đoán sai → IFID_Flush = IDEX_Flush = 1, MUX Taken chọn BrTarget.

**o_cycle 12 – kết quả TH7.** PC = **34** (nhảy qua 30). ID = 00000000, EX = bubble: đúng 2 lệnh bị xóa, mất 2 chu kỳ. beq phải chờ tới EX mới biết nhảy hay không vì cần ALU so sánh \$5 và \$2.

**o_cycle 13.** `addi $6, $5, 4` lên ID; EX là nop (từ IF/ID bị xóa). WB là beq, beq không ghi thanh ghi → LEDG[2] tắt (LEDR[14..10] hiện 00010 = Rt của beq nhưng không có nghĩa).

**o_cycle 14.** `addi $6` ở EX: ALU = 3 + 4 = **7**. \$5 lấy thẳng từ Register File (đã ghi từ o_cycle 10).

**o_cycle 15 – TH4.** `or $7, $6, $3` ở EX: \$6 do addi ngay trước tính, đang ở MEM → **ForwardA = 10** (SW 14 = **8**). ALU = 7 OR 8 = **F**. Lệnh `done` lên ID.

**o_cycle 16.** `done: beq $0, $0` ở EX: 0 − 0 = 0 → **Taken = 1**. WB ghi **\$6 = 7**.

**o_cycle 17.** PC quay về **3C**. WB ghi **\$7 = F** – đây là lần ghi cuối, chương trình xong.

**o_cycle 18 trở đi.** Vòng `done` lặp: mỗi vòng 3 lần nhấn (IF → ID → EX rồi nhảy, xóa 2 lệnh nop ở 40, 44). \$1 … \$7 đứng yên.

---

## 8. Giản đồ pipeline

### 8.1 Cách đọc hình

- **Mỗi hàng** là một lần nạp lệnh (cột đầu ghi PC, lệnh và dòng trong `demo8_de2.mif`). **Mỗi cột** là một chu kỳ **CCn**; dưới CCn ghi o_cycle = n − 1, tức **số lần đã nhấn KEY[1]** khi kit đang ở chu kỳ đó.
- **Đọc theo cột dọc** = toàn bộ pipeline trong chu kỳ đó = những gì kit hiện sau lần nhấn tương ứng. Ví dụ cột CC9 (o_cycle 8): sub ở EX, j ở ID, 1C ở IF, lw ở WB – đúng như SW 2 = 00000003, SW 1 = 08000009, SW 0 = 0000001C, SW 7 = 00000008.
- Màu ô: IF xanh dương, ID xanh lá, EX cam, MEM tím, WB xám. **× hủy** = lệnh bị xóa (thành nop). Ô gạch chéo = **bubble** (ctrl = 0, không ghi gì). Ô chấm = lệnh **bị giữ lại** do stall.
- Mũi tên forwarding vẽ **chéo** giống trong sách: chấm tròn ở cuối ô của lệnh trước (chính là thanh ghi pipeline chứa kết quả), mũi tên chỉ vào **đầu ô EX** của lệnh sau ở chu kỳ kế tiếp.
  - **Đỏ – EX/MEM (TH4, mã 10):** từ cuối ô **EX** của lệnh ngay trước. Ví dụ `addi $2` tính xong 3 ở cuối CC4 (EX), giá trị được chốt vào EX/MEM, đầu CC5 `add` lấy luôn vào ALU.
  - **Xanh – MEM/WB (TH5, mã 01):** từ cuối ô **MEM** của lệnh cách 2. Ví dụ `addi $1` xong MEM ở CC4, giá trị nằm trong MEM/WB, đầu CC5 `add` lấy vào ALU (lúc đó `addi $1` mới ghi Register File ở WB).
  - **Lá – TH2:** trong cùng một cột, từ ô WB (ghi nửa đầu chu kỳ) xuống ô ID (đọc nửa sau).
- Hàng vàng dưới cùng ghi trường hợp xung đột xảy ra ở chu kỳ đó.

### 8.2 Toàn chương trình (CC1 – CC20)

![Giản đồ pipeline toàn chương trình demo8](hinh_de2/hinh_0_toan_chuong_trinh.png)

### 8.3 Bảng dạng chữ (cột = o_cycle)

Cột đầu: PC · dòng trong `demo8_de2.mif` (ô 10, 11 ở PC 40, 44 là vùng 0 – dòng 28 `[10..FF]`). ✗ = lệnh bị xóa (thành nop/bubble). Dòng `sub` có ID 2 lần: lần thứ 2 là do stall. Dòng `j` có IF 2 lần vì PC bị giữ khi stall.

| Lệnh (địa chỉ) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 00 · dòng 12: `addi $1, $0, 5` | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 04 · dòng 13: `addi $2, $0, 3` |  | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 08 · dòng 14: `add $3, $1, $2` |  |  | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |  |  |  |  |
| 0C · dòng 15: `sw $3, 0($0)` |  |  |  | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |  |  |  |
| 10 · dòng 16: `lw $4, 0($0)` |  |  |  |  | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |  |  |
| 14 · dòng 17: `sub $5, $4, $1` |  |  |  |  |  | IF | ID | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |  |
| 18 · dòng 18: `j 0x24` |  |  |  |  |  |  | IF | IF | ID | EX | MEM | WB |  |  |  |  |  |  |  |  |
| 1C · dòng 19: `addi $1, $0, 255` |  |  |  |  |  |  |  |  | IF | ✗ |  |  |  |  |  |  |  |  |  |  |
| 24 · dòng 21: `beq $5, $2, 3` |  |  |  |  |  |  |  |  |  | IF | ID | EX | MEM | WB |  |  |  |  |  |  |
| 28 · dòng 22: `addi $2, $0, 238` |  |  |  |  |  |  |  |  |  |  | IF | ID | ✗ |  |  |  |  |  |  |  |
| 2C · dòng 23: `addi $4, $0, 221` |  |  |  |  |  |  |  |  |  |  |  | IF | ✗ |  |  |  |  |  |  |  |
| 34 · dòng 25: `addi $6, $5, 4` |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID | EX | MEM | WB |  |  |  |
| 38 · dòng 26: `or $7, $6, $3` |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID | EX | MEM | WB |  |  |
| 3C · dòng 27: `beq $0, $0, -1` |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID | EX | MEM | WB |  |
| 40 · dòng 28 (vùng [10..FF]): `nop` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID | ✗ |  |  |
| 44 · dòng 28 (vùng [10..FF]): `nop` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ✗ |  |  |
| 3C · dòng 27: `beq $0, $0, -1` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID | EX |
| 40 · dòng 28 (vùng [10..FF]): `nop` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF | ID |
| 44 · dòng 28 (vùng [10..FF]): `nop` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | IF |

Đếm chu kỳ: 16 lệnh có 11 lệnh thật chạy tới WB. Tổng = 5 + 11 − 1 (pipeline đầy) + 1 (stall) + 1 (j) + 2 (beq nhảy) = **19 chu kỳ** = o_cycle 18 khi lệnh `done` đầu tiên ở WB, đúng như giản đồ.

---

## 9. Giải thích từng trường hợp xung đột trên kit

### TH1 – Cấu trúc: tách bộ nhớ lệnh và bộ nhớ dữ liệu
- **Vấn đề:** cùng một chu kỳ, IF cần đọc lệnh và MEM cần đọc/ghi dữ liệu. Nếu chỉ có 1 bộ nhớ 1 cổng thì một trong hai phải chờ.
- **Phần cứng:** ROM `rom256x32` cho lệnh, RAM `ram256x32` cho dữ liệu, 2 khối riêng.
- **Trên kit:** o_cycle 6 – LEDG[3] sáng (sw ghi RAM) mà PC vẫn đổi đều; o_cycle 7 – lw đọc RAM. Không có chu kỳ chờ nào do bộ nhớ.

### TH2 – Cấu trúc: Register File ghi trước, đọc sau
- **Vấn đề:** lệnh ở WB ghi và lệnh ở ID đọc cùng một thanh ghi trong cùng chu kỳ.
- **Phần cứng:** reg_file chạy bằng clk_n: ghi ở cạnh xuống (nửa đầu chu kỳ), ID đọc tổ hợp ở nửa sau → đọc được giá trị mới.
- **Trên kit:** o_cycle 10 – sub ghi \$5 = 3, beq ở ID đọc đúng 3, nên ở o_cycle 11 beq nhảy. Nếu không có TH2, beq đọc \$5 = 0, không nhảy, và \$2, \$4, \$1 sẽ thành EE, DD, CC.

### TH3 – Cấu trúc: 3 bộ cộng riêng
- **Vấn đề:** một chu kỳ có thể cần cộng 3 lần: ALU, PC + 4, địa chỉ nhánh.
- **Phần cứng:** `alu32` (EX), `incre32` (IF, PC + 4), `add32` (EX, PC+4 + Imm·4).
- **Trên kit:** mỗi lần nhấn PC tăng 4 (incre32) trong khi ALU vẫn tính (SW 2). o_cycle 11: ALU tính 3 − 3, add32 tính 0x34, incre32 tính 0x30 cùng lúc; o_cycle 12 PC = 34.

### TH4 – Dữ liệu: forward từ EX/MEM (ForwardX = 10)
- **Vấn đề:** lệnh cần kết quả của **lệnh ngay trước**, kết quả mới ra khỏi ALU, chưa ghi vào thanh ghi.
- **Phần cứng:** forwarding unit: EX_MEM_RegWrite · (EX_MEM_WriteReg ≠ 0) · (EX_MEM_WriteReg = ID_EX_Rs/Rt) → MUX A/B chọn EX_MEM_ALU.
- **Trên kit:** o_cycle 4 (B = 10, SW 14 = 6), o_cycle 5 (sw, SW 14 = 2), o_cycle 15 (A = 10, SW 14 = 8).

### TH5 – Dữ liệu: forward từ MEM/WB (ForwardX = 01)
- **Vấn đề:** lệnh cần kết quả của **lệnh cách 2**, kết quả đang ở WB, chỉ được ghi vào Register File ở nửa đầu chu kỳ này – sau lúc lệnh hiện tại đã đọc ở ID chu kỳ trước.
- **Phần cứng:** điều kiện như TH4 nhưng với MEM_WB, và chỉ dùng khi TH4 không khớp (EX/MEM ưu tiên vì mới hơn) → MUX chọn WB_Data.
- **Trên kit:** o_cycle 4 (A = 01), o_cycle 8 (A = 01, lấy giá trị lw vừa đọc từ RAM, SW 14 = 4).


![TH4 + TH5 forwarding](hinh_de2/hinh_1_forwarding.png)

### TH6 – Dữ liệu: stall khi load-use
- **Vấn đề:** lw có dữ liệu ở cuối MEM; lệnh ngay sau cần nó ở đầu EX – sớm hơn 1 chu kỳ, forward không giải quyết được.
- **Phần cứng:** hazard_unit sinh Stall = ID_EX_MemRead · (ID_EX_Rt ≠ 0) · (ID_EX_Rt = IF_ID_Rs hoặc IF_ID_Rt). Branch unit: PCWrite = Stall′ (giữ PC, giữ IF/ID), IDEX_Flush = Stall (chèn bubble).
- **Trên kit:** o_cycle 6 LEDG[0] sáng; o_cycle 7 PC vẫn 18, ID vẫn 00812822, EX là bubble; o_cycle 8 sub nhận \$4 qua TH5. Mất đúng 1 chu kỳ.


![TH6 stall](hinh_de2/hinh_2_stall.png)

### TH7 – Điều khiển: flush 2 lệnh khi beq/bne nhảy
- **Vấn đề:** beq/bne biết nhảy hay không ở EX (cần ALU so sánh). Trong lúc đó IF đã nạp 2 lệnh kế tiếp theo dự đoán "không nhảy".
- **Phần cứng:** Taken = Branch · Zero + BranchNE · Zero′; IFID_Flush = IDEX_Flush = Taken; MUX Taken đứng sau MUX Jump → Taken được ưu tiên.
- **Trên kit:** o_cycle 11 LEDG[1] sáng; o_cycle 12 PC = 34, ID = 00000000, EX = bubble. Vòng `done`: LEDG[1] sáng mỗi 3 lần nhấn.


![TH7 + TH2 beq flush](hinh_de2/hinh_4_beq.png)

### TH8 – Điều khiển: flush 1 lệnh khi gặp j
- **Vấn đề:** j biết ở ID, nhưng IF đã nạp 1 lệnh kế tiếp.
- **Phần cứng:** control unit sinh Jump ở ID; MUX Jump chọn JTarget = {PC+4[31..28], Instr[25..0], 00}; IFID_Flush = Jump · Stall′ (nếu đang stall thì j chờ).
- **Trên kit:** o_cycle 8 ID = 08000009; o_cycle 9 PC = 24 (qua 20), ID = 00000000. Mất đúng 1 chu kỳ.


![TH8 j flush](hinh_de2/hinh_3_jump.png)


### TH4 lần cuối và vòng dừng `done`

![TH4 và vòng done](hinh_de2/hinh_5_vong_done.png)

---

## 10. Bảng tự kiểm tra kết quả cuối (sau ≥ 20 lần nhấn)

| SW | Xem | Mong đợi | Trên kit |
|---|---|---|---|
| 4 | \$1 | 00000005 | ☐ |
| 5 | \$2 | 00000003 | ☐ |
| 6 | \$3 | 00000008 | ☐ |
| 7 | \$4 | 00000008 | ☐ |
| 8 | \$5 | 00000003 | ☐ |
| 9 | \$6 | 00000007 | ☐ |
| 10 | \$7 | 0000000F | ☐ |
| 0 | PC | 0000003C / 40 / 44 lặp lại | ☐ |
| – | LEDG[1] | sáng mỗi 3 lần nhấn | ☐ |

Các mốc giữa chừng nên quay video: o_cycle 4 (SW 14 = 6), o_cycle 6 (LEDG[0], LEDG[3]), o_cycle 8 → 9 (PC 1C → 24), o_cycle 11 → 12 (LEDG[1], PC 2C → 34).

---

## 11. Kit ra sai thì sai ở đâu (bảng chẩn đoán)

Mỗi dòng là kết quả cuối khi **tắt đúng một cơ chế** (tính bằng mô hình). So \$1 … \$7 trên kit với bảng để biết khối nào lỗi.

| Cơ chế bị hỏng | \$1 | \$2 | \$3 | \$4 | \$5 | \$6 | \$7 | Kiểm tra khối |
|---|---|---|---|---|---|---|---|---|
| Không lỗi | 5 | 3 | 8 | 8 | 3 | 7 | F | – |
| TH2 – Register File ghi/đọc sai thời điểm | CC | EE | 8 | DD | 3 | 7 | F | reg_file (NOT clk bên trong) |
| TH4 – không forward EX/MEM | CC | EE | 5 | DD | FFFFFFFB | FFFFFFFF | 5 | forwarding_unit (nhánh 10), MUX A/B |
| TH5 – không forward MEM/WB | CC | EE | 3 | DD | FFFFFFFB | FFFFFFFF | FFFFFFFF | forwarding_unit (nhánh 01) |
| TH6 – không stall | CC | EE | 8 | DD | FFFFFFFB | FFFFFFFF | FFFFFFFF | hazard_unit, PCWrite, IDEX_Flush |
| TH7 – không flush khi beq nhảy | 5 | EE | 8 | DD | 3 | 7 | F | branch_unit (Taken → IFID/IDEX_Flush) |
| TH8 – không flush khi j | FF | 3 | 8 | 8 | 3 | 7 | F | branch_unit (Jump · Stall′) |

Dấu hiệu nhanh: **FF** ở \$1 → flush j hỏng; **EE / DD** → flush beq hỏng hoặc beq không nhảy; **CC** → beq không nhảy (thường do \$5 sai từ trước); **FFFFFFFB** ở \$5 → sub đọc \$4 sai (stall hoặc forward hỏng).

TH1 và TH3 là cách tổ chức phần cứng (2 bộ nhớ, 3 bộ cộng), không "tắt" được; nếu chúng sai thì mạch sẽ không chạy được bất kỳ chương trình nào.

---

## 12. Lỗi khi nạp / hiển thị

| Hiện tượng | Nguyên nhân | Cách sửa |
|---|---|---|
| Programmer báo "No Hardware" | Chưa cài driver USB-Blaster | Device Manager → Update driver → `C:\altera\13.0sp1\quartus\drivers` |
| "Can't access JTAG chain" | Kit chưa bật nguồn, công tắc ở PROG, cắm nhầm cổng USB | Bật nguồn, gạt RUN, cắm cổng USB **Blaster** |
| HEX không đổi khi nhấn KEY[1] | Nạp nhầm `.sof` của revision `mips_pipeline` | Set Current revision `de2_top`, biên dịch lại |
| HEX hiện đúng nhưng chương trình khác | `program.mif` chưa thay hoặc chưa biên dịch lại | Chép `demo8_de2.mif` đè `program.mif`, Start Compilation |
| o_cycle tăng 2 khi nhấn 1 lần | Nút bị dội (hiếm trên DE2) | Nhấn dứt khoát; kiểm tra bằng SW 11 |
| Giá trị lệch 1 nhịp so với bảng | Quên bước nhấn KEY[1] trong lúc reset, hoặc đọc khi đang giữ nút | Reset lại đúng bước; đọc sau khi thả |
| Pin Planner: một số chân có Direction = **Unknown**, không có Fitter Location | Tên chân trong `.bdf` không khớp phép gán (ví dụ 2 chân cùng tên gốc `LEDG[3..0]` và `LEDG[8]`) | Mỗi tên chỉ dùng **một** chân bus, ví dụ `LEDG[8..0]`; đã sửa trong `de2_top.bdf` |
| Các nét LED 7 đoạn sáng ngược (khó đọc) | Mức sáng bị đảo | LED 7 đoạn DE2 sáng mức 0 – kiểm tra hex7seg |

---

## 13. Chương trình phụ `lab6_de2.mif`

Là chương trình Lab 06 (24 lệnh) cộng vòng dừng ở địa chỉ 0x60. Có TH1, 2, 3, 4, 5, 7 (không có stall và j). Sau khoảng 30 lần nhấn: \$1 … \$7 = 0, 2, 8, A, B, C, E; PC lặp 60 → 64 → 68. Dùng khi muốn đối chiếu kit với phần mô phỏng Lab 06 trong báo cáo.
