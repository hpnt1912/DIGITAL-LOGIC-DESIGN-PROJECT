# Bộ xử lý MIPS pipeline 5 tầng có xử lý xung đột – CE118

Đồ án môn **Thiết kế luận lý số (CE118)** – UIT. Bộ xử lý MIPS 32 bit, 5 tầng IF – ID – EX – MEM – WB, vẽ bằng sơ đồ khối (.bdf) trên **Quartus II 13.0 SP1**, chip **Cyclone II EP2C35F672C6** (kit DE2). Phần cứng tự xử lý 8 trường hợp xung đột: 3 cấu trúc, 3 dữ liệu (forwarding, stall), 2 điều khiển (flush).

| | |
|---|---|
| Báo cáo | [`docs/bao_cao/Bao_cao_do_an_MIPS_pipeline.docx`](docs/bao_cao/) (kèm bản PDF) |
| Sơ đồ datapath | [`docs/so_do/`](docs/so_do/) |
| Mô phỏng 10 chương trình | [`sim/top/README.md`](sim/top/README.md) |
| Nạp kit DE2 | [`docs/de2_kit/DE2_huong_dan.md`](docs/de2_kit/DE2_huong_dan.md) |
| Thuyết trình | [`docs/thuyet_trinh/`](docs/thuyet_trinh/) |

## Mở project

1. Clone về đường dẫn **không dấu, không khoảng trắng**:
   ```
   git clone https://github.com/hpnt1912/DIGITAL-LOGIC-DESIGN-PROJECT.git D:\mips_pipeline
   ```
2. Mở `mips_pipeline.qpf`. Project có 2 revision (Project → Revisions):

| Revision | Top-level | Dùng để |
|---|---|---|
| `mips_pipeline` | `mips_pipeline.bdf` | Mô phỏng VWF |
| `de2_top` | `de2_top.bdf` (bọc mips_pipeline, 87 chân) | Nạp kit DE2 |

3. Chọn chương trình: chép `mif/<tên>.mif` đè lên `mif/program.mif` → biên dịch → chạy VWF trong `sim/top/` (hoặc nạp `de2_top.sof`).

## Cấu trúc thư mục

```
mips_pipeline.qpf / .qsf / .sdc   project, cài đặt chip, ràng buộc clock 20 ns
mips_pipeline.bdf / .bsf          mạch hoàn chỉnh (top-level mô phỏng)
de2_top.bdf / .qsf                mạch nạp kit DE2 (revision de2_top)
blocks/basic/                     khối cơ bản: thanh ghi, MUX, bộ cộng, giải mã, so sánh
blocks/                           khối chức năng: control, ALU, register file,
                                  thanh ghi pipeline, forwarding/hazard/branch unit, 5 tầng
ip/                               khối MegaWizard: ROM, RAM, LPM_MUX, bộ đếm, hằng số
mif/                              chương trình nạp ROM (xem mif/README.md)
sim/tv1, tv2, tv3/                VWF kiểm tra từng khối
sim/top/                          VWF toàn mạch + ảnh waveform mong đợi (png/)
sim/model/                        mô hình chu kỳ và script vẽ giản đồ pipeline (Python)
docs/bao_cao/                     báo cáo (.docx, .pdf) và bản LaTeX
docs/so_do/                       sơ đồ datapath (.pdf, .png, .svg)
docs/thuyet_trinh/                slide và tài liệu ôn tập thuyết trình
docs/de2_kit/                     hướng dẫn nạp kit, file đối chiếu, giản đồ pipeline (hinh/)
docs/de_bai/                      đề bài CE118, Lab 06, tài liệu hướng dẫn đồ án
docs/ghi_chu/                     ghi chú kỹ thuật (ghép top-level, mở rộng Lab 06)
docs/thanh_vien/                  sổ tay, nhật ký riêng của từng thành viên
```

## Kết quả chính

| | |
|---|---|
| Tài nguyên | 3 654 LE (11 %), 16 384 bit bộ nhớ |
| Fmax | 45,03 MHz (TimeQuest, Slow Model; clock thiết kế 50 MHz) |
| Kiểm chứng | 10 chương trình toàn mạch + VWF từng khối, kết quả khớp bảng mong đợi |

## Quy tắc làm việc

- **Pull trước khi sửa**, mỗi file `.bdf` chỉ một người sửa tại một thời điểm.
- Gặp xung đột khi Pull/merge: xử lý xong mới commit – **không commit file còn dòng `<<<<<<<`, `=======`, `>>>>>>>`**.
- Không push thư mục biên dịch (`db/`, `incremental_db/`, `output_files/`, `simulation/`) – đã có `.gitignore`.
- Đổi qua lại 2 revision bằng **Project → Revisions**, không dùng *Set as Top-Level Entity* trên revision `mips_pipeline`.
- Đóng Word/WPS trước khi Pull để Git ghi đè được file báo cáo.
