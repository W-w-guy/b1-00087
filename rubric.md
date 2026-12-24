# 验收 rubric（24 条）

> 评分者按本表逐条打「是 / 否」，不需要运行代码时按「判定方法」手工核对。
> 视觉 6 条 / 功能 12 条 / 定量 6 条。

| 编号 | 类型 | 阈值 | 判定方法 | 是/否 |
|---|---|---|---|---|
| Q-01 | 视觉 | 正文对比度 ≥ 4.5:1 | 取页面 3 处正文文本，按 WCAG 相对亮度公式算对比度，最低值 ≥ 4.5 | 是 |
| Q-02 | 视觉 | 375px 宽无横向滚动 | 375px 视口下读 document.documentElement.scrollWidth ≤ 375 | 是 |
| Q-03 | 视觉 | 表头 5 列 | 读 #theadRow 的 th 数量 = 5 | 是 |
| Q-04 | 视觉 | 控件高度 ≥ 32px | 读 #q / #sel1 / #submitBtn 的 boundingBox 高度，每个 ≥ 32 | 是 |
| Q-05 | 视觉 | 焦点可见：Tab 到链接后 outline 宽度 ≥ 2px | Tab 到链接时 getComputedStyle(el).outlineWidth 解析后的像素 ≥ 2 | 是 |
| Q-06 | 视觉 | 首屏 h1 字号 ≥ 24px | 读 #h1 的计算字号 ≥ 24 | 是 |
| Q-07 | 功能 | F01 两维筛选：行数 = data.json 匹配条数 | 选 f1 与 f2 两个下拉，数 tbody tr 行数，与 data.json 过滤结果比对 | 是 |
| Q-08 | 功能 | F01 单维筛选：只选 f1 行数 = 匹配条数 | 只选 f1 下拉，数 tbody tr 行数，与 data.json 过滤结果比对 | 是 |
| Q-09 | 功能 | F02 排序：价格升序首行价格 = 最小价格 | 选 price_asc，读首行价格 = data.json 最小 price_fen | 是 |
| Q-10 | 功能 | F03 双语：点语言按钮后 h1 变英文 | 点 #langBtn，读 #h1 文本与 i18n 英文词条一致 | 是 |
| Q-11 | 功能 | F04 URL 同步：筛选后地址含 f1，刷新后行数不变 | 读 location.search 含 f1=，reload 后 tbody 行数不变 | 是 |
| Q-12 | 功能 | F05 分页：第 1 页 8 行，下一页 page=2 且 8 行 | 读 #pageInfo 第 1/3 页，点 #nextBtn 后 第 2/3 页 | 是 |
| Q-13 | 功能 | F06 下架禁选：on_sale=false 的按钮 disabled 且文案已停售 | 读 tr.soldout 内 button 的 disabled 与文本 | 是 |
| Q-14 | 功能 | F07 表单校验：10 位手机号被拒且错误提示可见 | 填 10 位手机号提交，读 #formErr 非空且 #receipt 隐藏 | 是 |
| Q-15 | 功能 | F08 回执号：合法提交后出现 RCPT-20260302- 前缀 | 填合法五字段提交，读 #receipt 文本前缀 | 是 |
| Q-16 | 功能 | F09 空态：无匹配时 #empty 可见、#tbl 隐藏 | 选一个无数据的 f1+f2 组合，读 #empty 与 #tbl 的 hidden | 是 |
| Q-17 | 功能 | F10 回车搜索：输入不触发，按 Enter 才筛 | 输入关键字读行数不变，按 Enter 后行数减少 | 是 |
| Q-18 | 功能 | F11 焦点顺序：Tab 前 5 站依次 skip/navHome/navProducts/navInquiry/langBtn | 连按 Tab 读 document.activeElement.id 依次相等 | 是 |
| Q-19 | 定量 | data.json 24 条 × 6 字段 | JSON.parse 后 length == 24 且每条 Object.keys 长度 == 6 | 是 |
| Q-20 | 定量 | 首屏可交互 ≤ 2000 ms | 从 goto 到 tbody 首行出现的耗时 ≤ 2000 | 是 |
| Q-21 | 定量 | 外网请求数 = 0 | 记录 page request，host 非 127.0.0.1 的计数 = 0 | 是 |
| Q-22 | 定量 | console error 数 = 0 | 记录 console type=error 的计数 = 0 | 是 |
| Q-23 | 定量 | 总页数 = 3（ceil(24/8)） | 默认状态下 #pageInfo 文本 = 第 1/3 页 | 是 |
| Q-24 | 定量 | 每页行数 ≤ 8 | 第 1 页 tbody tr 数 == 8 | 是 |
