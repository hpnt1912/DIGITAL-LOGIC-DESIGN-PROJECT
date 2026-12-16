# sim – kịch bản mô phỏng (.vwf)

- `sim/tv1/`: VWF unit test của TV1 (`reg32.vwf`, `control_unit.vwf`) – cần tạo.
- `sim/tv2/`: VWF unit test các khối của TV2: `ha`, `fa`, `add4`, `alu4`, `add32`, `incre32`, `dec5_32`, `alu1`, `alu32`, `alu_control`, `reg_file`; thêm `ext16.vwf`, `shifter32.vwf` (cần tạo). Giá trị vào và kết quả đúng: `sim/tv2/test_vectors.md`.
- `sim/tv3/`: VWF unit test của TV3: `eq5`, `if_id_reg`, `forwarding_unit`, `hazard_unit`, `branch_unit`.
- `sim/model/`: mô hình chu kỳ (`pipe_model.py`) và script vẽ giản đồ pipeline (`draw_pipeline.py`) dùng cho tài liệu nạp kit.
- `sim/top/`: VWF toàn mạch cho 10 chương trình (`test0_nop.vwf` … `test6_logic_shift.vwf`, `lab6_ce118.vwf`, `test8_loop.vwf`, `test9_jump2.vwf`), kèm ảnh waveform mong đợi trong `sim/top/png/` và bảng kết quả trong `sim/top/README.md`.

Thiết lập VWF toàn mạch: University Program VWF, Functional; clk chu kỳ 20 ns; reset = 1 trong 20 ns đầu; End Time theo từng file; bus ở hệ 16.
Mỗi lần đổi chương trình: chép `mif/<test>.mif` đè lên `mif/program.mif` → Start Analysis & Synthesis → chạy VWF.
Bảng kết quả mong đợi: mục 10.4 của `docs/de_bai/Huong_dan_do_an_MIPS_pipeline_Quartus.docx` và chương VI của báo cáo.
