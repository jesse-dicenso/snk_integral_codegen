"""Static profile of the hot loops of a kernel object: per loop (backward branch), the 512-bit
double-precision instructions by kind, memory operands and stack (spill) accesses."""
import re, subprocess, sys, collections
def loops(obj, prec="pd"):
    out = subprocess.check_output(["objdump", "-d", "--no-show-raw-insn", "-C", "-M", "att", obj], text=True)
    funcs = collections.OrderedDict()
    cur = None
    for line in out.split("\n"):
        m = re.match(r"^([0-9a-f]+) <(.*)>:$", line)
        if m:
            cur = m.group(2); funcs[cur] = []
            continue
        m = re.match(r"^\s+([0-9a-f]+):\s+(\S+)\s*(.*)$", line)
        if m and cur:
            funcs[cur].append((int(m.group(1), 16), m.group(2), m.group(3)))
    res = []
    for f, ins in funcs.items():
        found = False
        for i, (a, op, args) in enumerate(ins):
            if op.startswith("j"):
                t = re.match(r"([0-9a-f]+)", args)
                if t and int(t.group(1), 16) < a:
                    lo = int(t.group(1), 16)
                    body = [x for x in ins if lo <= x[0] <= a]
                    res.append((f, lo, a, body))
                    found = True
        if not found and ins:            # one iteration (8-point tiles): the whole function is the body
            res.append((f + " [straight-line]", ins[0][0], ins[-1][0], ins))
    rows = []
    for f, lo, hi, body in res:
        c = collections.Counter()
        for _, op, args in body:
            z = "%zmm" in args
            if not z:
                continue
            c["zmm"] += 1
            mem = "(" in args
            if re.match(r"vf(n?)m(add|sub)", op) and op.endswith(prec):
                c["fma"] += 1
            elif re.match(r"v(mul)", op) and op.endswith(prec):
                c["mul"] += 1
            elif re.match(r"v(add|sub)", op) and op.endswith(prec):
                c["add"] += 1
            if mem:
                # AT&T: memory operand last = destination (store) for moves to memory
                parts = args.split(",")
                dst_mem = "(" in parts[-1]
                if dst_mem:
                    c["st"] += 1
                    if "%rsp" in parts[-1] or "%rbp" in parts[-1]:
                        c["spill_st"] += 1
                else:
                    c["ld"] += 1
                    if "%rsp" in args or "%rbp" in args:
                        if "{1to" in args or op.startswith("vbroadcast"):
                            c["stack_bcast"] += 1    # a scalar kept on the stack (e.g. a per-call coefficient), broadcast
                        else:
                            c["spill_ld"] += 1       # a full vector reloaded from the stack: a register spill
        if c["zmm"] > 20 and (c["fma"] + c["mul"] + c["add"]) > 0:
            rows.append((f[:70], hi - lo, c))
    return rows
if __name__ == "__main__":
    for obj in sys.argv[1:]:
        print("==", obj.split("/")[-1])
        for f, size, c in sorted(loops(obj), key=lambda r: -r[2]["zmm"])[:6]:
            print(f"  {c['zmm']:5d} zmm: fma {c['fma']:4d} mul {c['mul']:4d} add {c['add']:4d} | ld {c['ld']:4d} st {c['st']:4d} | spill ld {c['spill_ld']:4d} st {c['spill_st']:4d}   {f}")
