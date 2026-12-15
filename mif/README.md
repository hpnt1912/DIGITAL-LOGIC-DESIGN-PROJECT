# mif – chương trình test (TV1 quản lý)

`program.mif` là file ROM đang dùng. Muốn chạy test nào thì chép đè file test đó lên `program.mif` rồi biên dịch lại.
Các file dự kiến: test0_nop, test1_forwarding, test2_loaduse, test3_branch, test4_array, test5_jump, data_zero.

Chạy trên kit DE2:
- `demo8_de2.mif` (chính): đủ 8 trường hợp xung đột, kết quả \$1 – \$7 = 5, 3, 8, 8, 3, 7, F.
- `lab6_de2.mif` (phụ): Lab 06 + vòng dừng `beq $0, $0, done`.

Xem `docs/DE2_huong_dan.md` và `docs/DE2_doi_chieu_khi_test_kit.md`.
