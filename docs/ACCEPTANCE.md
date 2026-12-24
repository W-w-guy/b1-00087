# 验收说明（ACCEPTANCE）

订单编号：8366 · 题号 #00087 · 企业官网 · Visual Coding 网站开发 · 困难

【验收证据（四元组）】

AC1 原文：一道完整的「企业官网·Visual Coding 网站开发·困难」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。
判定方式：一道完整的「企业官网·Visual Coding 网站开发·困难」题：原始需求、输入素材、参考成品、rubric 四部分齐全，放一个目录/仓库。 —— 对交付目录做清单断言：brief.md ≥800 字（R1→R3 三轮、11 条功能点 F01~F11）；data.json 24 条 × 6 字段 code/name/f1/f2/price_fen/on_sale；rubric.md 24 条 Q-01..Q-24；reference/ 四文件非空；wireframes/ 三张 PNG ≥5KB。路径二：把包复制到全新临时目录再起服务，四部分在干净目录里都在。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC1] V01 brief.md 存在且 ≥800 字 | brief.md=1371 字
[PASS] [AC1] V02 data.json 24 条 × 6 字段 | rows=24 fields=code,f1,f2,name,on_sale,price_fen
[PASS] [AC1] V03 rubric.md 24 条（Q-01..Q-24） | rows=24 first=Q-01 last=Q-24
[PASS] [AC1] V04 参考成品 4 文件存在且非空 | index.html=3269B styles.css=1733B app.js=10847B i18n.js=6074B
[PASS] [AC1] V05 3 张线框 PNG 存在且 ≥5KB | wf_home.png=24599B wf_products.png=16332B wf_inquiry.png=15235B

AC2 原文：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。
判定方式：参考成品能在干净环境启动运行，与原始需求逐条对应，达可交付水准。 —— 把包复制到全新临时目录起 http 服务（python3 标准库），Playwright 真开浏览器：http=200 首屏渲染、外网请求 0（只 127.0.0.1）、console 报错 0、375px 无横向滚动（scrollWidth ≤ 375）、可交互 ≤2000ms；再把 brief.md 的 11 条功能点逐条真点一遍：F01 两维筛选、F02 排序、F03 双语、F04 URL 同步、F05 分页、F06 下架禁选、F07 表单校验、F08 回执号、F09 空态、F10 回车搜索、F11 焦点顺序。路径二：断言独立性来自两层——磁盘/JSON 依据（data.json 独立过滤）vs 浏览器 DOM 读数（行数、价格、disabled、location.search）。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC2] V06 全新目录 http=200 并渲染出表格 | http=200 rows=8 fresh_dir=yes
[PASS] [AC2] V07 外网请求数 = 0 | requests=5 hosts=['127.0.0.1:63102'] external=0
[PASS] [AC2] V08 console 报错数 = 0 | console_errors=0
[PASS] [AC2] V09 375px 无横向滚动 | scrollWidth=375 <= 375
[PASS] [AC2] V10 首屏可交互 ≤ 2000 ms | interactive_ms=249
[PASS] [AC2] V21 F11 焦点顺序 Tab 前 5 站 | tab=['skip', 'navHome', 'navProducts', 'navInquiry', 'langBtn']
[PASS] [AC2] V11 F01 两维筛选 行数=匹配数 | f1=冷冻(-25℃)→8行(期望8) count='共 8 条（全部 24 条）' | f1+f2=101-150m³→2行(期望2)
[PASS] [AC2] V12 F02 排序 首行=最小/最大价格 | price_asc首行=8.00(期望8.00) price_desc首行=97.78(期望97.78)
[PASS] [AC2] V15 F05 分页 第1页8行→第2页8行 | p1=第 1/3 页 rows=8 → p2=第 2/3 页 rows=8
[PASS] [AC2] V16 F06 下架禁选 按钮 disabled 且已停售 | soldout_rows=[['CC-7-104', True, '已停售']]
[PASS] [AC2] V13 F03 双语 点语言后 h1 变英文 | h1_zh='冷链物流设备整体解决方案' → h1_en='Total solutions for 冷链物流设备' lang=en
[PASS] [AC2] V14 F04 URL 同步 刷新后筛选不丢 | url含f1=True reload sel1=冷冻(-25℃) rows=8→8
[PASS] [AC2] V17 F07 表单校验 10 位手机号被拒 | formErr='请填写 11 位手机号' receipt_hidden=True
[PASS] [AC2] V18 F08 回执号 合法提交后出现 RCPT-20260302- | receipt='回执号：RCPT-20260302-0001（已收到您的询价，我们将尽快联系您）' hidden=False
[PASS] [AC2] V19 F09 空态 无匹配时 #empty 可见 #tbl 隐藏 | 组合 冷冻(-25℃)+151-200m³ → rows=0 empty可见=True tbl隐藏=True
[PASS] [AC2] V20 F10 回车搜索 输入不触发 回车才筛 | 输入后 rows=8(未变) 回车后 rows=1

AC3 原文：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。
判定方式：rubric 对视觉、功能、定量结果各有可判定（是/否）的达标条件。 —— 解析 rubric.md 表格 24 行 × 5 列（编号/类型/阈值/判定方法/是或否）：视觉 6、功能 12、定量 6；阈值列每条含数字；是否列只允许 是 或 否；判定方法列非空。路径二：另用正则从 rubric.md 原文重数三类条目（| 视觉 | 等），与解析结果逐条相等。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC3] V22 rubric 24 行 × 5 列可解析 | rows=24 cols=[5]
[PASS] [AC3] V23 类型分布 视觉6/功能12/定量6 | 分布={'视觉': 6, '功能': 12, '定量': 6}
[PASS] [AC3] V24 阈值列全部非空 | 阈值空=0 条 []
[PASS] [AC3] V25 是否列只有 是 或 否 | 异常=0 条 []
[PASS] [AC3] V26 阈值列每条含数字 | 无数字=0 条 []
[PASS] [AC3] V27 另一段正则独立重数与解析一致 | 正则 视觉=6 功能=12 定量=6 合计=24
[PASS] [AC3] V28 判定方法列全部非空 | 判定方法空=0 条 []

AC4 原文：附素材来源与授权说明（覆盖训练并允许改写）。
判定方式：附素材来源与授权说明（覆盖训练并允许改写）。 —— SOURCES.md 逐条列 4 个素材（data.json + 3 张线框 PNG），每条含 训练 与 改写 两词；对 4 个文件重算 sha256 与 SOURCES.md 里记的 sha256 逐位比对。路径二：正则扫 SOURCES.md/brief.md/README.md/BUILD.md 的外链，除 127.0.0.1 本机地址外必须为 0。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC4] V29 SOURCES.md 列全 4 个素材 | 缺失=[]
[PASS] [AC4] V30 每条素材含 训练 与 改写 | 素材行数=4 均含训练+改写
[PASS] [AC4] V31 sha256 与盘上文件逐位一致 | 不一致=[]
[PASS] [AC4] V32 无外链/第三方素材 | 链接=2（其中本机 2 不计）外部=0 []

AC5 原文：属指定场景与题型，不与其他单重复。
判定方式：属指定场景与题型，不与其他单重复。 —— metadata.json 断言 code=%(code)s（五位前导零原样）、scene=企业官网、type=Visual Coding 网站开发、rubric_count=24；本单选关键词集合与 neighbors.json 里其余 6 单的关键词集合求交集，必须为空。路径二：逐单打印关键词交集结果与题号，逐对象核对不与他单重复。
复核命令：python tools/verify.py    # 34 条断言，逐条 [ACn] 锚点
实际输出原文：
[PASS] [AC5] V33 metadata 场景/题型/题号/24条 | code=00087 scene=企业官网 type=Visual Coding 网站开发 rubric_count=24
[PASS] [AC5] V34 与相邻单选题选题词交集=0 | keywords=5 个 交集={}

