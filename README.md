# 企业官网 · Visual Coding 网站开发 · 困难 · #00087

一道用于 Visual Coding 评测的造题包：**原始需求（brief.md）+ 输入素材（data.json、wireframes/）+ 参考成品（reference/）+ 验收 rubric（rubric.md）**。

## 目录

| 路径 | 内容 |
|---|---|
| `brief.md` | 原始需求（客户委托口吻，R1→R3 三轮演进，11 条功能点 F01~F11） |
| `data.json` | 输入素材：24 条型号数据 × 6 字段（code / name / f1 / f2 / price_fen / on_sale） |
| `wireframes/` | 输入素材：3 张线框 PNG（wf_home / wf_products / wf_inquiry） |
| `reference/` | 参考成品：index.html + styles.css + app.js + i18n.js（零第三方前端库） |
| `rubric.md` | 验收 rubric：24 条（视觉 6 / 功能 12 / 定量 6），每条四列，全是或否可判 |
| `metadata.json` | 场景 / 题型 / 难度 / 题号 / 选题 / 关键词 |
| `SOURCES.md` | 素材来源与授权（覆盖训练并允许改写），逐文件 sha256 |
| `BUILD.md` | 构建说明（无构建步骤） |
| `tools/` | verify.py（34 条断言）/ gen.py / mutate.py / inject.py / make_zip.py |
| `tests/` | pytest 单元测试 |
| `docs/` | ACCEPTANCE.md / VERIFICATION_MATRIX.md / DATA_PROVENANCE.md / 双平台日志 |

## 三步复跑

```
cd b1_00087
python tools/gen.py                 # 从 spec.json 重新生成 data.json 与 reference/i18n.js（幂等）
python tools/verify.py              # 34 条断言（带 [ACn] 锚点）
python -m pytest tests -q           # pytest 单元测试
```

参考成品启动：

```
python -m http.server 8000 --bind 127.0.0.1   # 在包根目录执行
# 浏览器打开 http://127.0.0.1:8000/reference/index.html
```

浏览器类断言需要 Playwright（`pip install playwright && playwright install chromium`）。
没有浏览器时 verify 会把这几条记 SKIP 并在 SUMMARY 单列；`--require-browser` 时缺浏览器直接 FAIL。

## 数据说明

全部数据为虚构（企业名、型号、价格均为构造），不含真实企业信息、真实生产数据或个人信息。见 DATA_PROVENANCE.md。
