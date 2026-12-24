# -*- coding: utf-8 -*-
"""pack.py — 生成 SHA256SUMS 与 dist/<pkg>.zip（幂等：固定 zip 时间戳）
用法: python tools/pack.py
"""
import os, sys, json, hashlib, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.basename(ROOT)
SKIP_DIRS = {"__pycache__", ".pytest_cache", "dist", ".git"}
SKIP_EXT = {".zip", ".pyc"}
SUMS_SKIP_DIRS = {"__pycache__", ".pytest_cache", "dist", "docs"}
SKIP_NAMES = {"SHA256SUMS", ".verify.lock"}


def walk():
    out = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("_"))
        for fn in sorted(files):
            if fn.startswith("_") and fn not in ("__init__.py", "__main__.py"):
                continue
            if os.path.splitext(fn)[1] in SKIP_EXT or fn in SKIP_NAMES:
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if os.path.getsize(p) == 0:
                continue
            out.append(rel)
    return out


def sums_files():
    return [r for r in walk() if r.split("/")[0] not in SUMS_SKIP_DIRS and not r.endswith(".log")]


def sha(rel):
    return hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()


def main():
    fs = sums_files()
    lines = ["%s  %s" % (sha(r), r) for r in sorted(fs)]
    with open(os.path.join(ROOT, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    allf = sorted(walk() + ["SHA256SUMS"])
    dist = os.path.join(ROOT, "dist")
    os.makedirs(dist, exist_ok=True)
    zp = os.path.join(dist, PKG + ".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in allf:
            zi = zipfile.ZipInfo(PKG + "/" + rel, date_time=(2026, 3, 2, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, open(os.path.join(ROOT, rel), "rb").read())
    print("pack ok files=%d sums=%d zip=%s bytes=%d sha256=%s" % (
        len(allf), len(lines), os.path.basename(zp), os.path.getsize(zp), sha_of(zp)))
    return 0


def sha_of(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


if __name__ == "__main__":
    sys.exit(main())
