import sys, re
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipe_model import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
plt.rcParams['font.family'] = 'DejaVu Serif'
plt.rcParams['text.parse_math'] = False

ROM = load_mif(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mif', 'demo8_de2.mif'))
TR, _, _ = run(ROM, 26)
COL = {'IF': '#DCE6F2', 'ID': '#E2EFDA', 'EX': '#FCE4D6', 'MEM': '#E4DFEC', 'WB': '#EDEDED'}
NAMES = {0x00: 'addi $1, $0, 5', 0x04: 'addi $2, $0, 3', 0x08: 'add $3, $1, $2', 0x0C: 'sw $3, 0($0)', 0x10: 'lw $4, 0($0)',
         0x14: 'sub $5, $4, $1', 0x18: 'j 0x24', 0x1C: 'addi $1, $0, 0xFF', 0x20: 'addi $4, $0, 0xAA', 0x24: 'beq $5, $2, 3',
         0x28: 'addi $2, $0, 0xEE', 0x2C: 'addi $4, $0, 0xDD', 0x30: 'addi $1, $0, 0xCC', 0x34: 'addi $6, $5, 4',
         0x38: 'or $7, $6, $3', 0x3C: 'done: beq $0, $0, done', 0x40: 'nop (ô 10)', 0x44: 'nop (ô 11)'}

def line_of(pc): return 12 + pc // 4 if pc < 0x40 else 28

def build_rows(N):
    """Moi lan nap lenh (IF) -> 1 dong; cells: {cc: text}"""
    rows = []
    prev = None
    for r in TR[:N]:
        c0, pc = r['cyc'], r['PC']
        if prev is not None and prev == pc and TR[c0 - 1]['Stall']:
            continue
        prev = pc
        cells = {c0 + 1: 'IF'}
        c = c0 + 1; stage = 'IF'
        while c < N:
            q = TR[c]
            if stage == 'IF':
                if q['ID_pc'] == pc: cells[c + 1] = 'ID'; stage = 'ID'
                elif TR[c - 1]['Stall'] and q['PC'] == pc: cells[c + 1] = 'IF giữ'; c += 1; continue
                else: cells[c + 1] = 'X'; break
            elif stage == 'ID':
                if q['ID_pc'] == pc and TR[c - 1]['Stall']: cells[c + 1] = 'ID giữ'; c += 1; continue
                if q['EX_pc'] == pc and not q['EX_bubble']: cells[c + 1] = 'EX'; stage = 'EX'
                else: cells[c + 1] = 'X'; break
            elif stage == 'EX': cells[c + 1] = 'MEM'; stage = 'MEM'
            elif stage == 'MEM': cells[c + 1] = 'WB'; stage = 'WB'
            else: break
            c += 1
        rows.append(dict(pc=pc, name=NAMES.get(pc, '?'), cells=cells, kind='instr'))
        # chen dong bubble ngay sau lenh bi stall
        for cc, t in cells.items():
            if t == 'ID giữ':
                rows.append(dict(pc=None, name='bubble (do stall)', cells={cc + 0: 'bubble EX', cc + 1: 'bubble MEM', cc + 2: 'bubble WB'}, kind='bubble'))
    return rows

def key(rows, pc, nth=0):
    k = [i for i, r in enumerate(rows) if r['pc'] == pc]
    return k[nth]

def draw(rows, cc0, cc1, arrows, events, title, fname, notes=None, label_w=4.3, show_line=True, rowsel=None):
    if rowsel is not None: rows = [rows[i] for i in rowsel]
    nC = cc1 - cc0 + 1; nR = len(rows)
    cw, rh = 1.0, 0.62
    W = label_w + nC * cw
    H = (nR + 1) * rh + (rh if events else 0)
    fig_w = min(W * 0.78, 22); scale = fig_w / W
    fig_h = (H + (1.7 + 0.30 * (len(notes or []) + sum(1 for a in arrows if a[4])))) * scale * 1.05 + 0.2
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_xlim(-0.05, W + 0.05)
    ax.set_ylim(-(0.25 + 0.30 * (len(notes or []) + sum(1 for a in arrows if a[4])) + 1.35), H + 0.75)
    ax.axis('off')
    fs = 10.5
    top = H
    ax.text(W / 2, top + 0.42, title, ha='center', va='center', fontsize=fs + 2.5, fontweight='bold')
    # header
    def cell(x, y, w, h, fc, txt='', bold=False, color='black', hatch=None, size=fs, ec='black'):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=0.8, hatch=hatch))
        if txt: ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', fontsize=size, fontweight='bold' if bold else 'normal', color=color)
    y = top - rh
    cell(0, y, label_w, rh, '#D9D9D9', 'Lệnh \\ Chu kỳ', True)
    for i in range(nC):
        cc = cc0 + i
        ax.add_patch(Rectangle((label_w + i * cw, y), cw, rh, facecolor='#D9D9D9', edgecolor='black', lw=0.8))
        ax.text(label_w + i * cw + cw / 2, y + rh * 0.62, f'CC{cc}', ha='center', va='center', fontsize=fs, fontweight='bold')
        ax.text(label_w + i * cw + cw / 2, y + rh * 0.24, f'o_cycle {cc - 1}', ha='center', va='center', fontsize=fs - 4, color='#444')
    pos = {}
    for j, r in enumerate(rows):
        y = top - rh * (j + 2)
        lab = r['name'] if r['kind'] == 'bubble' else (f"{r['pc']:02X}: {r['name']}" + (f"   [dòng {line_of(r['pc'])}]" if show_line else ''))
        if r['kind'] == 'skip': lab = f"{r['pc']:02X}: {r['name']}   [dòng {line_of(r['pc'])}] – bị nhảy qua, không nạp"
        cell(0, y, label_w, rh, 'white' if r['kind'] == 'instr' else '#F7F7F7')
        ax.text(0.08, y + rh / 2, lab, ha='left', va='center', fontsize=fs - 0.5, style='normal' if r['kind'] == 'instr' else 'italic',
                color='black' if r['kind'] == 'instr' else '#666')
        for i in range(nC):
            cc = cc0 + i; x = label_w + i * cw
            t = r['cells'].get(cc)
            if t is None: cell(x, y, cw, rh, 'white'); continue
            if t == 'X': cell(x, y, cw, rh, '#CFCFCF', '× hủy', False, '#C00000')
            elif t.startswith('bubble'):
                cell(x, y, cw, rh, 'white', '', hatch='///', ec='black')
                ax.text(x + cw / 2, y + rh / 2, t.split()[1], ha='center', va='center', fontsize=fs - 1, color='#666',
                        bbox=dict(facecolor='white', edgecolor='none', pad=0.5))
            elif t.endswith('giữ'):
                st = t.split()[0]
                cell(x, y, cw, rh, COL[st], '', hatch='..')
                ax.text(x + cw / 2, y + rh / 2, f'{st}\n(giữ)', ha='center', va='center', fontsize=fs - 1.5, fontweight='bold',
                        bbox=dict(facecolor=COL[st], edgecolor='none', pad=0.3))
            else: cell(x, y, cw, rh, COL[t], t, True)
            pos[(j, cc)] = (x, y)
    if events:
        y = top - rh * (nR + 2)
        cell(0, y, label_w, rh, '#FFF2CC', 'Xử lý xung đột', True)
        for i in range(nC):
            cc = cc0 + i; x = label_w + i * cw
            cell(x, y, cw, rh, '#FFF2CC', events.get(cc, ''), True, '#7F3F00', size=fs - 3.5)
    # arrows
    badges = []
    for (ja, jb, cc, kind, lab) in arrows:
        ra = rows.index(ja) if isinstance(ja, dict) else ja
        rb = rows.index(jb) if isinstance(jb, dict) else jb
        x = label_w + (cc - cc0) * cw
        ya = top - rh * (ra + 2) + rh / 2; yb = top - rh * (rb + 2) + rh / 2
        colr = {'exmem': '#C00000', 'memwb': '#0050B0', 'rf': '#2E7D32', 'haz': '#B8860B'}[kind]
        if kind in ('exmem', 'memwb'):
            # cheo: tu cuoi o EX (EX/MEM) hoac cuoi o MEM (MEM/WB) cua lenh truoc o chu ky cc-1
            #       sang dau o EX cua lenh sau o chu ky cc (giong hinh trong sach)
            n_in = sum(1 for a in arrows if a[2] == cc and a[1] == jb and a[3] in ('exmem', 'memwb'))
            k_in = [a for a in arrows if a[2] == cc and a[1] == jb and a[3] in ('exmem', 'memwb')].index((ja, jb, cc, kind, lab))
            xs = x - cw * 0.03; ys = ya - rh * 0.05
            xe = x + cw * (0.16 + 0.20 * k_in); ye = yb + rh * 0.12
            ar = FancyArrowPatch((xs, ys), (xe, ye), arrowstyle='-|>', mutation_scale=18, lw=2.8, color=colr,
                                 connectionstyle='arc3,rad=0.0', zorder=5)
            ax.add_patch(ar)
            ax.add_patch(plt.Circle((xs, ys), 0.07, color=colr, zorder=6))
            bx, by = x - cw * 0.17, ya - rh * 0.33
        else:
            xa = x + cw * 0.30; xb = x + cw * 0.30
            ar = FancyArrowPatch((xa, ya - rh * 0.28), (xb, yb + rh * 0.30), arrowstyle='-|>', mutation_scale=14, lw=2.0, color=colr,
                                 connectionstyle='arc3,rad=-0.25', zorder=5)
            ax.add_patch(ar)
            bx, by = x + cw * 0.08, (ya + yb) / 2
        if lab:
            badge = str(len(badges) + 1)
            badges.append((badge, lab, colr))
            ax.text(bx, by, badge, ha='center', va='center', fontsize=fs - 1, color='white', fontweight='bold',
                    bbox=dict(facecolor=colr, edgecolor='white', boxstyle='circle,pad=0.18'), zorder=7)
    # legend (2 dong)
    ly = -0.55
    items = [('IF', COL['IF']), ('ID', COL['ID']), ('EX', COL['EX']), ('MEM', COL['MEM']), ('WB', COL['WB'])]
    lx = 0.0
    for n, cc_ in items:
        cell(lx, ly, 0.7, 0.42, cc_, n, True, size=fs - 2); lx += 0.78
    cell(lx, ly, 0.9, 0.42, '#CFCFCF', '× hủy', False, '#C00000', size=fs - 2); lx += 1.0
    cell(lx, ly, 0.9, 0.42, 'white', '', hatch='///'); ax.text(lx + 1.0, ly + 0.21, 'bubble (ctrl = 0, không ghi gì)', va='center', fontsize=fs - 2); lx += 4.2
    cell(lx, ly, 0.7, 0.42, COL['ID'], '', hatch='..'); ax.text(lx + 0.8, ly + 0.21, 'giữ lại do stall', va='center', fontsize=fs - 2)
    ly2 = ly - 0.42; lx = 0.0
    for kind, txt in [('exmem', 'forward EX/MEM (10)'), ('memwb', 'forward MEM/WB (01)'), ('rf', 'ghi trước – đọc sau (TH2)')]:
        colr = {'exmem': '#C00000', 'memwb': '#0050B0', 'rf': '#2E7D32'}[kind]
        ax.add_patch(FancyArrowPatch((lx, ly2 + 0.21), (lx + 0.7, ly2 + 0.21), arrowstyle='-|>', mutation_scale=12, lw=2, color=colr))
        ax.text(lx + 0.8, ly2 + 0.21, txt, va='center', fontsize=fs - 2, color=colr); lx += 3.6
    yy = ly2 - 0.38
    for b, lab, colr in badges:
        ax.text(0.12, yy, b, ha='center', va='center', fontsize=fs - 2, color='white', fontweight='bold', bbox=dict(facecolor=colr, edgecolor='white', boxstyle='circle,pad=0.15'))
        ax.text(0.32, yy, lab, ha='left', va='center', fontsize=fs - 1, color=colr, fontweight='bold'); yy -= 0.30
    for k, n in enumerate(notes or []):
        ax.text(0.0, yy - 0.30 * k, n, ha='left', va='center', fontsize=fs - 1)
    fig.savefig(fname, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', fname)

if __name__ == '__main__':
    out = sys.argv[1]
    R = build_rows(21)[:20]
    ev = {5: 'TH4\nTH5', 6: 'TH4', 7: 'TH6 Stall\nTH1', 8: 'bubble\nTH1', 9: 'TH5\nTH8 j', 10: 'hủy 1\nPC=24',
          11: 'TH2', 12: 'TH7\nTH3', 13: 'hủy 2\nPC=34', 16: 'TH4', 17: 'TH7', 18: 'hủy 2\nPC=3C', 20: 'TH7'}
    arrows = [(0, 2, 5, 'memwb', ''), (1, 2, 5, 'exmem', ''), (2, 3, 6, 'exmem', ''), (4, 5, 9, 'memwb', ''), (5, 9, 11, 'rf', ''), (12, 13, 16, 'exmem', '')]
    draw(R, 1, 20, arrows, ev, 'Giản đồ pipeline toàn chương trình demo8_de2.mif (CC n = chu kỳ n, o_cycle = n − 1)', out + '/hinh_0_toan_chuong_trinh.png',
         notes=['Mũi tên đỏ: kết quả vừa tính ở cuối ô EX được chốt vào EX/MEM rồi đưa thẳng vào đầu EX của lệnh ngay sau (TH4). Mũi tên xanh: từ cuối ô MEM (thanh ghi MEM/WB) vào EX của lệnh cách 2 (TH5).',
                'Mũi tên lá: TH2 (ghi nửa đầu, đọc nửa sau). TH1: ROM và RAM riêng nên sw/lw ở MEM không chặn IF. TH3: CC12 tính ALU, PC + 4 và địa chỉ đích cùng lúc.',
                'Kết quả cuối: $1 = 5, $2 = 3, $3 = 8, $4 = 8, $5 = 3, $6 = 7, $7 = F, RAM[0] = 8. Lệnh cuối (or $7) ghi xong ở CC18 (o_cycle 17); từ CC15 trở đi là vòng done lặp mỗi 3 chu kỳ.'], label_w=5.2)
    # 1 forwarding
    draw(R, 1, 8, [(0, 2, 5, 'memwb', 'ForwardA = 01: $1 lấy từ MEM/WB'), (1, 2, 5, 'exmem', 'ForwardB = 10: $2 lấy từ EX/MEM'),
                   (2, 3, 6, 'exmem', 'ForwardB = 10: $3 (dữ liệu ghi) từ EX/MEM')],
         {5: 'TH4\nTH5', 6: 'TH4'}, 'TH4 + TH5 – Forwarding (lệnh 00 – 0C)', out + '/hinh_1_forwarding.png', rowsel=[0, 1, 2, 3], label_w=5.0,
         notes=['CC5: add ở EX cần $1 (addi ở WB, chưa ghi kịp) và $2 (addi ở MEM). Trên kit: o_cycle 4 → SW 14 = 6, SW 2 = 00000008.',
                'CC6: sw ở EX cần $3 do add vừa tính (đang ở MEM). Trên kit: o_cycle 5 → SW 14 = 2.'])
    # 2 stall
    sel = [3, 4, 5, 6, 7]
    draw(R, 4, 12, [(1, 2, 9, 'memwb', 'ForwardA = 01: $4 = 8 từ MEM/WB')], {7: 'Stall=1\nTH1', 8: 'bubble\nTH1', 9: 'TH5'},
         'TH6 – Stall load-use (lw $4 rồi sub dùng $4)', out + '/hinh_2_stall.png', rowsel=sel, label_w=5.0,
         notes=['CC7: lw ở EX (MemRead = 1, Rt = 4), sub ở ID có Rs = 4 → Stall = 1: giữ PC, giữ IF/ID, xóa ctrl của ID/EX (bubble).',
                'lw chỉ có dữ liệu sau khi đọc RAM ở MEM (CC8), sub cần ở đầu EX → chờ 1 chu kỳ, CC9 mới forward được từ MEM/WB.',
                'Trên kit: o_cycle 6 LEDG[0] sáng; o_cycle 7 PC vẫn 18, SW 1 vẫn 00812822; o_cycle 8 SW 14 = 4.'])
    # 3 j
    Rj = [R[5], R[6], R[7], R[8], dict(pc=0x20, name='addi $4, $0, 0xAA', cells={}, kind='skip'), R[9]]
    draw(Rj, 6, 14, [], {9: 'Jump=1\nj ở ID', 10: 'hủy 1\nPC=24'}, 'TH8 – Flush 1 lệnh khi gặp j (lệnh 18)', out + '/hinh_3_jump.png', label_w=7.4,
         notes=['CC9: j ở ID → Jump = 1, MUX Jump chọn JTarget = 0x24, IFID_Flush = Jump · Stall′ = 1. Lệnh 1C (đã nạp ở IF) bị xóa thành nop.',
                'Lệnh 20 không bao giờ được nạp. Chỉ mất 1 chu kỳ. Trên kit: o_cycle 8 SW 1 = 08000009; o_cycle 9 PC = 24, SW 1 = 00000000.'])
    # 4 beq
    Rb = [R[5], R[7], R[9], R[10], R[11], dict(pc=0x30, name='addi $1, $0, 0xCC', cells={}, kind='skip'), R[12]]
    draw(Rb, 8, 17, [(0, 2, 11, 'rf', 'TH2: sub ghi $5 nửa đầu, beq đọc nửa sau')], {11: 'TH2', 12: 'Taken\nTH3', 13: 'hủy 2\nPC=34'},
         'TH7 + TH2 – beq nhảy, flush 2 lệnh (lệnh 24)', out + '/hinh_4_beq.png', label_w=7.4,
         notes=['CC11: sub ở WB ghi $5 = 3 ở cạnh xuống, beq ở ID đọc ngay ở nửa sau (TH2). sub cách beq 3 vị trí nên không forward được.',
                'CC12: beq ở EX: 3 − 3 = 0 → Zero = 1 → Taken = 1. Cùng lúc add32 tính đích 0x28 + 3·4 = 0x34, incre32 tính 0x30 (TH3).',
                'Lệnh 28 (đang ở ID) và 2C (đang ở IF) bị xóa; lệnh 30 bị nhảy qua. Mất 2 chu kỳ. Trên kit: o_cycle 11 LEDG[1] sáng; o_cycle 12 PC = 34.'])
    # 5 done loop
    draw(R, 14, 20, [(0, 1, 16, 'exmem', 'ForwardA = 10: $6 từ EX/MEM')], {16: 'TH4', 17: 'Taken', 18: 'hủy 2\nPC=3C', 20: 'Taken'},
         'TH4 và vòng dừng done (lệnh 34 – 3C)', out + '/hinh_5_vong_done.png', rowsel=[12, 13, 14, 15, 16, 17, 18, 19], label_w=5.6,
         notes=['CC16: or ở EX lấy $6 = 7 do addi ngay trước vừa tính (EX/MEM) → 7 OR 8 = F. Trên kit: o_cycle 15 SW 14 = 8.',
                'done: beq $0, $0, done luôn nhảy về chính nó → mỗi vòng 3 chu kỳ, xóa 2 nop. Trên kit: LEDG[1] sáng ở o_cycle 16, 19, 22 …'])

