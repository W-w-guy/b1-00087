# -*- coding: utf-8 -*-
"""build_docs.py — 从 verify 日志生成 docs/ACCEPTANCE.md / VERIFICATION_MATRIX.md / DATA_PROVENANCE.md
用法: python tools/build_docs.py [verify_win.log] [verify_ubuntu.log]
"""
import os, sys, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIFF_ZH = {"hard": "困难", "expert": "专家"}

ACS = [
    ("AC1", "一道完整的「企业官网·Visual Coding 网站开发·%(d)s」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。",
     "python tools/verify.py",
     "对交付目录做清单断言：brief.md ≥800 字（R1→R3 三轮、11 条功能点 F01~F11）；data.json 24 条 × 6 字段 code/name/f1/f2/price_fen/on_sale；rubric.md 24 条 Q-01..Q-24；reference/ 四文件非空；wireframes/ 三张 PNG ≥5KB。路径二：把包复制到全新临时目录再起服务，四部分在干净目录里都在。"),
    ("AC2", "参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。",
     "python tools/verify.py",
     "把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器：http=200 首屏渲染、外网请求 0（只 127.0.0.1）、console 报错 0、375px 无横向滚动（scrollWidth ≤ 375）、可交互 ≤2000ms；再把 brief.md 的 11 条功能点逐条真点一遍：F01 两维筛选、F02 排序、F03 双语、F04 URL 同步、F05 分页、F06 下架禁选、F07 表单校验、F08 回执号、F09 空态、F10 回车搜索、F11 焦点顺序。路径二：断言独立性来自两层——磁盘/JSON 依据（data.json 独立过滤）vs 浏览器 DOM 读数（行数、价格、disabled、location.search）。"),
    ("AC3", "rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。",
     "python tools/verify.py",
     "解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是或否）：视觉 6、功能 12、定量 6；阈值列每条含数字；是否列只允许 是 或 否；判定方法列非空。路径二：另用正则从 rubric.md 原文重数三类条目（| 视觉 | 等），与解析结果逐条相等。"),
    ("AC4", "附素材来源与授权说明（覆盖训练并允许改写）。",
     "python tools/verify.py",
     "SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含 训练 与 改写 两词；对 4 个文件重算 sha256 与 SOURCES.md 里记的 sha256 逐位比对。路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0。"),
    ("AC5", "属指定场景与题型，不与其他单重复。",
     "python tools/verify.py",
     "metadata.json 断言 code=%(code)s（五位前导零原样）、scene=企业官网、type=Visual Coding 网站开发、rubric_count=24；本单选关键词集合与 neighbors.json 里其余 6 单的关键词集合求交集，必须为空。路径二：逐单打印关键词交集结果与题号，逐对象核对不与他单重复。"),
]


def read(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    return ""


def lines_for(log, ac):
    return [l for l in log.splitlines() if l.startswith("[PASS] [%s]" % ac) or l.startswith("[FAIL] [%s]" % ac)]


def main():
    logs = sys.argv[1:] or ["docs/verify_win.log"]
    win = read(os.path.join(ROOT, "docs", "verify_win.log")) if os.path.exists(os.path.join(ROOT, "docs", "verify_win.log")) else ""
    ubu = read(os.path.join(ROOT, "docs", "verify_ubuntu.log")) if os.path.exists(os.path.join(ROOT, "docs", "verify_ubuntu.log")) else ""
    src = win or ubu
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    d = DIFF_ZH[sp["diff"]]
    out = ["# 验收说明（ACCEPTANCE）", "",
           "订单编号：%(pid)s · 题号 #%(code)s · 企业官网 · Visual Coding 网站开发 · %(d)s" % dict(pid=sp["pid"], code=sp["code"], d=d), "",
           "【验收证据（四元组）】", ""]
    missing = []
    for ac, ac_txt, cmd, how in ACS:
        txt = ac_txt % {"d": d, "code": sp["code"]}
        ls = lines_for(src, ac)
        out.append("%s 原文：%s" % (ac, txt))
        out.append("判定方式：%s —— %s" % (txt, how))
        out.append("复核命令：%s    # 34 条断言，逐条 [ACn] 锚点" % cmd)
        out.append("实际输出原文：")
        if ls:
            out.extend(ls)
        else:
            missing.append(ac)
        out.append("")
    body = "\n".join(out) + "\n"
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "ACCEPTANCE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(body)

    # 矩阵
    mx = ["# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）", "",
          "| AC | 断言编号 | 硬阈值 | 复核命令 |", "|---|---|---|---|",
          "| AC1 | V01 V02 V03 V04 V05 | brief ≥800 字；data 24×6；rubric 24 行；reference 4 文件；PNG ≥5KB | python tools/verify.py |",
          "| AC2 | V06 V07 V08 V09 V10 V11-V21 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；11 功能点逐条 | python tools/verify.py |",
          "| AC3 | V22 V23 V24 V25 V26 V27 V28 | 24 行×5 列；6/12/6；阈值含数字；是/否；另一正则同数 | python tools/verify.py |",
          "| AC4 | V29 V30 V31 V32 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |",
          "| AC5 | V33 V34 | code/scene/type/24；与其余 6 单关键词交集=0 | python tools/verify.py |",
          "", "## 变异与注入（故意改坏 → 必须变红）", "",
          "| 编号 | 改坏什么 | 预期结果 |", "|---|---|---|",
          "| M01 | app.js 两维筛选删 f2 判断 | V11 必红 |",
          "| M02 | app.js 价格升序改降序 | V12 必红 |",
          "| M03 | app.js 每页 8 改 12 | V15/V20 必红 |",
          "| M04 | app.js 下架不禁选 | V16 必红 |",
          "| M05 | app.js 手机号正则 11→10 位 | V17 必红 |",
          "| M06 | data.json 改一个编号 | V02/V31 必红 |",
          "| I01 | 删 rubric.md | V03 必红 |",
          "| I02 | data.json 删 price_fen 字段 | V02 必红 |",
          "| I03 | SOURCES.md 改一位 sha256 | V31 必红 |",
          "| I04 | 删 wireframes/wf_products.png | V05 必红 |",
          "", "## 判据有判别力（正向自证）", "",
          "- V11 用 data.json 独立过滤算期望值，与浏览器 DOM 行数比对（两路不同源）",
          "- V12 与 data.json 的 min/max price_fen 比对",
          "- V19 空态用「全组合 − 有数组合」造输入，缺一个空组合即判 FAIL",
          "- V20 先断言「输入后行数不变」再断言「回车后 = 1」，证明不是输入即触发",
          ]
    with open(os.path.join(ROOT, "docs", "VERIFICATION_MATRIX.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(mx) + "\n")

    prov = ["# 数据来源与说明（DATA_PROVENANCE）", "",
            "- 企业名、型号、参数、价格全部为**虚构**，由本包 tools/gen.py 从 spec.json 生成（data.json 24 条 × 6 字段）。",
            "- 3 张线框 PNG 由本包脚本绘制（PIL），不含任何真实截图或第三方素材。",
            "- 代码（reference/ 与 tools/）为原创，零第三方前端库、无 CDN、无外网请求。",
            "- 不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。",
            "- 素材授权：覆盖 AI 模型训练并允许改写（见 SOURCES.md 每条 sha256）。",
            ""]
    with open(os.path.join(ROOT, "docs", "DATA_PROVENANCE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(prov) + "\n")

    if missing:
        print("MISSING AC lines:", missing)
        return 1
    print("docs built: ACCEPTANCE.md（5 条 AC 四元组） VERIFICATION_MATRIX.md DATA_PROVENANCE.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
