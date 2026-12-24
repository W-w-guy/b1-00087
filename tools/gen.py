# -*- coding: utf-8 -*-
"""gen.py — 从 spec.json 重新生成 data.json 与 reference/i18n.js（幂等）
用法: python tools/gen.py
"""
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FMT = {
 "8362": {"zh": "{f1} {noun} {f2}", "en": "{f1} {noun} {f2}"},
 "8363": {"zh": "{f1}{f2}{noun}",  "en": "{f1} {f2} {noun}"},
 "8364": {"zh": "{f1}{noun} {f2}", "en": "{f1} {noun} {f2}"},
 "8365": {"zh": "{f1}机械·{noun}（{f2}档）", "en": "{f1} {noun} ({f2})"},
 "8366": {"zh": "{f1}{noun} {f2}", "en": "{f1} {noun} {f2}"},
 "8367": {"zh": "{noun}·{f1} {f2}", "en": "{f1} {noun} {f2}"},
}

def gen_items(sp):
    d1 = sp["dim1"]; d2 = sp["dim2"]; fm = FMT[sp["pid"]]
    out = []
    n1, n2 = len(d1), len(d2)
    combos = [(x, y) for x in range(n1) for y in range(n2)]
    combos = [c for c in combos if c != (n1 - 1, 0) and c != (0, n2 - 1)]
    seq = combos + combos[:24 - len(combos)]
    for i in range(24):
        ci, cj = seq[i]
        a = d1[ci]; b = d2[cj]
        noun = sp["nouns"][i % len(sp["nouns"])]
        name = fm["zh"].format(f1=a[0], f2=b[0], noun=noun[0])
        name_en = fm["en"].format(f1=a[1], f2=b[1], noun=noun[1])
        price = 800 + (i * 173) % 90 * 100 + (i % 7) * 13
        on_sale = i not in (3, 11, 19)
        out.append({"code": sp["prefix"] + str(101 + i), "name": name, "f1": a[0], "f2": b[0],
                    "price_fen": price, "on_sale": on_sale, "_en": name_en})
    return out

def i18n_dict(sp):
    industry = sp["industry"]; company = sp["company"]
    n1 = len(sp["dim1"]); n2 = len(sp["dim2"])
    zh = {
      "title": "%s | %s" % (company, industry),
      "brand": company, "skip": "跳到正文",
      "nav.home": "首页", "nav.products": "产品", "nav.inquiry": "询价", "lang.switch": "EN",
      "home.h1": "%s整体解决方案" % industry,
      "home.lead": "%s专注%s，提供从选型到交付的完整服务。下方产品参数表可按%s与%s筛选，支持中英文切换。" % (company, industry, sp["dim1_zh"], sp["dim2_zh"]),
      "home.c1t": "关于我们",
      "home.c1b": "%s成立于 2008 年（虚构企业，仅作题目示例），面向国内与海外客户提供%s产品与技术支持。" % (company, industry),
      "home.c2t": "产品与参数",
      "home.c2b": "共 24 个型号，覆盖 %d 类%s与 %d 档%s，参数可在产品页筛选与排序。" % (n1, sp["dim1_zh"], n2, sp["dim2_zh"]),
      "home.c3t": "服务承诺",
      "home.c3b": "提供选型咨询、图纸确认与交期跟踪；询价表单提交后立即给出回执号。",
      "prod.title": "产品参数", "prod.q": "搜索", "prod.dim1": sp["dim1_zh"], "prod.dim2": sp["dim2_zh"], "prod.sort": "排序",
      "sort.default": "默认", "sort.price_asc": "价格升序", "sort.price_desc": "价格降序", "sort.name_asc": "名称",
      "all": "全部",
      "col.code": "编号", "col.name": "名称", "col.dim1": sp["dim1_zh"], "col.dim2": sp["dim2_zh"], "col.price": "价格（元）/ 操作",
      "btn.add": "加入询价", "btn.soldout": "已停售", "btn.prev": "上一页", "btn.next": "下一页",
      "count": "共 {n} 条（全部 {total} 条）", "pageinfo": "第 {p}/{t} 页",
      "empty": "没有匹配的产品，请调整筛选条件。", "cart": "已加入询价：{n} 项 {codes}",
      "inq.title": "询价",
      "inq.company": "公司名称", "inq.contact": "联系人", "inq.phone": "手机号", "inq.qty": "意向数量", "inq.note": "备注（选填）",
      "inq.submit": "提交询价",
      "err.company": "请填写公司名称", "err.contact": "请填写联系人",
      "err.phone": "请填写 11 位手机号", "err.qty": "意向数量须为正整数",
      "receipt": "回执号：{r}（已收到您的询价，我们将尽快联系您）",
    }
    en = {
      "title": "%s | %s" % (sp["company_en"], sp["industry"]),
      "brand": sp["company_en"], "skip": "Skip to content",
      "nav.home": "Home", "nav.products": "Products", "nav.inquiry": "Inquiry", "lang.switch": "中文",
      "home.h1": "Total solutions for %s" % sp["industry"],
      "home.lead": "%s specialises in %s, from selection to delivery. Filter the spec table below by %s and %s; the UI switches between Chinese and English." % (sp["company_en"], sp["industry"], sp["dim1_en"], sp["dim2_en"]),
      "home.c1t": "About us",
      "home.c1b": "%s was founded in 2008 (fictional company, demo only) and serves customers at home and abroad." % sp["company_en"],
      "home.c2t": "Products & specs",
      "home.c2b": "24 models across %d %s and %d %s tiers; filter and sort them on the products page." % (n1, sp["dim1_en"], n2, sp["dim2_en"]),
      "home.c3t": "Our service",
      "home.c3b": "Selection advice, drawing confirmation and delivery tracking; the inquiry form returns a receipt number immediately.",
      "prod.title": "Product Specs", "prod.q": "Search", "prod.dim1": sp["dim1_en"], "prod.dim2": sp["dim2_en"], "prod.sort": "Sort",
      "sort.default": "Default", "sort.price_asc": "Price ascending", "sort.price_desc": "Price descending", "sort.name_asc": "Name",
      "all": "All",
      "col.code": "Code", "col.name": "Name", "col.dim1": sp["dim1_en"], "col.dim2": sp["dim2_en"], "col.price": "Price (CNY) / Action",
      "btn.add": "Add to inquiry", "btn.soldout": "Discontinued", "btn.prev": "Previous", "btn.next": "Next",
      "count": "{n} of {total} items", "pageinfo": "Page {p} of {t}",
      "empty": "No product matches the filters.", "cart": "Added to inquiry: {n} item(s) {codes}",
      "inq.title": "Inquiry",
      "inq.company": "Company", "inq.contact": "Contact person", "inq.phone": "Mobile phone", "inq.qty": "Quantity", "inq.note": "Notes (optional)",
      "inq.submit": "Submit inquiry",
      "err.company": "Company is required", "err.contact": "Contact person is required",
      "err.phone": "A 11-digit mobile phone number is required", "err.qty": "Quantity must be a positive integer",
      "receipt": "Receipt: {r} (your inquiry has been received)",
    }
    return {"zh": zh, "en": en,
            "f1_en": {a[0]: a[1] for a in sp["dim1"]},
            "f2_en": {b[0]: b[1] for b in sp["dim2"]}}

def i18n_js(sp, items):
    d = i18n_dict(sp)
    d["names_en"] = {it["code"]: it["_en"] for it in items}
    return "window.SITE = " + json.dumps(d, ensure_ascii=False, indent=1) + ";\n"



def main():
    sp = json.load(open(os.path.join(ROOT, "spec.json"), encoding="utf-8"))
    items = gen_items(sp)
    out = [{k: v for k, v in it.items() if k != "_en"} for it in items]
    p1 = os.path.join(ROOT, "data.json")
    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    p2 = os.path.join(ROOT, "reference", "i18n.js")
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        f.write(i18n_js(sp, items))
    print("gen ok data.json=%d 条 i18n.js=%d 字节" % (len(out), os.path.getsize(p2)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
