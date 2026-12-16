# Ghép top-level `mips_pipeline.bdf` từ 12 khối

Các khối của từng tầng đã được gom sẵn thành 5 khối `if_stage`, `id_stage`, `ex_stage`, `mem_stage`, `wb_stage` (thư mục `blocks/`).
Top-level chỉ còn **12 khối**: 5 khối tầng + 4 thanh ghi pipeline + 3 khối xung đột.

Cách nối: ở mỗi chân kéo một đoạn dây ngắn và đặt **đúng tên ở cột "Tên dây"**. Dây cùng tên tự nối với nhau, không cần kéo dây giữa các khối.
Tên dây không phân biệt hoa/thường; gõ sai một chữ thì Quartus chỉ báo warning, nên chép đúng từng tên.

## Chân của top-level

| Chân | Hướng | Tên dây |
|---|---|---|
| `clk` | input | `clk` |
| `reset` | input | `reset` |
| `dbg_sel[4..0]` | input | `dbg_sel[4..0]` |

Không cần cổng NOT tạo `clk_n` ở top-level: `if_stage`, `mem_stage` và `reg_file` đã tự đảo clock bên trong.

## 1. `if_stage`

Tầng IF: PC, PC+4, chọn PC kế tiếp (nhánh / j), ROM lệnh. Địa chỉ j được ghép bên trong từ IF_ID_PC4 và IF_ID_Instr.

| Chân của khối | Tên dây |
|---|---|
| `clk` | `clk` |
| `reset` | `reset` |
| `PCWrite` | `PCWrite` |
| `Jump` | `Jump` |
| `Taken` | `Taken` |
| `BrTarget[31..0]` | `BrTarget[31..0]` |
| `IF_ID_PC4[31..0]` | `IF_ID_PC4[31..0]` |
| `IF_ID_Instr[31..0]` | `IF_ID_Instr[31..0]` |
| `PC[31..0]` | `PC[31..0]` |
| `PC4[31..0]` | `PC4[31..0]` |
| `Instr[31..0]` | `IF_Instr[31..0]` |

## 2. `if_id_reg`

Thanh ghi IF/ID (TV3).

| Chân của khối | Tên dây |
|---|---|
| `en` | `PCWrite` |
| `clr` | `IFID_Flush` |
| `rst` | `reset` |
| `clk` | `clk` |
| `pc4_in[31..0]` | `PC4[31..0]` |
| `instr_in[31..0]` | `IF_Instr[31..0]` |
| `IF_ID_PC4[31..0]` | `IF_ID_PC4[31..0]` |
| `IF_ID_Instr[31..0]` | `IF_ID_Instr[31..0]` |

## 3. `id_stage`

Tầng ID: control_unit, reg_file, ext16 (mở rộng dấu / mở rộng 0). Chân R01…R07 đưa giá trị $1…$7 ra ngoài để xem trên waveform (yêu cầu Lab 06).

| Chân của khối | Tên dây |
|---|---|
| `clk` | `clk` |
| `reset` | `reset` |
| `IF_ID_Instr[31..0]` | `IF_ID_Instr[31..0]` |
| `RegWrite` | `MEM_WB_ctrl[1]` |
| `WriteReg[4..0]` | `MEM_WB_WriteReg[4..0]` |
| `WriteData[31..0]` | `WB_Data[31..0]` |
| `dbg_sel[4..0]` | `dbg_sel[4..0]` |
| `ctrl[9..0]` | `ID_ctrl[9..0]` |
| `Jump` | `Jump` |
| `RD1[31..0]` | `ID_RD1[31..0]` |
| `RD2[31..0]` | `ID_RD2[31..0]` |
| `Imm[31..0]` | `ID_Imm[31..0]` |
| `dbg_data[31..0]` | `dbg_data[31..0]` |
| `R01[31..0]` | `R01[31..0]` |
| `R02[31..0]` | `R02[31..0]` |
| `R03[31..0]` | `R03[31..0]` |
| `R04[31..0]` | `R04[31..0]` |
| `R05[31..0]` | `R05[31..0]` |
| `R06[31..0]` | `R06[31..0]` |
| `R07[31..0]` | `R07[31..0]` |

## 4. `hazard_unit`

Phát hiện load-use (TV3).

| Chân của khối | Tên dây |
|---|---|
| `ID_EX_MemRead` | `ID_EX_ctrl[6]` |
| `ID_EX_Rt[4..0]` | `ID_EX_Rt[4..0]` |
| `IF_ID_Rs[4..0]` | `IF_ID_Instr[25..21]` |
| `IF_ID_Rt[4..0]` | `IF_ID_Instr[20..16]` |
| `Stall` | `Stall` |

## 5. `id_ex_reg`

Thanh ghi ID/EX (TV3). Rs/Rt/Rd lấy thẳng từ các đoạn bit của IF_ID_Instr.

| Chân của khối | Tên dây |
|---|---|
| `clk` | `clk` |
| `rst` | `reset` |
| `flush` | `IDEX_Flush` |
| `ctrl_in[9..0]` | `ID_ctrl[9..0]` |
| `pc4_in[31..0]` | `IF_ID_PC4[31..0]` |
| `rd1_in[31..0]` | `ID_RD1[31..0]` |
| `rd2_in[31..0]` | `ID_RD2[31..0]` |
| `imm_in[31..0]` | `ID_Imm[31..0]` |
| `rs_in[4..0]` | `IF_ID_Instr[25..21]` |
| `rt_in[4..0]` | `IF_ID_Instr[20..16]` |
| `rd_in[4..0]` | `IF_ID_Instr[15..11]` |
| `ID_EX_ctrl[9..0]` | `ID_EX_ctrl[9..0]` |
| `ID_EX_PC4[31..0]` | `ID_EX_PC4[31..0]` |
| `ID_EX_RD1[31..0]` | `ID_EX_RD1[31..0]` |
| `ID_EX_RD2[31..0]` | `ID_EX_RD2[31..0]` |
| `ID_EX_Imm[31..0]` | `ID_EX_Imm[31..0]` |
| `ID_EX_Rs[4..0]` | `ID_EX_Rs[4..0]` |
| `ID_EX_Rt[4..0]` | `ID_EX_Rt[4..0]` |
| `ID_EX_Rd[4..0]` | `ID_EX_Rd[4..0]` |

## 6. `ex_stage`

Tầng EX: 2 MUX forward, MUX ALUSrc, alu_control, alu32, not32 (cho nor), shifter32 (sll/srl), MUX chọn kết quả, MUX RegDst, bộ cộng địa chỉ nhánh.

| Chân của khối | Tên dây |
|---|---|
| `ctrl[9..0]` | `ID_EX_ctrl[9..0]` |
| `PC4[31..0]` | `ID_EX_PC4[31..0]` |
| `RD1[31..0]` | `ID_EX_RD1[31..0]` |
| `RD2[31..0]` | `ID_EX_RD2[31..0]` |
| `Imm[31..0]` | `ID_EX_Imm[31..0]` |
| `Rt[4..0]` | `ID_EX_Rt[4..0]` |
| `Rd[4..0]` | `ID_EX_Rd[4..0]` |
| `ForwardA[1..0]` | `ForwardA[1..0]` |
| `ForwardB[1..0]` | `ForwardB[1..0]` |
| `EX_MEM_ALU[31..0]` | `EX_MEM_ALU[31..0]` |
| `WB_Data[31..0]` | `WB_Data[31..0]` |
| `ALU[31..0]` | `EX_ALU[31..0]` |
| `Zero` | `EX_Zero` |
| `Bfwd[31..0]` | `EX_Bfwd[31..0]` |
| `WriteReg[4..0]` | `EX_WriteReg[4..0]` |
| `BrTarget[31..0]` | `BrTarget[31..0]` |

## 7. `forwarding_unit`

Forwarding (TV3).

| Chân của khối | Tên dây |
|---|---|
| `EX_MEM_RegWrite` | `EX_MEM_ctrl[3]` |
| `MEM_WB_RegWrite` | `MEM_WB_ctrl[1]` |
| `EX_MEM_WriteReg[4..0]` | `EX_MEM_WriteReg[4..0]` |
| `MEM_WB_WriteReg[4..0]` | `MEM_WB_WriteReg[4..0]` |
| `ID_EX_Rs[4..0]` | `ID_EX_Rs[4..0]` |
| `ID_EX_Rt[4..0]` | `ID_EX_Rt[4..0]` |
| `ForwardA[1..0]` | `ForwardA[1..0]` |
| `ForwardB[1..0]` | `ForwardB[1..0]` |

## 8. `branch_unit`

Logic nhánh, flush, PCWrite (TV3).

| Chân của khối | Tên dây |
|---|---|
| `Branch` | `ID_EX_ctrl[4]` |
| `Zero` | `EX_Zero` |
| `BranchNE` | `ID_EX_ctrl[5]` |
| `Jump` | `Jump` |
| `Stall` | `Stall` |
| `IFID_Flush` | `IFID_Flush` |
| `IDEX_Flush` | `IDEX_Flush` |
| `Taken` | `Taken` |
| `PCWrite` | `PCWrite` |

## 9. `ex_mem_reg`

Thanh ghi EX/MEM (TV3).

| Chân của khối | Tên dây |
|---|---|
| `ctrl_in[3..0]` | `ID_EX_ctrl[9..6]` |
| `alu_in[31..0]` | `EX_ALU[31..0]` |
| `wd_in[31..0]` | `EX_Bfwd[31..0]` |
| `wr_in[4..0]` | `EX_WriteReg[4..0]` |
| `rst` | `reset` |
| `clk` | `clk` |
| `EX_MEM_ctrl[3..0]` | `EX_MEM_ctrl[3..0]` |
| `EX_MEM_ALU[31..0]` | `EX_MEM_ALU[31..0]` |
| `EX_MEM_WD[31..0]` | `EX_MEM_WD[31..0]` |
| `EX_MEM_WriteReg[4..0]` | `EX_MEM_WriteReg[4..0]` |

## 10. `mem_stage`

Tầng MEM: RAM dữ liệu (chạy clk_n bên trong).

| Chân của khối | Tên dây |
|---|---|
| `clk` | `clk` |
| `ALU[31..0]` | `EX_MEM_ALU[31..0]` |
| `WD[31..0]` | `EX_MEM_WD[31..0]` |
| `MemWrite` | `EX_MEM_ctrl[1]` |
| `RD[31..0]` | `MEM_RD[31..0]` |

## 11. `mem_wb_reg`

Thanh ghi MEM/WB (TV3).

| Chân của khối | Tên dây |
|---|---|
| `rst` | `reset` |
| `clk` | `clk` |
| `ctrl_in[1..0]` | `EX_MEM_ctrl[3..2]` |
| `rd_in[31..0]` | `MEM_RD[31..0]` |
| `alu_in[31..0]` | `EX_MEM_ALU[31..0]` |
| `wr_in[4..0]` | `EX_MEM_WriteReg[4..0]` |
| `MEM_WB_ctrl[1..0]` | `MEM_WB_ctrl[1..0]` |
| `MEM_WB_RD[31..0]` | `MEM_WB_RD[31..0]` |
| `MEM_WB_ALU[31..0]` | `MEM_WB_ALU[31..0]` |
| `MEM_WB_WriteReg[4..0]` | `MEM_WB_WriteReg[4..0]` |

## 12. `wb_stage`

Tầng WB: MUX chọn kết quả ALU hay dữ liệu RAM.

| Chân của khối | Tên dây |
|---|---|
| `MemtoReg` | `MEM_WB_ctrl[0]` |
| `ALU[31..0]` | `MEM_WB_ALU[31..0]` |
| `RD[31..0]` | `MEM_WB_RD[31..0]` |
| `WB_Data[31..0]` | `WB_Data[31..0]` |

## 13. Bộ đếm chu kỳ `cnt16` (để đánh giá)

| Chân | Tên dây |
|---|---|
| `clock` | `clk` |
| `aclr` | `reset` |
| `q[15..0]` | `o_cycle[15..0]` |

## Chân debug (output)

Đặt chân output và cho đoạn dây nối vào nó mang tên ở cột phải.

| Chân output | Tên dây |
|---|---|
| `o_PC[9..0]` | `PC[9..0]` |
| `o_Instr[31..0]` | `IF_ID_Instr[31..0]` |
| `o_ALU[31..0]` | `EX_ALU[31..0]` (kết quả ALU – Lab 06 yêu cầu) |
| `o_Stall` | `Stall` |
| `o_Taken` | `Taken` |
| `o_FwdA[1..0]` | `ForwardA[1..0]` |
| `o_FwdB[1..0]` | `ForwardB[1..0]` |
| `o_WB_RegWrite` | `MEM_WB_ctrl[1]` |
| `o_WB_WriteReg[4..0]` | `MEM_WB_WriteReg[4..0]` |
| `o_WB_Data[31..0]` | `WB_Data[31..0]` |
| `o_MemWrite` | `EX_MEM_ctrl[1]` |
| `o_MemAddr[9..0]` | `EX_MEM_ALU[9..0]` |
| `o_MemWData[31..0]` | `EX_MEM_WD[31..0]` |
| `dbg_data[31..0]` | `dbg_data[31..0]` |
| `o_cycle[15..0]` | `o_cycle[15..0]` |
| `R01[31..0]` … `R07[31..0]` | `R01[31..0]` … `R07[31..0]` (giá trị $1…$7 – Lab 06 yêu cầu; $0 luôn bằng 0) |

## Thứ tự làm

1. Đặt 5 khối tầng + 4 thanh ghi pipeline, chưa đặt 3 khối xung đột. Tạm nối các dây `ForwardA[1]`, `ForwardA[0]`, `ForwardB[1]`, `ForwardB[0]`, `Stall`, `Taken`, `IFID_Flush`, `IDEX_Flush` vào GND và `PCWrite` vào VCC. Chạy Test 0.
2. Bỏ GND tạm của ForwardA/B, đặt `forwarding_unit` → Test 1.
3. Bỏ các dây tạm còn lại, đặt `hazard_unit` và `branch_unit` → Test 2, 3, 4, 5, rồi `lab6_ce118` và `test6_logic_shift`.

Kết quả mong đợi của từng chương trình: xem `docs/ghi_chu/MO_RONG_LAB06.md` (lab6, test6) và chương 5 tài liệu hướng dẫn (test0–5).
