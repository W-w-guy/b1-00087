# BUILD — 构建说明

本交付**没有构建步骤**：参考成品是纯静态多文件（index.html / styles.css / app.js / i18n.js），零第三方前端库，不连外网、不引 CDN。

## 运行

1. 在包根目录起静态服务：`python -m http.server 8000 --bind 127.0.0.1`
2. 打开 `http://127.0.0.1:8000/reference/index.html`

`reference/app.js` 用 `fetch("../data.json")` 读数据，所以必须以**包根目录**为静态服务根。

## 自检

- `python tools/verify.py`：34 条断言（AC1 四部分齐全 / AC2 可启动与 11 条功能点 / AC3 rubric / AC4 来源 / AC5 场景不重复）
- `python -m pytest tests -q`：pytest 单元测试
- `python tools/mutate.py`：6 处变异，每处改坏后 verify 必须变红
- `python tools/inject.py`：4 处注入，交付物坏了 verify 必须变红

## 依赖

- Python 3.11 起（标准库）
- Playwright + Chromium（浏览器类断言；缺浏览器时记 SKIP）
