"""Mo hinh chu ky cua mips_pipeline (dung de tinh truoc gia tri tren kit).
Theo dung cac cong thuc trong branch_unit, hazard_unit, forwarding_unit:
  Taken = Branch*Zero + BranchNE*Zero'
  IFID_Flush = Taken + Jump*Stall' ; IDEX_Flush = Taken + Stall ; PCWrite = Stall'
  Stall = ID_EX_MemRead*(ID_EX_Rt!=0)*(ID_EX_Rt==IF_ID_Rs or ID_EX_Rt==IF_ID_Rt)
Register File ghi o canh xuong (nua dau chu ky) -> ID doc duoc ngay.
Chu ky n <-> o_cycle = n-1.
"""
import re, sys

M = 0xFFFFFFFF
def s32(x): x &= M; return x - (1 << 32) if x >> 31 else x

def load_mif(path):
    rom = [0] * 256
    for line in open(path):
        line = line.split('--')[0]
        m = re.match(r'\s*([0-9A-Fa-f]+)\s*:\s*([0-9A-Fa-f]+);', line)
        if m: rom[int(m.group(1), 16)] = int(m.group(2), 16)
    return rom

RN = ['$0', '$at', '$v0', '$v1', '$a0', '$a1', '$a2', '$a3', '$t0', '$t1', '$t2', '$t3', '$t4', '$t5', '$t6', '$t7',
      '$s0', '$s1', '$s2', '$s3', '$s4', '$s5', '$s6', '$s7', '$t8', '$t9', '$k0', '$k1', '$gp', '$sp', '$fp', '$ra']
def rn(i, num=True): return f'${i}' if num else RN[i]

def dis(w, addr=None, num=True):
    if w == 0: return 'nop'
    op = w >> 26; rs = (w >> 21) & 31; rt = (w >> 16) & 31; rd = (w >> 11) & 31; sh = (w >> 6) & 31; f = w & 63
    imm = w & 0xFFFF; simm = imm - 0x10000 if imm & 0x8000 else imm
    R = lambda i: rn(i, num)
    if op == 0:
        n = {0x20: 'add', 0x22: 'sub', 0x24: 'and', 0x25: 'or', 0x27: 'nor', 0x2A: 'slt', 0: 'sll', 2: 'srl'}.get(f, '?')
        if f in (0, 2): return f'{n} {R(rd)}, {R(rt)}, {sh}'
        return f'{n} {R(rd)}, {R(rs)}, {R(rt)}'
    if op == 2: return f'j 0x{(w & 0x3FFFFFF) << 2:02X}'
    if op in (4, 5):
        tgt = '' if addr is None else f' (-> 0x{addr + 4 + simm * 4:02X})'
        return f"{'beq' if op == 4 else 'bne'} {R(rs)}, {R(rt)}, {simm}{tgt}"
    if op in (0x23, 0x2B): return f"{'lw' if op == 0x23 else 'sw'} {R(rt)}, {simm}({R(rs)})"
    n = {8: 'addi', 0x0C: 'andi', 0x0D: 'ori'}[op]
    return f'{n} {R(rt)}, {R(rs)}, {simm if op == 8 else imm}'

def ctrl(w):
    op = w >> 26; f = w & 63
    c = dict(RegWrite=0, MemtoReg=0, MemRead=0, MemWrite=0, RegDst=0, ALUSrc=0, Branch=0, BranchNE=0, op=op, f=f, Jump=0)
    if op == 0: c.update(RegWrite=1, RegDst=1)
    elif op in (8, 0x0C, 0x0D): c.update(RegWrite=1, ALUSrc=1)
    elif op == 0x23: c.update(RegWrite=1, MemtoReg=1, MemRead=1, ALUSrc=1)
    elif op == 0x2B: c.update(MemWrite=1, ALUSrc=1)
    elif op == 4: c.update(Branch=1)
    elif op == 5: c.update(BranchNE=1)
    elif op == 2: c.update(Jump=1)
    return c

BUBBLE = None

def run(rom, ncycles, ram_init=None, bugs=()):
    reg = [0] * 32
    ram = [0] * 256 if ram_init is None else list(ram_init)
    PC = 0
    ifid = dict(instr=0, pc4=0, pc=None)            # pc=None: rong / nop sau reset
    idex = dict(c=dict(ctrl(0), RegWrite=0, RegDst=0, op=-1), valid=False, instr=0, pc=None, pc4=0, rd1=0, rd2=0, imm=0, rs=0, rt=0, rd=0, bubble=True)
    exmem = dict(RegWrite=0, MemtoReg=0, MemWrite=0, MemRead=0, alu=0, wd=0, wr=0, pc=None, instr=0)
    memwb = dict(RegWrite=0, MemtoReg=0, alu=0, md=0, wr=0, pc=None, instr=0)
    tr = []
    for n in range(1, ncycles + 1):
        r = dict(n=n, cyc=n - 1, PC=PC)
        # ---- WB (canh xuong, nua dau) ----
        wbdata = memwb['md'] if memwb['MemtoReg'] else memwb['alu']
        r.update(WB_RegWrite=memwb['RegWrite'], WB_WriteReg=memwb['wr'], WB_Data=wbdata & M, WB_pc=memwb['pc'], WB_instr=memwb['instr'])
        late = 'no_th2' in bugs
        rdreg = list(reg) if late else None
        if not late and memwb['RegWrite'] and memwb['wr'] != 0: reg[memwb['wr']] = wbdata & M
        # ---- MEM ----
        r.update(MemWrite=exmem['MemWrite'], MemAddr=exmem['alu'] & 0x3FF, MemWData=exmem['wd'] & M, MEM_pc=exmem['pc'], MEM_instr=exmem['instr'])
        md = ram[(exmem['alu'] >> 2) & 255] if exmem['MemRead'] else 0
        # ---- EX ----
        c = idex['c']
        e_ok = 'no_th4' not in bugs; w_ok = 'no_th5' not in bugs
        fa = 0b10 if (e_ok and exmem['RegWrite'] and exmem['wr'] != 0 and exmem['wr'] == idex['rs']) else \
             0b01 if (w_ok and memwb['RegWrite'] and memwb['wr'] != 0 and memwb['wr'] == idex['rs']) else 0
        fb = 0b10 if (e_ok and exmem['RegWrite'] and exmem['wr'] != 0 and exmem['wr'] == idex['rt']) else \
             0b01 if (w_ok and memwb['RegWrite'] and memwb['wr'] != 0 and memwb['wr'] == idex['rt']) else 0
        pick = lambda s, v: {0: v, 1: wbdata, 2: exmem['alu']}[s] & M
        A = pick(fa, idex['rd1']); B = pick(fb, idex['rd2'])
        Bop = idex['imm'] if c['ALUSrc'] else B
        op, f = c['op'], c['f']
        if op == 0:
            res = {0x20: A + Bop, 0x22: A - Bop, 0x24: A & Bop, 0x25: A | Bop, 0x27: ~(A | Bop), 0x2A: int(s32(A) < s32(Bop)),
                   0: Bop << ((idex['imm'] >> 6) & 31), 2: (Bop & M) >> ((idex['imm'] >> 6) & 31)}.get(f, 0)
        elif op == 0x0C: res = A & Bop
        elif op == 0x0D: res = A | Bop
        elif op in (4, 5): res = A - Bop
        else: res = A + Bop
        res &= M
        zero = int(res == 0)
        taken = int((c['Branch'] and zero) or (c['BranchNE'] and not zero))
        brt = (idex['pc4'] + (s32(idex['imm']) << 2)) & M
        wr = idex['rd'] if c['RegDst'] else idex['rt']
        r.update(FwdA=fa, FwdB=fb, ALU=res, Taken=taken, EX_pc=idex['pc'], EX_instr=idex['instr'], EX_bubble=idex['bubble'], BrTarget=brt)
        # ---- ID ----
        w = ifid['instr']; ci = ctrl(w)
        rs = (w >> 21) & 31; rt = (w >> 16) & 31; rd = (w >> 11) & 31
        stall = int('no_th6' not in bugs and idex['c']['MemRead'] and idex['rt'] != 0 and (idex['rt'] == rs or idex['rt'] == rt))
        jump = ci['Jump']
        ext = (w & 0xFFFF) if (w >> 26) in (0x0C, 0x0D) else (s32((w & 0xFFFF) << 16) >> 16) & M
        jt = (ifid['pc4'] & 0xF0000000) | ((w & 0x3FFFFFF) << 2)
        r.update(ID_instr=w, ID_pc=ifid['pc'], Stall=stall, Jump=jump)
        tk_f = taken and 'no_th7' not in bugs
        ifid_flush = int(tk_f or (jump and not stall and 'no_th8' not in bugs)); idex_flush = int(tk_f or stall); pcwrite = int(not stall)
        r.update(IFID_Flush=ifid_flush, IDEX_Flush=idex_flush, PCWrite=pcwrite)
        if late and memwb['RegWrite'] and memwb['wr'] != 0: reg[memwb['wr']] = wbdata & M
        RR = rdreg if late else reg
        r['regs'] = list(reg)
        # ---- IF ----
        instr_if = rom[(PC >> 2) & 255]
        r.update(IF_instr=instr_if)
        tr.append(r)
        # ---- canh len: cap nhat ----
        nmemwb = dict(RegWrite=exmem['RegWrite'], MemtoReg=exmem['MemtoReg'], alu=exmem['alu'], md=md, wr=exmem['wr'], pc=exmem['pc'], instr=exmem['instr'])
        if exmem['MemWrite']: ram[(exmem['alu'] >> 2) & 255] = exmem['wd'] & M
        nexmem = dict(RegWrite=c['RegWrite'], MemtoReg=c['MemtoReg'], MemWrite=c['MemWrite'], MemRead=c['MemRead'], alu=res, wd=B, wr=wr,
                      pc=idex['pc'] if not idex['bubble'] else None, instr=idex['instr'] if not idex['bubble'] else 0)
        if idex_flush:
            nidex = dict(c=dict(ctrl(0), RegWrite=0, RegDst=0, op=-1), valid=False, instr=w, pc=ifid['pc'], pc4=ifid['pc4'],
                         rd1=RR[rs], rd2=RR[rt], imm=ext, rs=rs, rt=rt, rd=rd, bubble=True)
        else:
            nidex = dict(c=ci, valid=True, instr=w, pc=ifid['pc'], pc4=ifid['pc4'], rd1=RR[rs], rd2=RR[rt], imm=ext, rs=rs, rt=rt, rd=rd, bubble=False)
        if ifid_flush: nifid = dict(instr=0, pc4=0, pc=None)
        elif stall: nifid = ifid
        else: nifid = dict(instr=instr_if, pc4=PC + 4, pc=PC)
        if taken: PC = brt
        elif stall: pass
        elif jump: PC = jt
        else: PC = PC + 4
        memwb, exmem, idex, ifid = nmemwb, nexmem, nidex, nifid
    return tr, reg, ram

if __name__ == '__main__':
    rom = load_mif(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    tr, reg, ram = run(rom, n)
    for r in tr:
        ev = []
        if r['Stall']: ev.append('STALL')
        if r['Taken']: ev.append('TAKEN')
        if r['Jump'] and not r['Stall']: ev.append('JUMP')
        if r['FwdA'] or r['FwdB']: ev.append(f"F{r['FwdA']:02b}/{r['FwdB']:02b}")
        if r['WB_RegWrite'] and r['WB_WriteReg']: ev.append(f"W${r['WB_WriteReg']}={r['WB_Data']:X}")
        if r['MemWrite']: ev.append(f"M[{r['MemAddr']}]={r['MemWData']:X}")
        print(f"c{r['cyc']:3d} PC={r['PC']:03X} ID={dis(r['ID_instr']):22s} EX={'-' if r['EX_bubble'] else dis(r['EX_instr']):22s} {' '.join(ev)}")
