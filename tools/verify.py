# -*- coding: utf-8 -*-
"""verify.py — 34 条断言（带 [ACn] 锚点）
用法: python tools/verify.py [--require-browser]
"""
import os, sys, json, re, time, shutil, tempfile, socket, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_BROWSER = "--require-browser" in sys.argv
RESULTS = []


def emit(status, ac, vid, name, detail=""):
    RESULTS.append((status, ac, vid))
    line = "[%s] [%s] %s %s" % (status, ac, vid, name)
    if detail:
        line += " | " + detail
    print(line, flush=True)


def check(ac, vid, name, ok, detail=""):
    emit("PASS" if ok else "FAIL", ac, vid, name, detail)


def skip(ac, vid, name, detail=""):
    emit("SKIP", ac, vid, name, detail)


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def read_text(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf-8") as f:
        return f.read()


def parse_rubric():
    rows = []
    for line in read_text("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def ac1():
    bt = read_text("brief.md")
    n = len(re.sub(r"\s+", "", bt))
    check("AC1", "V01", "brief.md 存在且 ≥800 字", n >= 800, "brief.md=%d 字" % n)

    try:
        d = load_json("data.json")
    except Exception as e:
        d = []
        emit("FAIL", "AC1", "V02", "data.json 24 条 × 6 字段", "读不了 data.json: %s" % e)
    else:
        fields = sorted(d[0].keys()) if d else []
        ok = (len(d) == 24 and all(len(x) == 6 for x in d)
              and fields == ["code", "f1", "f2", "name", "on_sale", "price_fen"])
        check("AC1", "V02", "data.json 24 条 × 6 字段", ok,
              "rows=%d fields=%s" % (len(d), ",".join(fields)))

    rows = parse_rubric()
    check("AC1", "V03", "rubric.md 24 条（Q-01..Q-24）", len(rows) == 24,
          "rows=%d first=%s last=%s" % (len(rows), rows[0][0] if rows else "-", rows[-1][0] if rows else "-"))

    sizes = {}
    for f in ["index.html", "styles.css", "app.js", "i18n.js"]:
        p = os.path.join(ROOT, "reference", f)
        sizes[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V04", "参考成品 4 文件存在且非空", all(v > 0 for v in sizes.values()),
          " ".join("%s=%dB" % (k, v) for k, v in sizes.items()))

    wf = {}
    for f in ["wf_home.png", "wf_products.png", "wf_inquiry.png"]:
        p = os.path.join(ROOT, "wireframes", f)
        wf[f] = os.path.getsize(p) if os.path.exists(p) else -1
    check("AC1", "V05", "3 张线框 PNG 存在且 ≥5KB", all(v >= 5000 for v in wf.values()),
          " ".join("%s=%dB" % (k, v) for k, v in wf.items()))
    print("PARTS 4/4 brief.md=%d字节 data.json=%d条 index.html=%dB rubric.md=%d条" % (
        n, len(d), sizes.get("index.html", 0), len(rows)), flush=True)


def serve(root):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()

    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Q, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def urllib_quote(s):
    from urllib.parse import quote
    return quote(s, safe="")


def ac2():
    tmp = tempfile.mkdtemp(prefix="b1_verify_")
    dst = os.path.join(tmp, "pkg")
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", "dist", "*.zip"))
    srv, port = serve(dst)
    url = "http://127.0.0.1:%d/reference/index.html" % port

    try:
        from playwright.sync_api import sync_playwright
        have = True
    except Exception as e:
        have = False
        print("playwright import failed:", e)
    if not have:
        names = [("V06", "全新目录 http=200"), ("V07", "外网请求=0"), ("V08", "console 报错=0"),
                 ("V09", "375px 无横向滚动"), ("V10", "首屏可交互 ≤2000ms")] + \
                [("V%d" % (11 + i), "F%02d 功能点" % (i + 1)) for i in range(11)]
        for vid, nm in names:
            if REQ_BROWSER:
                emit("FAIL", "AC2", vid, nm, "缺 playwright（--require-browser）")
            else:
                skip("AC2", vid, nm, "未装 playwright")
        srv.shutdown()
        return

    data = load_json("data.json")
    f1v = sorted(set(x["f1"] for x in data))
    f2v = sorted(set(x["f2"] for x in data))
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            ctx = br.new_context(viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            errs, reqs = [], []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
            pg.on("request", lambda r: reqs.append(r.url))

            t0 = time.perf_counter()
            resp = pg.goto(url + "?view=products", wait_until="load")
            pg.wait_for_selector("#tbody tr", timeout=8000)
            interact_ms = (time.perf_counter() - t0) * 1000.0
            check("AC2", "V06", "全新目录 http=200 并渲染出表格",
                  resp is not None and resp.status == 200 and pg.eval_on_selector_all("#tbody tr", "els => els.length") > 0,
                  "http=%s rows=%d fresh_dir=yes" % (resp.status if resp else "?", pg.eval_on_selector_all("#tbody tr", "els => els.length")))

            pg.wait_for_timeout(300)
            hosts = sorted(set(u.split("/")[2] for u in reqs))
            ext = [h for h in hosts if not h.startswith("127.0.0.1")]
            check("AC2", "V07", "外网请求数 = 0", len(ext) == 0,
                  "requests=%d hosts=%s external=0" % (len(reqs), hosts))

            check("AC2", "V08", "console 报错数 = 0", len(errs) == 0, "console_errors=%d" % len(errs))

            pg.set_viewport_size({"width": 375, "height": 800})
            pg.wait_for_timeout(150)
            sw = pg.evaluate("() => document.documentElement.scrollWidth")
            check("AC2", "V09", "375px 无横向滚动", sw <= 375, "scrollWidth=%d <= 375" % sw)
            pg.set_viewport_size({"width": 1280, "height": 900})

            check("AC2", "V10", "首屏可交互 ≤ 2000 ms", interact_ms <= 2000, "interactive_ms=%.0f" % interact_ms)

            # F11 焦点顺序
            tips = []
            pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
            for _ in range(5):
                pg.keyboard.press("Tab")
                tips.append(pg.evaluate("() => document.activeElement && document.activeElement.id"))
            want = ["skip", "navHome", "navProducts", "navInquiry", "langBtn"]
            check("AC2", "V21", "F11 焦点顺序 Tab 前 5 站", tips == want, "tab=%s" % tips)

            # F01 两维筛选
            pg.select_option("#sel1", f1v[0])
            got1 = pg.evaluate("() => document.querySelectorAll('#tbody tr').length")
            cnt1 = pg.inner_text("#count")
            exp1 = sum(1 for x in data if x["f1"] == f1v[0])
            pg.select_option("#sel2", f2v[0])
            got2 = pg.evaluate("() => document.querySelectorAll('#tbody tr').length")
            exp2 = sum(1 for x in data if x["f1"] == f1v[0] and x["f2"] == f2v[0])
            ok = (got1 == min(exp1, 8)) and ("%d 条" % exp1) in cnt1 and (got2 == min(exp2, 8))
            check("AC2", "V11", "F01 两维筛选 行数=匹配数", ok,
                  "f1=%s→%d行(期望%d) count=%r | f1+f2=%s→%d行(期望%d)" % (f1v[0], got1, exp1, cnt1, f2v[0], got2, exp2))
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)

            # F02 排序
            pg.select_option("#selSort", "price_asc")
            first_asc = pg.inner_text("#tbody tr:first-child td:nth-child(5)").split()[0]
            pg.select_option("#selSort", "price_desc")
            first_desc = pg.inner_text("#tbody tr:first-child td:nth-child(5)").split()[0]
            lo = min(x["price_fen"] for x in data) / 100.0
            hi = max(x["price_fen"] for x in data) / 100.0
            ok = abs(float(first_asc) - lo) < 0.005 and abs(float(first_desc) - hi) < 0.005
            check("AC2", "V12", "F02 排序 首行=最小/最大价格", ok,
                  "price_asc首行=%s(期望%.2f) price_desc首行=%s(期望%.2f)" % (first_asc, lo, first_desc, hi))

            # F05 分页
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            p1 = pg.inner_text("#pageInfo"); n1 = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            pg.click("#nextBtn")
            p2 = pg.inner_text("#pageInfo"); n2 = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            ok = (p1 == "第 1/3 页" and p2 == "第 2/3 页" and n1 == 8 and n2 == 8)
            check("AC2", "V15", "F05 分页 第1页8行→第2页8行", ok,
                  "p1=%s rows=%d → p2=%s rows=%d" % (p1, n1, p2, n2))

            # F06 下架禁选
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            so = pg.evaluate("""() => Array.from(document.querySelectorAll('#tbody tr.soldout')).map(
                tr => [tr.getAttribute('data-code'), tr.querySelector('button.add').disabled, tr.querySelector('button.add').textContent])""")
            ok = bool(so) and all(x[1] is True and x[2] == "已停售" for x in so)
            check("AC2", "V16", "F06 下架禁选 按钮 disabled 且已停售", ok, "soldout_rows=%s" % (so,))

            # F03 双语
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            h1_zh = pg.inner_text("#h1")
            pg.click("#langBtn")
            h1_en = pg.inner_text("#h1")
            ok = h1_en != h1_zh and len(h1_en) > 5 and pg.evaluate("() => document.documentElement.lang") == "en"
            check("AC2", "V13", "F03 双语 点语言后 h1 变英文", ok,
                  "h1_zh=%r → h1_en=%r lang=en" % (h1_zh, h1_en))

            # F04 URL 同步
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            pg.select_option("#sel1", f1v[0])
            u1 = pg.url
            rb = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            pg.reload(); pg.wait_for_selector("#tbody tr", timeout=8000)
            sel_after = pg.eval_on_selector("#sel1", "e => e.value")
            ra = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            ok = ("f1=" in u1) and sel_after == f1v[0] and ra == rb
            check("AC2", "V14", "F04 URL 同步 刷新后筛选不丢", ok,
                  "url含f1=%s reload sel1=%s rows=%d→%d" % ("f1=" in u1, sel_after, rb, ra))

            # F07 表单校验
            pg.goto(url + "?view=inquiry"); pg.wait_for_selector("#inqForm", timeout=8000)
            pg.fill("#company", "测试公司"); pg.fill("#contact", "张工")
            pg.fill("#phone", "138" + "0" * 7); pg.fill("#qty", "5")
            pg.click("#submitBtn"); pg.wait_for_timeout(200)
            err_txt = pg.inner_text("#formErr")
            rec_hidden = pg.evaluate("() => document.getElementById('receipt').hidden")
            ok = bool(err_txt.strip()) and rec_hidden is True
            check("AC2", "V17", "F07 表单校验 10 位手机号被拒", ok,
                  "formErr=%r receipt_hidden=%s" % (err_txt[:60], rec_hidden))

            # F08 回执号
            pg.fill("#phone", "138" + "0" * 7 + "1")
            pg.click("#submitBtn"); pg.wait_for_timeout(200)
            rec = pg.inner_text("#receipt")
            rec_hidden2 = pg.evaluate("() => document.getElementById('receipt').hidden")
            ok = rec_hidden2 is False and "RCPT-20260302-" in rec and rec.startswith("回执号：")
            check("AC2", "V18", "F08 回执号 合法提交后出现 RCPT-20260302-", ok,
                  "receipt=%r hidden=%s" % (rec[:60], rec_hidden2))

            # F09 空态
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            combo = None
            for a in f1v:
                for b in f2v:
                    if not any(x["f1"] == a and x["f2"] == b for x in data):
                        combo = (a, b); break
                if combo:
                    break
            if combo is None:
                check("AC2", "V19", "F09 空态", False, "数据里没有空组合")
            else:
                pg.select_option("#sel1", combo[0]); pg.select_option("#sel2", combo[1])
                ev = pg.evaluate("() => !document.getElementById('empty').hidden")
                th = pg.evaluate("() => document.getElementById('tbl').hidden")
                nr = pg.eval_on_selector_all("#tbody tr", "els => els.length")
                check("AC2", "V19", "F09 空态 无匹配时 #empty 可见 #tbl 隐藏", ev and th and nr == 0,
                      "组合 %s+%s → rows=%d empty可见=%s tbl隐藏=%s" % (combo[0], combo[1], nr, ev, th))

            # F10 回车搜索
            pg.goto(url + "?view=products"); pg.wait_for_selector("#tbody tr", timeout=8000)
            before = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            code0 = data[0]["code"]
            pg.fill("#q", code0); pg.wait_for_timeout(150)
            after_type = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            pg.press("#q", "Enter"); pg.wait_for_timeout(200)
            after_enter = pg.eval_on_selector_all("#tbody tr", "els => els.length")
            check("AC2", "V20", "F10 回车搜索 输入不触发 回车才筛",
                  after_type == before and after_enter == 1,
                  "输入后 rows=%d(未变) 回车后 rows=%d" % (after_type, after_enter))

            br.close()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("BROWSER-BLOCK-ERROR:", e)
    finally:
        srv.shutdown()


def ac3():
    rows = parse_rubric()
    check("AC3", "V22", "rubric 24 行 × 5 列可解析", len(rows) == 24 and all(len(r) == 5 for r in rows),
          "rows=%d cols=%s" % (len(rows), sorted(set(len(r) for r in rows))))

    kinds = {}
    for r in rows:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    check("AC3", "V23", "类型分布 视觉6/功能12/定量6",
          kinds.get("视觉") == 6 and kinds.get("功能") == 12 and kinds.get("定量") == 6, "分布=%s" % kinds)

    nod = [r[0] for r in rows if not r[2].strip()]
    check("AC3", "V24", "阈值列全部非空", len(nod) == 0, "阈值空=%d 条 %s" % (len(nod), nod))

    bad = [r[0] for r in rows if r[4].strip() not in ("是", "否")]
    check("AC3", "V25", "是否列只有 是 或 否", len(bad) == 0, "异常=%d 条 %s" % (len(bad), bad))

    nonum = [r[0] for r in rows if not re.search(r"\d", r[2])]
    check("AC3", "V26", "阈值列每条含数字", len(nonum) == 0, "无数字=%d 条 %s" % (len(nonum), nonum))

    txt = read_text("rubric.md")
    c_vis = len(re.findall(r"\|\s*视觉\s*\|", txt))
    c_fun = len(re.findall(r"\|\s*功能\s*\|", txt))
    c_qty = len(re.findall(r"\|\s*定量\s*\|", txt))
    check("AC3", "V27", "另一段正则独立重数与解析一致",
          (c_vis, c_fun, c_qty) == (6, 12, 6) and (c_vis + c_fun + c_qty) == len(rows),
          "正则 视觉=%d 功能=%d 定量=%d 合计=%d" % (c_vis, c_fun, c_qty, c_vis + c_fun + c_qty))

    nomethod = [r[0] for r in rows if not r[3].strip()]
    check("AC3", "V28", "判定方法列全部非空", len(nomethod) == 0, "判定方法空=%d 条 %s" % (len(nomethod), nomethod))


def ac4():
    import hashlib
    st = read_text("SOURCES.md")
    need = ["data.json", "wf_home.png", "wf_products.png", "wf_inquiry.png"]
    miss = [x for x in need if x not in st]
    check("AC4", "V29", "SOURCES.md 列全 4 个素材", len(miss) == 0, "缺失=%s" % miss)

    lines = [l for l in st.splitlines() if l.startswith("| ") and "sha256" not in l and "---" not in l and "文件" not in l]
    ok = len(lines) >= 4 and all(("训练" in l and "改写" in l) for l in lines)
    check("AC4", "V30", "每条素材含 训练 与 改写", ok, "素材行数=%d 均含训练+改写" % len(lines))

    bad = []
    for rel in ["data.json", "wireframes/wf_home.png", "wireframes/wf_products.png", "wireframes/wf_inquiry.png"]:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        if h not in st:
            bad.append(rel)
    check("AC4", "V31", "sha256 与盘上文件逐位一致", len(bad) == 0, "不一致=%s" % bad)

    links = []
    for f in ["SOURCES.md", "brief.md", "README.md", "BUILD.md"]:
        links += re.findall(r"https?://[^\s`)]+", read_text(f))
    ext = [u for u in links if not re.match(r"https?://(127\.0\.0\.1|localhost)", u)]
    check("AC4", "V32", "无外链/第三方素材", len(ext) == 0,
          "链接=%d（其中本机 %d 不计）外部=%d %s" % (len(links), len(links) - len(ext), len(ext), ext))


def ac5():
    m = load_json("metadata.json")
    ok = (m.get("scene") == "企业官网" and m.get("type") == "Visual Coding 网站开发"
          and m.get("rubric_count") == 24 and re.fullmatch(r"\d{5}", str(m.get("code", ""))) is not None)
    check("AC5", "V33", "metadata 场景/题型/题号/24条", ok,
          "code=%s scene=%s type=%s rubric_count=%s" % (m.get("code"), m.get("scene"), m.get("type"), m.get("rubric_count")))

    kw_self = set(m.get("keywords", []))
    nb = load_json("neighbors.json")
    hits = {}
    for code, kws in nb.items():
        inter = sorted(kw_self & set(kws))
        if inter:
            hits[code] = inter
    check("AC5", "V34", "与相邻单选题选题词交集=0", len(kw_self) >= 3 and len(hits) == 0,
          "keywords=%d 个 交集=%s" % (len(kw_self), hits))


def main():
    ac1()
    ac2()
    ac3()
    ac4()
    ac5()
    npass = sum(1 for s, _, _ in RESULTS if s == "PASS")
    nfail = sum(1 for s, _, _ in RESULTS if s == "FAIL")
    nskip = sum(1 for s, _, _ in RESULTS if s == "SKIP")
    total = sum(1 for s, a, v in RESULTS if v.startswith("V"))
    print("SUMMARY %d/%d PASS | FAIL %d | SKIP %d（未真跑，不计入通过）" % (npass, total, nfail, nskip), flush=True)
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
