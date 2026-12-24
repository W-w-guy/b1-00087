# 验证矩阵（AC → 断言编号 → 硬阈值 → 复核命令）

| AC | 断言编号 | 硬阈值 | 复核命令 |
|---|---|---|---|
| AC1 | V01 V02 V03 V04 V05 | brief ≥800 字；data 24×6；rubric 24 行；reference 4 文件；PNG ≥5KB | python tools/verify.py |
| AC2 | V06 V07 V08 V09 V10 V11-V21 | http=200；外网 0；console 0；scrollWidth≤375；可交互≤2000ms；11 功能点逐条 | python tools/verify.py |
| AC3 | V22 V23 V24 V25 V26 V27 V28 | 24 行×5 列；6/12/6；阈值含数字；是/否；另一正则同数 | python tools/verify.py |
| AC4 | V29 V30 V31 V32 | 4 素材全列；含训练+改写；sha256 逐位；外部链接 0 | python tools/verify.py |
| AC5 | V33 V34 | code/scene/type/24；与其余 6 单关键词交集=0 | python tools/verify.py |

## 变异与注入（故意改坏 → 必须变红）

| 编号 | 改坏什么 | 预期结果 |
|---|---|---|
| M01 | app.js 两维筛选删 f2 判断 | V11 必红 |
| M02 | app.js 价格升序改降序 | V12 必红 |
| M03 | app.js 每页 8 改 12 | V15/V20 必红 |
| M04 | app.js 下架不禁选 | V16 必红 |
| M05 | app.js 手机号正则 11→10 位 | V17 必红 |
| M06 | data.json 改一个编号 | V02/V31 必红 |
| I01 | 删 rubric.md | V03 必红 |
| I02 | data.json 删 price_fen 字段 | V02 必红 |
| I03 | SOURCES.md 改一位 sha256 | V31 必红 |
| I04 | 删 wireframes/wf_products.png | V05 必红 |

## 判据有判别力（正向自证）

- V11 用 data.json 独立过滤算期望值，与浏览器 DOM 行数比对（两路不同源）
- V12 与 data.json 的 min/max price_fen 比对
- V19 空态用「全组合 − 有数组合」造输入，缺一个空组合即判 FAIL
- V20 先断言「输入后行数不变」再断言「回车后 = 1」，证明不是输入即触发
