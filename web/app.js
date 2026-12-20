// BobPulse — renders data/latest.json (schema v2). Follows DESIGN.md.
// Zero computation: every score, change, flag, state and order is read from `derived`;
// this file only formats values and builds DOM. External text always goes in via textContent.
(async () => {
  const DATA_URL = "../data/latest.json";
  const $ = s => document.querySelector(s);
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };
  const NS = "http://www.w3.org/2000/svg";
  const svgEl = (tag, attrs) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  };

  // New today feed sample: optional. Any failure just hides the bar and leaves RSS import as "Not connected".
  const ntPromise = fetch("../data/new_today.json", { cache: "no-cache" })
    .then(r => r.ok ? r.json() : null).catch(() => null);
  // <html data-store="session"> (the website demo) keeps imported feeds for this tab only.
  const box = () => document.documentElement.dataset.store === "session" ? sessionStorage : localStorage;
  const store = {
    get: k => { try { return JSON.parse(box().getItem("bobpulse." + k)) || []; } catch { return []; } },
    set: (k, v) => { try { box().setItem("bobpulse." + k, JSON.stringify(v)); } catch {} },
  };
  // Rehearsal reset: open web/?reset to forget imported feeds and tracked items.
  if (new URLSearchParams(location.search).has("reset")) {
    try { const b = box(); Object.keys(b).filter(k => k.startsWith("bobpulse.")).forEach(k => b.removeItem(k)); } catch {}
    history.replaceState(null, "", location.pathname);
  }
  const normUrl = u => String(u || "").trim().replace(/\/+$/, "").toLowerCase();
  const safeHref = u => { try { const x = new URL(u); return x.protocol === "https:" || x.protocol === "http:" ? x.href : null; } catch { return null; } };
  const link = (text, url) => {
    const h = safeHref(url), a = el(h ? "a" : "span", null, text);
    if (h) { a.href = h; a.target = "_blank"; a.rel = "noopener noreferrer"; }
    return a;
  };

  let DATA;
  try {
    const res = await fetch(DATA_URL, { cache: "no-cache" });
    if (!res.ok) throw new Error(res.status);
    DATA = await res.json();
  } catch {
    const e = $("#error"); e.textContent = COPY.loadError; e.hidden = false;
    return;
  }

  // ---------- formatting ----------
  const compact = new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 });
  const num = v => v == null ? COPY.none : compact.format(v);
  const ONE = { papers: "paper", "new repos": "new repo", downloads: "download", stories: "story", articles: "article" };
  const sig = v => v == null ? COPY.none : (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(1) + "σ";
  const pct = v => v == null ? COPY.none : (v >= 0 ? "+" : "−") + Math.abs(Math.round(v * 100)) + "%";
  const mom = v => v == null ? COPY.none : String(Math.round(v));
  const day = s => s ? s.slice(5) : COPY.none;
  const srcShort = s => s.name.replace(/ \(.*\)$/, "").replace(/ (API|Search|Stats)$/, "");
  const zTip = (d, id) => `${sig(d.z?.[id])} ${COPY.sigmaTip}`;
  const isUp = (d, id) => (d.rising || []).includes(id);

  const NT = await ntPromise;
  const srcs = DATA.sources || [];
  const ents = DATA.entities || [];
  const byId = Object.fromEntries(ents.map(e => [e.id, e]));
  const verdict = e => e.insight?.verdict ?? null;

  // ---------- small parts ----------
  function spark(series, hot, w = 56, h = 18) {
    const svg = svgEl("svg", { width: w, height: h, "aria-hidden": "true" });
    if (!series?.length) return svg;
    const mn = Math.min(...series), mx = Math.max(...series), span = mx - mn || 1;
    const X = i => 2 + i * (w - 4) / Math.max(series.length - 1, 1);
    const Y = v => h - 3 - (v - mn) / span * (h - 6);
    svg.append(
      svgEl("polyline", { points: series.map((v, i) => `${X(i)},${Y(v)}`).join(" "), fill: "none", stroke: "var(--text-helper)", "stroke-width": 1.25 }),
      svgEl("circle", { cx: X(series.length - 1), cy: Y(series.at(-1)), r: 2.5, fill: hot ? "var(--interactive)" : "var(--text-primary)" }),
    );
    return svg;
  }

  function bigSpark(series, hot) {
    const W = 260, H = 96;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: "none", "aria-hidden": "true" });
    const mn = Math.min(...series), mx = Math.max(...series), span = mx - mn || 1;
    const X = i => 6 + i * (W - 12) / Math.max(series.length - 1, 1);
    const Y = v => H - 8 - (v - mn) / span * (H - 16);
    // Dashed 7-day mean: drawing aid only. Open question in DESIGN.md §12.1 (move to derived.baseline_mean).
    const base = series.slice(0, -1);
    if (base.length) {
      const mean = base.reduce((a, b) => a + b, 0) / base.length;
      svg.append(svgEl("line", { x1: 6, x2: W - 6, y1: Y(mean), y2: Y(mean), stroke: "var(--text-helper)", "stroke-dasharray": "3 3", "stroke-width": 1, "vector-effect": "non-scaling-stroke" }));
    }
    svg.append(
      svgEl("polyline", { points: series.map((v, i) => `${X(i)},${Y(v)}`).join(" "), fill: "none", stroke: "var(--text-primary)", "stroke-width": 1.5, "vector-effect": "non-scaling-stroke" }),
      svgEl("circle", { cx: X(series.length - 1), cy: Y(series.at(-1)), r: 4, fill: hot ? "var(--interactive)" : "var(--text-primary)" }),
    );
    return svg;
  }

  function stateTag(d) {
    const n = el("span", "st " + d.state, COPY.state[d.state] ?? COPY.none);
    n.title = `${COPY.substance} ${sig(d.substance_z)} · ${COPY.hype} ${sig(d.hype_z)}`;
    return n;
  }

  function resDots(d) {
    const box = el("span"), r = el("span", "res");
    for (const s of srcs) {
      const i = el("i"); if (isUp(d, s.id)) i.className = "on"; i.title = s.name; r.append(i);
    }
    box.append(r);
    if ((d.rising || []).length >= 2) box.append(el("span", "rlab", COPY.multiSource));
    return box;
  }

  function verdictTag(e) {
    const v = verdict(e);
    if (v === "noise") return el("span", "vd noise", COPY.noise);
    if (v === "confirmed") {
      const ch = e.insight.evidence_checked || [];
      return el("span", "vd", `${COPY.confirmed} ${ch.filter(c => c.relevant).length}/${ch.length}`);
    }
    return null;
  }

  // ---------- header, brief, footer ----------
  $("#upd").textContent = `${COPY.updated} ${(DATA.generated_at || "").slice(0, 16).replace("T", " ")} UTC`;
  $("#p-close").setAttribute("aria-label", COPY.close);

  if (DATA.brief?.text) {
    $("#brief-by").textContent = COPY.bob;
    $("#brief-text").textContent = DATA.brief.text;
    $("#brief").hidden = false;
  }

  const foot = $("#foot");
  for (const s of srcs) {
    const sp = el("span", s.ok ? null : "off", `${s.name} · ${s.access}`);
    if (!s.ok) sp.append(` ${COPY.stale}`);
    foot.append(sp);
  }
  foot.append(el("span", null, `${day(DATA.window?.cur)} ${COPY.vsBase} (UTC) · ${COPY.algo} ${DATA.algo?.version ?? COPY.none}`));

  // ---------- lead + trend tiles (DESIGN.md §4.1) ----------
  const top = ents.find(e => verdict(e) === "confirmed") ?? ents.find(e => verdict(e) !== "noise");
  if (top && top.derived?.state && top.derived.state !== "steady") {
    const d = top.derived, L = $("#lead");
    const h = el("h1"), hb = el("button", null, top.name);
    hb.type = "button"; hb.dataset.opens = ""; hb.addEventListener("click", () => open(top.id, hb)); h.append(hb);
    const m = el("div", "m"), big = el("div");
    big.append(el("div", "big", mom(d.momentum)), el("small", null, COPY.momentum));
    const right = el("div"); right.append(stateTag(d), el("br"), el("br"), resDots(d));
    m.append(big, right);
    const zs = el("div", "zs");
    for (const id of d.rising || []) {
      const s = srcs.find(x => x.id === id); if (!s) continue;
      const line = el("span", null, `${srcShort(s)} ${s.unit} ${COPY.vsUsual}`);
      line.title = zTip(d, id);
      line.prepend(el("b", "num", pct(d.change?.[id])));
      zs.append(line);
    }
    L.append(el("div", "k", COPY.lead), h, m, zs);

    const M = $("#mults");
    for (const s of srcs) {
      const g = top.signals?.[s.id], card = el("div", "mult"), hd = el("div", "mh");
      const val = el("span", "num" + (isUp(d, s.id) ? " up" : ""), pct(d.change?.[s.id]));
      val.title = zTip(d, s.id);
      hd.append(el("span", null, `${srcShort(s)} · ${COPY.vsUsual}`), val);
      card.append(hd);
      if (g?.series?.length) {
        card.append(bigSpark(g.series, isUp(d, s.id)));
        const ft = el("div", "mf");
        ft.append(el("span", "num", day(DATA.window?.days?.[0])), el("span", "num", `${num(g.cur)} ${g.cur === 1 ? (ONE[s.unit] || s.unit) : s.unit}`));
        card.append(ft);
      } else {
        card.append(el("div", "mnone", COPY.none));
      }
      M.append(card);
    }
    $("#top").hidden = false;
  }

  // ---------- board table (DESIGN.md §5) ----------
  let rows = [];
  function srcCell(e, s) {
    const td = el("td", "num"), g = e.signals?.[s.id], d = e.derived;
    if (!g) { td.append(el("span", "dim", COPY.none)); return td; }
    const muted = d.low_sample?.[s.id] || d.change?.[s.id] == null;
    const box = el("div", "sc");
    box.append(el("span", "v" + (muted ? " dim" : ""), num(g.cur)), spark(g.series, isUp(d, s.id)));
    const c = el("span", "c" + (!muted && isUp(d, s.id) ? " up" : ""), muted ? "" : pct(d.change[s.id]));
    c.title = zTip(d, s.id);
    box.append(c);
    td.append(box);
    return td;
  }

  function boardTable(b) {
    const t = el("table"), thead = el("thead"), hr = el("tr");
    const heads = [[COPY.entity], [COPY.stateCol], [COPY.momentum], [COPY.sourcesUp], ...srcs.map(s => [srcShort(s), s.unit])];
    for (const [label, sub] of heads) {
      const th = el("th", null, label); th.scope = "col";
      if (sub) th.append(el("small", null, sub));
      hr.append(th);
    }
    thead.append(hr); t.append(thead);
    const tb = el("tbody");
    const ids = new Set(b.entity_ids || []);
    for (const e of ents.filter(x => ids.has(x.id))) {
      const d = e.derived || {};
      const tr = el("tr", verdict(e) === "noise" ? "noise" : null);
      tr.dataset.id = e.id;
      const n = el("td"), nb = el("button", "name", e.name); nb.type = "button"; n.append(nb);
      const st = el("td"); st.append(stateTag(d));
      const mo = el("td"); mo.append(el("span", "mom", mom(d.momentum)));
      const vt = verdictTag(e); if (vt) mo.append(vt);
      const rc = el("td"); rc.append(resDots(d));
      tr.append(n, st, mo, rc, ...srcs.map(s => srcCell(e, s)));
      tr.dataset.opens = ""; tr.addEventListener("click", () => open(e.id, nb));
      tb.append(tr); rows.push(tr);
    }
    t.append(tb);
    return t;
  }

  // My field RSS import (DESIGN.md §4.2). No request is sent: a URL counts as connected when it is
  // one of the feeds in data/new_today.json (or the board's own feeds); its items come from that file.
  const ntFeeds = new Map((NT?.feeds || []).map(f => [normUrl(f.url), f]));
  const ntItemsFor = name => (NT?.items || []).filter(i => i.source === name);
  function customHead(b) {
    const c = el("div", "custom"), left = el("div"), feeds = el("div", "feeds");
    if (b.seed) left.append(el("q", null, b.seed));
    const imported = new Set(store.get("feeds").map(normUrl));
    const list = [...(b.feeds || [])];
    for (const u of store.get("feeds")) if (!list.some(f => normUrl(f.url) === normUrl(u))) list.push({ url: u });
    const shown = [];
    for (const f of list) {
      const known = ntFeeds.get(normUrl(f.url));
      const on = imported.has(normUrl(f.url)) && known;
      const r = el("div", null, `${COPY.rss}  ${f.name || known?.name || f.url}`);
      if (on) {
        const n = ntItemsFor(known.name);
        r.append(el("span", "tag on", `${COPY.connected} · ${n.length} ${n.length === 1 ? COPY.item : COPY.items}`));
        shown.push(...n);
      } else r.append(el("span", "tag", COPY.pending));
      feeds.append(r);
    }
    left.append(feeds);
    if (shown.length) {
      const ul = el("ul", "fitems");
      for (const i of shown) {
        const li = el("li"); li.append(el("span", "dim", `${i.source} · ${i.date}`), link(i.title, i.url)); ul.append(li);
      }
      left.append(ul);
    }
    const tracked = store.get("tracked");
    if (tracked.length) {
      const ul = el("ul", "fitems");
      for (const i of tracked) {
        const li = el("li"); li.append(el("span", "dim", `${COPY.tracked} · ${i.source}`), link(i.title, i.url), el("span", "dim", COPY.fromTomorrow)); ul.append(li);
      }
      left.append(ul);
    }
    const form = el("form", "addf"), inp = el("input");
    inp.type = "url"; inp.required = true; inp.placeholder = COPY.feedPh; inp.setAttribute("aria-label", COPY.rss);
    const btn = el("button", "btn", COPY.addFeed); btn.type = "submit";
    form.append(inp, btn);
    form.addEventListener("submit", ev => {
      ev.preventDefault();
      if (!inp.checkValidity()) { inp.reportValidity(); return; }
      const all = store.get("feeds");
      if (!all.some(u => normUrl(u) === normUrl(inp.value))) all.push(inp.value.trim());
      store.set("feeds", all);
      show(b);
    });
    c.append(left, form);
    return c;
  }

  const tabs = [];
  function sourcesView(S) {
    const sec = el("div", "srcs"), sm = S.summary || {}, f = new Intl.NumberFormat("en");
    const sum = el("p", "ssum");
    const stat = (v, label) => { const s = el("span"); s.append(el("b", "num", v == null ? COPY.none : typeof v === "number" ? f.format(v) : v), " " + label); return s; };
    sum.append(stat(sm.records, COPY.records), stat(sm.ok, COPY.liveEndpoints), stat(sm.categories, COPY.categories));
    const tested = el("span", null, COPY.tested + " "); tested.append(el("b", "num", sm.tested_on ?? COPY.none)); sum.append(tested);
    sec.append(sum);
    const t = el("table", "stab"), hr = el("tr");
    for (const h of [COPY.endpoint, COPY.recordsCol, COPY.withText, COPY.notes]) { const th = el("th", null, h); th.scope = "col"; hr.append(th); }
    const thead = el("thead"); thead.append(hr); t.append(thead);
    const groups = new Map();
    for (const x of S.endpoints || []) { if (!groups.has(x.category)) groups.set(x.category, []); groups.get(x.category).push(x); }
    // Categories that feed the score first, then by records.
    const sum_ = l => l.reduce((a, x) => a + (x.records || 0), 0);
    const order = [...groups].sort((a, b) => (b[1].some(x => x.in_radar) - a[1].some(x => x.in_radar)) || sum_(b[1]) - sum_(a[1]));
    for (const [cat, list] of order) {
      const tb = el("tbody"), gr = el("tr", "cat"), gh = el("th", null, cat);
      gh.scope = "rowgroup"; gh.colSpan = 4;
      gh.append(el("span", "num", `${list.filter(x => x.status === "ok").length}/${list.length}`));
      gr.append(gh); tb.append(gr);
      for (const x of list) {
        const tr = el("tr", x.status === "ok" ? null : "off"), n = el("td");
        let safe = null; try { const u = new URL(x.url); if (u.protocol === "https:" || u.protocol === "http:") safe = u.href; } catch {}
        const a = el(safe ? "a" : "span", null, x.name);
        if (safe) { a.href = safe; a.target = "_blank"; a.rel = "noopener noreferrer"; }
        n.append(a);
        const st = el("td");
        if (x.in_radar) { const s = el("span", "st building", COPY.scored); s.title = COPY.scoredTip; st.append(s); }
        if (x.status !== "ok") st.append(el("span", "why", `${x.status === "excluded" ? COPY.excluded : COPY.failed} · ${x.reason ?? COPY.none}`));
        tr.append(n, el("td", "num", f.format(x.records ?? 0)), el("td", "num", f.format(x.with_text ?? 0)), st);
        tb.append(tr);
      }
      t.append(tb);
    }
    sec.append(t);
    return sec;
  }

  function show(b) {
    rows = [];
    for (const [t, x] of tabs) t.setAttribute("aria-selected", String(x === b));
    const sec = el("section", "board");
    sec.setAttribute("role", "tabpanel");
    if (b.sourcesData) { sec.append(sourcesView(b.sourcesData)); $("#board").replaceChildren(sec); return; }
    if (b.custom) sec.append(customHead(b));
    sec.append(boardTable(b));
    $("#board").replaceChildren(sec);
    markSelected(selected);
  }
  const boards = DATA.boards || [];
  const mkTab = (label, b, cls) => {
    const t = el("button", "tab" + (cls ? " " + cls : ""), label);
    t.type = "button"; t.setAttribute("role", "tab");
    t.addEventListener("click", () => show(b));
    tabs.push([t, b]); $("#tabs").append(t);
    return t;
  };
  for (const b of boards.filter(x => !x.custom)) {
    mkTab(b.name, b).append(el("span", "num", String((b.entity_ids || []).length)));
  }
  const mine = boards.find(x => x.custom);
  if (mine) mkTab(COPY.addBoard, mine, "add");
  // Sources tab (endpoint survey). On any load error the tab simply doesn't appear.
  fetch("../data/sources.json", { cache: "no-cache" })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(S => {
      if (!S?.endpoints?.length) return;
      const t = mkTab(COPY.sources, { sourcesData: S });
      t.append(el("span", "num", String(S.summary?.endpoints ?? S.endpoints.length)));
      const add = $("#tabs .add"); if (add) add.before(t);
    })
    .catch(() => {});

  // ---------- evidence panel (DESIGN.md §6) ----------
  const panel = $("#panel");
  let selected = null, trigger = null;
  function markSelected(id) {
    for (const tr of rows) tr.setAttribute("aria-selected", String(tr.dataset.id === id));
  }

  function open(id, from) {
    const e = byId[id]; if (!e) return;
    const d = e.derived || {};
    selected = id; trigger = from || null; markSelected(id);
    const B = $("#p-body"); B.replaceChildren();

    if (e.insight?.summary) {
      const ins = el("div", "ins");
      ins.append(el("span", "bob", COPY.bob));
      const vt = verdictTag(e); if (vt) ins.append(vt);
      ins.append(el("p", null, e.insight.summary));
      B.append(ins);
    }
    B.append(stateTag(d));
    const h = el("h2", null, e.name); h.id = "p-name"; B.append(h);

    const trio = el("div", "trio");
    const m = el("div", null, COPY.momentum); m.prepend(el("b", "num", mom(d.momentum))); trio.append(m);
    for (const [label, z] of [[COPY.substance, d.substance_z], [COPY.hype, d.hype_z]]) {
      const x = el("div", null, label); x.title = `${sig(z)} ${COPY.sigmaTip}`;
      const rising = z != null && z >= (DATA.algo?.rising_z ?? 1);
      x.prepend(el("b", rising ? "up" : null, z == null ? COPY.none : rising ? COPY.rising : COPY.steady));
      trio.append(x);
    }
    B.append(trio, el("div", "alias", `${COPY.aliases}  ${(e.aliases || []).join(", ")}`));

    const bad = new Map((e.insight?.evidence_checked || []).filter(c => !c.relevant).map(c => [c.url, c.note]));
    for (const s of srcs) {
      const g = e.signals?.[s.id], sec = el("section", "src"), h3 = el("h3", null, s.name), meta = el("span", "num");
      if (g) {
        meta.append(spark(g.series, isUp(d, s.id), 88, 22), document.createTextNode(`${num(g.cur)}  ${COPY.vsUsual} ${pct(d.change?.[s.id])}`));
        meta.title = zTip(d, s.id);
      } else {
        meta.textContent = COPY.none;
      }
      h3.append(meta); sec.append(h3);
      const ev = e.evidence?.[s.id] || [];
      if (ev.length) {
        const ul = el("ul");
        for (const it of ev) {
          const li = el("li", bad.has(it.url) ? "bad" : null), a = el("a", null, it.title);
          a.href = it.url; a.target = "_blank"; a.rel = "noopener";
          const metaLine = [it.date, it.stars != null ? `★ ${it.stars}` : null, it.points != null ? `▲ ${it.points}` : null,
            bad.get(it.url) ? `${COPY.bobNote}: ${bad.get(it.url)}` : null].filter(Boolean).join("  ");
          li.append(a, el("small", null, metaLine));
          ul.append(li);
        }
        sec.append(ul);
      }
      B.append(sec);
    }
    if (!panel.matches(":popover-open")) panel.showPopover();
    panel.scrollTop = 0;
    if (from && from.matches(":focus-visible")) $("#p-close").focus();
  }

  panel.addEventListener("toggle", ev => {
    if (ev.newState !== "closed") return;
    selected = null; markSelected(null);
    if (trigger && document.contains(trigger)) trigger.focus({ preventScroll: true });
    trigger = null;
  });
  document.addEventListener("keydown", ev => {
    if (ev.key === "Escape" && panel.matches(":popover-open")) panel.hidePopover();
  });
  // A click outside the panel closes it, except on something that opens an entity (that swaps
  // the content instead) or on UI that drives the panel itself ([data-keep-panel]).
  document.addEventListener("click", ev => {
    if (!panel.matches(":popover-open") || panel.contains(ev.target)) return;
    if (ev.target.closest("[data-opens], [data-keep-panel]")) return;
    panel.hidePopover();
  });

  // ---------- New today (not scored) ----------
  function todayItem(i) {
    const li = el("li");
    li.append(el("span", "dim", i.kind === "release" ? `${i.source} · ${COPY.release}` : i.source), link(i.title, i.url));
    const tags = el("span", "ttags");
    const ids = (i.matched || []).filter(id => byId[id]);
    if (ids.length) {
      for (const id of ids) {
        const b = el("button", "etag", byId[id].name); b.type = "button"; b.dataset.opens = "";
        b.addEventListener("click", () => open(id, b));
        tags.append(b);
      }
    } else {
      const done = () => tags.replaceChildren(el("span", "dim", `${COPY.tracked} · ${COPY.fromTomorrow}`));
      if (store.get("tracked").some(x => x.url === i.url)) done();
      else {
        const b = el("button", "track", COPY.track); b.type = "button";
        b.addEventListener("click", () => {
          const all = store.get("tracked"); all.push({ title: i.title, url: i.url, source: i.source }); store.set("tracked", all);
          done();
          const cur = tabs.find(([t]) => t.getAttribute("aria-selected") === "true");
          if (cur?.[1]?.custom) show(cur[1]);
        });
        tags.append(el("span", "dim", COPY.notTracked), b);
      }
    }
    li.append(tags);
    return li;
  }
  if (NT?.items?.length) {
    const T = $("#today"), cur = NT.window_cur;
    const today = NT.items.filter(i => i.date === cur), earlier = NT.items.filter(i => i.date !== cur);
    const hd = el("div", "thead"), h = el("h2", null, COPY.newToday); h.id = "today-h";
    h.append(el("span", "num", String(today.length)));
    hd.append(h, el("span", "dim", COPY.notScoredNote));
    const ul = el("ul", "tlist"); today.forEach(i => ul.append(todayItem(i)));
    T.append(hd, ul);
    if (earlier.length) {
      const more = el("ul", "tlist"); more.hidden = true; more.id = "today-earlier";
      earlier.forEach(i => more.append(todayItem(i)));
      const tg = el("button", "track", `${COPY.earlier} ${earlier.length}`); tg.type = "button";
      tg.setAttribute("aria-expanded", "false"); tg.setAttribute("aria-controls", "today-earlier");
      tg.addEventListener("click", () => { more.hidden = !more.hidden; tg.setAttribute("aria-expanded", String(!more.hidden)); });
      hd.append(tg);
      T.append(more);
    }
    T.hidden = false;
  }

  if (tabs.length) show(tabs[0][1]);

  // Deep links for the deck: web/?tab=protocols&open=mcp&scroll=today, or postMessage({bobpulse: {...}}).
  // tab: a board id, "mine" or "sources"; open: an entity id; scroll: "today" | "board" | "top".
  function go({ tab, open: id, scroll } = {}) {
    if (panel.matches(":popover-open")) panel.hidePopover();
    const pick = tab && tabs.find(([, b]) => tab === "sources" ? b.sourcesData : tab === "mine" ? b.custom : b.id === tab);
    if (pick) show(pick[1]);
    else if (tab === "sources") return setTimeout(() => go({ tab, open: id, scroll }), 200);
    const target = scroll === "today" ? $("#today") : scroll === "board" ? $("#tabs") : null;
    if (target) target.scrollIntoView({ block: "start" }); else if (scroll === "top") scrollTo(0, 0);
    if (id) setTimeout(() => open(id), 150);
  }
  const q = new URLSearchParams(location.search);
  if (q.has("tab") || q.has("open") || q.has("scroll")) go({ tab: q.get("tab"), open: q.get("open"), scroll: q.get("scroll") });
  addEventListener("message", ev => { if (ev.origin === location.origin && ev.data?.bobpulse) go(ev.data.bobpulse); });

  // Inside the deck: hand slide keys back to the deck even when this frame has focus.
  let inDeck = false;
  try { inDeck = window.parent !== window && parent.location.pathname.endsWith("deck.html"); } catch {}
  if (inDeck) addEventListener("keydown", ev => {
    if (/^(Arrow(Right|Left)|Page(Up|Down)|[1-8fFnNsS])$/.test(ev.key) && !ev.metaKey && !ev.ctrlKey && !ev.target.closest?.("input, textarea")) {
      ev.preventDefault(); parent.postMessage({ deckKey: ev.key }, location.origin);
    }
  });
})();
