# -*- coding: utf-8 -*-
"""pytest — 交付件自检（读包内文件，不 import 引擎，全绿才算交付）"""
import os, sys, json, re, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def jd(rel):
    return json.loads(rd(rel))


def test_brief_three_rounds_and_11_points():
    t = rd("brief.md")
    assert "R1" in t and "R2" in t and "R3" in t
    for i in range(1, 12):
        assert ("F%02d" % i) in t, "缺功能点 F%02d" % i
    assert len(re.sub(r"\s+", "", t)) >= 800


def test_data_24_rows_6_fields():
    d = jd("data.json")
    assert len(d) == 24
    assert all(len(x) == 6 for x in d)
    assert sorted(d[0]) == ["code", "f1", "f2", "name", "on_sale", "price_fen"]


def test_data_types():
    d = jd("data.json")
    assert all(isinstance(x["price_fen"], int) and x["price_fen"] > 0 for x in d)
    assert all(isinstance(x["on_sale"], bool) for x in d)
    assert len(set(x["code"] for x in d)) == 24


def test_data_has_empty_combo_and_all_values():
    d = jd("data.json")
    f1 = sorted(set(x["f1"] for x in d)); f2 = sorted(set(x["f2"] for x in d))
    cov = {(x["f1"], x["f2"]) for x in d}
    assert len(f1) >= 4 and len(f2) >= 4
    assert len(cov) < len(f1) * len(f2), "必须留一个空组合，空态才可测"


def _rubric():
    rows = []
    for line in rd("rubric.md").splitlines():
        s = line.strip()
        if s.startswith("| Q-"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def test_rubric_24_rows():
    assert len(_rubric()) == 24


def test_rubric_distribution():
    kinds = {}
    for r in _rubric():
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    assert kinds == {"视觉": 6, "功能": 12, "定量": 6}


def test_rubric_yes_no_and_numeric():
    for r in _rubric():
        assert r[4] in ("是", "否"), r
        assert re.search(r"\d", r[2]), r
        assert r[3].strip(), r


def test_i18n_keys_cover_html():
    html = rd("reference/index.html")
    keys = re.findall(r'data-i18n="([^"]+)"', html)
    js = rd("reference/i18n.js")
    site = json.loads(js.split("window.SITE = ", 1)[1].rstrip().rstrip(";"))
    for k in keys:
        assert k in site["zh"], "zh 缺 %s" % k
        assert k in site["en"], "en 缺 %s" % k
    assert set(site["zh"]) == set(site["en"])


def test_metadata_fields():
    m = jd("metadata.json")
    assert m["scene"] == "企业官网" and m["type"] == "Visual Coding 网站开发"
    assert re.fullmatch(r"\d{5}", m["code"]) and m["rubric_count"] == 24
    assert len(m["keywords"]) >= 3


def test_neighbors_disjoint():
    m = jd("metadata.json")
    nb = jd("neighbors.json")
    assert nb
    for code, kws in nb.items():
        assert not (set(m["keywords"]) & set(kws)), code


def test_sources_sha256_match_files():
    st = rd("SOURCES.md")
    for rel in ["data.json", "wireframes/wf_home.png", "wireframes/wf_products.png", "wireframes/wf_inquiry.png"]:
        h = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        assert h in st, rel
    assert "训练" in st and "改写" in st


def test_gen_is_idempotent():
    before = [open(os.path.join(ROOT, f), "rb").read() for f in ("data.json", "reference/i18n.js")]
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen.py")], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    after = [open(os.path.join(ROOT, f), "rb").read() for f in ("data.json", "reference/i18n.js")]
    assert before == after, "gen.py 不幂等"


def test_no_crlf_in_text_files():
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".pytest_cache", "docs", "dist")]
        for fn in files:
            if fn.endswith((".py", ".md", ".json", ".js", ".html", ".css", ".txt")):
                b = open(os.path.join(root, fn), "rb").read()
                assert b"\r\n" not in b, fn
