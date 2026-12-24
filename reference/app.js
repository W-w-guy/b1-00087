
(function () {
  "use strict";
  var S = window.SITE || { zh: {}, en: {}, f1_en: {}, f2_en: {}, names_en: {} };
  var DATA = [];
  var CART = [];
  var PAGE_SIZE = 8;
  var state = { q: "", f1: "", f2: "", sort: "default", lang: "zh", page: 1, view: "home" };

  function $(id) { return document.getElementById(id); }
  function t(k) { var d = S[state.lang] || {}; return Object.prototype.hasOwnProperty.call(d, k) ? d[k] : k; }
  function fmt(k, obj) { return String(t(k)).replace(/\{(\w+)\}/g, function (m, n) { return obj[n] === undefined ? m : obj[n]; }); }

  function parseUrlState() {
    var u = new URLSearchParams(location.search);
    state.lang = u.get("lang") === "en" ? "en" : "zh";
    state.q = u.get("q") || "";
    state.f1 = u.get("f1") || "";
    state.f2 = u.get("f2") || "";
    state.sort = u.get("sort") || "default";
    state.page = Math.max(1, parseInt(u.get("page") || "1", 10) || 1);
    state.view = u.get("view") || "home";
    if (["home", "products", "inquiry"].indexOf(state.view) < 0) { state.view = "home"; }
  }

  function writeUrlState() {
    var u = new URLSearchParams();
    u.set("view", state.view);
    if (state.lang !== "zh") { u.set("lang", state.lang); }
    if (state.q) { u.set("q", state.q); }
    if (state.f1) { u.set("f1", state.f1); }
    if (state.f2) { u.set("f2", state.f2); }
    if (state.sort !== "default") { u.set("sort", state.sort); }
    if (state.page > 1) { u.set("page", String(state.page)); }
    history.replaceState(null, "", location.pathname + "?" + u.toString());
  }

  function label1(v) { return state.lang === "en" && S.f1_en && S.f1_en[v] ? S.f1_en[v] : v; }
  function label2(v) { return state.lang === "en" && S.f2_en && S.f2_en[v] ? S.f2_en[v] : v; }
  function localizedName(it) { return (state.lang === "en" && S.names_en && S.names_en[it.code]) ? S.names_en[it.code] : it.name; }

  function applyFilters(items, st) {
    var q = (st.q || "").trim().toLowerCase();
    return items.filter(function (it) {
      if (st.f1 && it.f1 !== st.f1) { return false; }
      if (st.f2 && it.f2 !== st.f2) { return false; }
      if (q) {
        var hay = (it.code + " " + it.name).toLowerCase();
        if (hay.indexOf(q) < 0) { return false; }
      }
      return true;
    });
  }

  function applySort(list, sortKey) {
    var out = list.slice();
    if (sortKey === "price_asc") { out.sort(function (a, b) { return a.price_fen - b.price_fen || (a.code < b.code ? -1 : 1); }); }
    else if (sortKey === "price_desc") { out.sort(function (a, b) { return b.price_fen - a.price_fen || (a.code < b.code ? -1 : 1); }); }
    else if (sortKey === "name_asc") { out.sort(function (a, b) { return a.name.localeCompare(b.name, "zh"); }); }
    return out;
  }

  function paginate(list, page) {
    var total = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
    var p = Math.min(Math.max(1, page), total);
    return { total: total, page: p, rows: list.slice((p - 1) * PAGE_SIZE, p * PAGE_SIZE) };
  }

  function isSelectable(it) { return it.on_sale !== false; }

  function uniq(list) {
    var seen = {}, out = [];
    list.forEach(function (v) { if (!seen[v]) { seen[v] = 1; out.push(v); } });
    return out;
  }

  function fillFilters() {
    var s1 = $("sel1"), s2 = $("sel2"), ss = $("selSort");
    s1.innerHTML = ""; s2.innerHTML = ""; ss.innerHTML = "";
    var o = document.createElement("option"); o.value = ""; o.textContent = t("all"); s1.appendChild(o);
    uniq(DATA.map(function (it) { return it.f1; })).forEach(function (v) {
      var x = document.createElement("option"); x.value = v; x.textContent = label1(v); s1.appendChild(x);
    });
    var o2 = document.createElement("option"); o2.value = ""; o2.textContent = t("all"); s2.appendChild(o2);
    uniq(DATA.map(function (it) { return it.f2; })).forEach(function (v) {
      var x = document.createElement("option"); x.value = v; x.textContent = label2(v); s2.appendChild(x);
    });
    ["default", "price_asc", "price_desc", "name_asc"].forEach(function (k) {
      var x = document.createElement("option"); x.value = k; x.textContent = t("sort." + k); ss.appendChild(x);
    });
    s1.value = state.f1; s2.value = state.f2; ss.value = state.sort;
    $("q").value = state.q;
  }

  function addToInquiry(code) {
    if (CART.indexOf(code) < 0) { CART.push(code); }
    $("cart").textContent = fmt("cart", { n: CART.length, codes: CART.join(", ") });
  }

  function renderTable() {
    var thead = $("theadRow");
    thead.innerHTML = "";
    ["col.code", "col.name", "col.dim1", "col.dim2", "col.price"].forEach(function (k) {
      var th = document.createElement("th"); th.textContent = t(k); thead.appendChild(th);
    });
    var filtered = applyFilters(DATA, state);
    var sorted = applySort(filtered, state.sort);
    var pg = paginate(sorted, state.page);
    state.page = pg.page;
    var tb = $("tbody");
    tb.innerHTML = "";
    pg.rows.forEach(function (it) {
      var tr = document.createElement("tr");
      tr.setAttribute("data-code", it.code);
      if (!isSelectable(it)) { tr.className = "soldout"; }
      for (var i = 0; i < 5; i++) { tr.appendChild(document.createElement("td")); }
      tr.children[0].textContent = it.code;
      tr.children[1].textContent = localizedName(it);
      tr.children[2].textContent = label1(it.f1);
      tr.children[3].textContent = label2(it.f2);
      tr.children[4].textContent = (it.price_fen / 100).toFixed(2) + " ";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "add";
      btn.setAttribute("data-code", it.code);
      btn.textContent = isSelectable(it) ? t("btn.add") : t("btn.soldout");
      if (!isSelectable(it)) { btn.disabled = true; }
      btn.addEventListener("click", function () { addToInquiry(it.code); });
      tr.children[4].appendChild(btn);
      tb.appendChild(tr);
    });
    $("count").textContent = fmt("count", { n: filtered.length, total: DATA.length });
    $("pageInfo").textContent = fmt("pageinfo", { p: pg.page, t: pg.total });
    $("prevBtn").disabled = pg.page <= 1;
    $("nextBtn").disabled = pg.page >= pg.total;
    renderEmpty(filtered.length);
    return { filtered: filtered.length, page: pg.page, total: pg.total };
  }

  function renderEmpty(n) {
    $("tbl").hidden = n === 0;
    $("empty").hidden = n !== 0;
  }

  function enhanceFocus() {
    var main = $("main");
    if (main) {
      main.setAttribute("tabindex", "-1");
      var skip = $("skip");
      if (skip) { skip.addEventListener("click", function (e) { e.preventDefault(); main.focus(); }); }
    }
  }

  function renderView() {
    ["home", "products", "inquiry"].forEach(function (v) {
      $("view-" + v).hidden = state.view !== v;
    });
    var navs = { home: "navHome", products: "navProducts", inquiry: "navInquiry" };
    Object.keys(navs).forEach(function (k) {
      if (k === state.view) { $(navs[k]).setAttribute("aria-current", "page"); }
      else { $(navs[k]).removeAttribute("aria-current"); }
    });
  }

  function applyLang() {
    document.documentElement.lang = state.lang === "en" ? "en" : "zh-CN";
    document.title = t("title");
    document.body.setAttribute("data-lang", state.lang);
    var nodes = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < nodes.length; i++) { nodes[i].textContent = t(nodes[i].getAttribute("data-i18n")); }
    fillFilters();
    renderTable();
  }

  function toggleLang() {
    state.lang = state.lang === "zh" ? "en" : "zh";
    writeUrlState();
    applyLang();
  }

  function setView(v) {
    state.view = v;
    writeUrlState();
    renderView();
  }

  function validateForm(v) {
    var errs = [];
    if (!String(v.company || "").trim()) { errs.push(t("err.company")); }
    if (!String(v.contact || "").trim()) { errs.push(t("err.contact")); }
    if (!/^1[3-9]\d{9}$/.test(String(v.phone || "").trim())) { errs.push(t("err.phone")); }
    if (!/^[1-9]\d*$/.test(String(v.qty || "").trim())) { errs.push(t("err.qty")); }
    return errs;
  }

  function nextSeq() {
    var n = 0;
    try { n = parseInt(window.localStorage.getItem("b1_receipt_seq") || "0", 10) || 0; } catch (e) { n = 0; }
    n += 1;
    try { window.localStorage.setItem("b1_receipt_seq", String(n)); } catch (e) {}
    return n;
  }

  function makeReceipt(seq) { return "RCPT-20260302-" + String(seq).padStart(4, "0"); }

  function submitInquiry(ev) {
    ev.preventDefault();
    var values = {
      company: $("company").value, contact: $("contact").value, phone: $("phone").value,
      qty: $("qty").value, note: $("note").value
    };
    var errs = validateForm(values);
    if (errs.length) {
      $("formErr").textContent = errs.join("; ");
      $("receipt").hidden = true;
      return false;
    }
    $("formErr").textContent = "";
    var r = makeReceipt(nextSeq());
    $("receipt").textContent = fmt("receipt", { r: r });
    $("receipt").hidden = false;
    $("inqForm").reset();
    return true;
  }

  function onSearchKey(ev) {
    if (ev.key !== "Enter") { return; }
    ev.preventDefault();
    state.q = $("q").value;
    state.page = 1;
    writeUrlState();
    renderTable();
  }

  function bind() {
    $("navHome").addEventListener("click", function (e) { e.preventDefault(); setView("home"); });
    $("navProducts").addEventListener("click", function (e) { e.preventDefault(); setView("products"); });
    $("navInquiry").addEventListener("click", function (e) { e.preventDefault(); setView("inquiry"); });
    $("langBtn").addEventListener("click", toggleLang);
    $("sel1").addEventListener("change", function () { state.f1 = $("sel1").value; state.page = 1; writeUrlState(); renderTable(); });
    $("sel2").addEventListener("change", function () { state.f2 = $("sel2").value; state.page = 1; writeUrlState(); renderTable(); });
    $("selSort").addEventListener("change", function () { state.sort = $("selSort").value; state.page = 1; writeUrlState(); renderTable(); });
    $("q").addEventListener("keydown", onSearchKey);
    $("prevBtn").addEventListener("click", function () { state.page -= 1; writeUrlState(); renderTable(); });
    $("nextBtn").addEventListener("click", function () { state.page += 1; writeUrlState(); renderTable(); });
    $("inqForm").addEventListener("submit", submitInquiry);
  }

  function init() {
    parseUrlState();
    bind();
    enhanceFocus();
    fetch("../data.json").then(function (r) { return r.json(); }).then(function (data) {
      DATA = data;
      applyLang();
      renderView();
      window.__appReady = true;
    }).catch(function (e) { window.__appError = String(e); });
  }

  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", init); }
  else { init(); }

  window.__b1 = { state: state, validateForm: validateForm, makeReceipt: makeReceipt, paginate: paginate };
})();
