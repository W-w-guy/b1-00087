# -*- coding: utf-8 -*-
"""mutate.py — 6 处变异：改坏引擎后 verify 必须变红（在临时副本里做，不动交付树）
用法: python tools/mutate.py
"""
import os, sys, json, shutil, tempfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUT = [
    ("M01", "reference/app.js",
     'if (st.f2 && it.f2 !== st.f2) { return false; }',
     'if (false) { return false; }', "两维筛选退化成只按 f1 -> V11 必红"),
    ("M02", "reference/app.js",
     'if (sortKey === "price_asc") { out.sort(function (a, b) { return a.price_fen - b.price_fen',
     'if (sortKey === "price_asc") { out.sort(function (a, b) { return b.price_fen - a.price_fen', "价格升序变降序 -> V12 必红"),
    ("M03", "reference/app.js",
     'var PAGE_SIZE = 8;',
     'var PAGE_SIZE = 12;', "每页 8 -> 12 -> V15/V20 必红"),
    ("M04", "reference/app.js",
     'if (!isSelectable(it)) { btn.disabled = true; }',
     'if (!isSelectable(it)) { }', "下架不禁选 -> V16 必红"),
    ("M05", "reference/app.js",
     'if (!/^1[3-9]\\d{9}$/.test(String(v.phone || "").trim())) { errs.push(t("err.phone")); }',
     'if (!/^1[3-9]\\d{8}$/.test(String(v.phone || "").trim())) { errs.push(t("err.phone")); }', "手机号 11 位 -> 10 位 -> V17 必红"),
    ("M06", "data.json",
     '"code": "%(first_code)s"',
     '"code": "%(first_code)s_X"', "改一个编号 -> V02/V31 必红"),
]


def run_verify(dst):
    r = subprocess.run([sys.executable, os.path.join(dst, "tools", "verify.py")], cwd=dst,
                       capture_output=True, text=True, encoding="utf-8", timeout=300)
    return r.returncode, r.stdout


def main():
    data = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    first_code = data[0]["code"]
    caught = missed = 0
    for mid, rel, old, new, desc in MUT:
        tmp = tempfile.mkdtemp(prefix="b1_mut_")
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "dist", "*.zip", "_*"))
        p = os.path.join(dst, rel)
        src = open(p, encoding="utf-8").read()
        old2 = old % {"first_code": first_code} if "%(first_code)s" in old else old
        new2 = new % {"first_code": first_code} if "%(first_code)s" in new else new
        if old2 not in src:
            print("[INVALID] %s 锚点没命中: %s" % (mid, rel), flush=True)
            missed += 0
            continue
        src = src.replace(old2, new2, 1)
        open(p, "w", encoding="utf-8", newline="\n").write(src)
        rc, out = run_verify(dst)
        fails = [l for l in out.splitlines() if l.startswith("[FAIL]")]
        if rc != 0 and fails:
            caught += 1
            print("[CAUGHT ] %s %s | %s | %d 条 FAIL: %s" % (mid, desc, rel, len(fails), fails[0][:110]), flush=True)
        else:
            print("[MISSED ] %s %s | rc=%s" % (mid, desc, rc), flush=True)
    print("MUTATION 抓到 %d/%d（每条 CAUGHT = 故意改坏后 verify 正确地变红）" % (caught, len(MUT)), flush=True)
    return 0 if caught == len(MUT) else 1


if __name__ == "__main__":
    sys.exit(main())
