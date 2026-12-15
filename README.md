# DIGITAL-LOGIC-DESIGN-PROJECT

Hiện thực bộ xử lý MIPS pipeline 5 tầng có xử lý các xung đột.

## Project Quartus

- Công cụ: **Quartus II 13.0 SP1**, chip **Cyclone II EP2C35F672C6** (kit DE2), mô phỏng VWF/ModelSim-Altera.
- Mở project: `mips_pipeline.qpf`. Top-level: `mips_pipeline.bdf` (TV1 tạo).
- Clone về đường dẫn **không dấu, không khoảng trắng**:

```
git clone https://github.com/hpnt1912/DIGITAL-LOGIC-DESIGN-PROJECT.git D:\mips_pipeline
```

## Cấu trúc thư mục

```
mips_pipeline.qpf / .qsf / .sdc   project, cài đặt chip, ràng buộc clock
mips_pipeline.bdf                 sơ đồ top-level (TV1)
blocks/basic/                     khối cơ bản (thanh ghi, MUX, bộ cộng, giải mã, so sánh)
blocks/                           khối chức năng (control, ALU, register file, thanh ghi pipeline, xung đột)
ip/                               khối thư viện MegaWizard (ROM, RAM, LPM_MUX, bộ đếm)
mif/                              chương trình test (.mif)
sim/                              kịch bản mô phỏng (.vwf)
docs/de_bai/                      đề bài CE118 + tài liệu hướng dẫn đồ án (.pdf/.docx)
docs/tv2_thang/                   sổ tay, nhật ký, bảng chân, báo cáo datapath của TV2
docs/                             tài liệu, ảnh sơ đồ, waveform, báo cáo
```

## Nạp kit DE2

- Revision `de2_top` (Project → Revisions), chương trình demo `mif/demo8_de2.mif` (đủ 8 trường hợp xung đột).
- Các bước nạp: `docs/DE2_huong_dan.md`. Bảng đối chiếu từng lần nhấn, giải thích và bảng chân: `docs/DE2_doi_chieu_khi_test_kit.md`.

## Quy tắc làm việc

- Mỗi người làm trên branch riêng, mỗi file `.bdf` chỉ một người sửa.
- Không push thư mục biên dịch (db/, incremental_db/, output_files/, simulation/) – đã có `.gitignore`.
- Khi dùng *Set as Top-Level Entity* để test riêng một khối, **đặt lại mips_pipeline làm top-level trước khi commit** `mips_pipeline.qsf`.
