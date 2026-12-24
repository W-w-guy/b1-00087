# -*- coding: utf-8 -*-
"""pii_scan.py — 扫描包内文本文件里的手机号/邮箱/身份证/银行卡形态，必须 0 命中
用法: python tools/pii_scan.py
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"__pycache__", ".pytest_cache", "dist", ".git", "docs"}
TEXT_EXT = {".py", ".md", ".json", ".js", ".html", ".css", ".txt", ".yml", ".yaml"}
# 样例字符串用拼接，避免本文件自己被命中
PHONE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
IDCARD = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
BANK = re.compile(r"(?<!\d)\d{16,19}(?!\d)")


def main():
    scanned = 0
    hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith("_")]
        for fn in files:
            if os.path.splitext(fn)[1] not in TEXT_EXT:
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            t = open(p, encoding="utf-8", errors="replace").read()
            scanned += 1
            for nm, rx in (("phone", PHONE), ("email", MAIL), ("idcard", IDCARD), ("bank", BANK)):
                for m in rx.findall(t):
                    hits.append((rel, nm))
    print("PII scanned=%d hits=%d %s" % (scanned, len(hits), hits[:5]))
    return 0 if not hits else 1


if __name__ == "__main__":
    sys.exit(main())
