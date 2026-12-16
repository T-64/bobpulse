// Website demo only (not part of the app). The real dashboard fills the screen; this adds one small
// "Tour" button with a panel: tour steps, how it works, links, EN / 中文, Reset, and the way back.
// Each step opens a screen and rings one element with a note. coach() is a plain-JS copy of the
// shared src/demo/coach.ts used by the other demos on zhaoqingtan.de.
(() => {
  const lang = new URLSearchParams(location.search).get("lang") === "zh" ? "zh" : "en";

  const NOTES = {
    lead: {
      en: { title: "Today’s riser", text: "60 new browser-agent repos against a usual 39. Each entity is compared with its own last 7 days." },
      zh: { title: "今日升温", text: "浏览器智能体当天新建 60 个仓库，平时约 39 个。每个实体只和自己前 7 天比。" },
    },
    verify: {
      en: { title: "Bob opened every link", text: "IBM Bob read the evidence pages and found that all 5 hold up. It writes a reason but never changes the score." },
      zh: { title: "Bob 逐条打开了链接", text: "IBM Bob 读完证据页，5 条都成立。它只写理由，不改分数。" },
    },
    strike: {
      en: { title: "A struck link", text: "An empty repo matched “crewai”. Bob crossed it out and the formula’s score stayed the same." },
      zh: { title: "被划掉的链接", text: "一个空仓库撞上了 “crewai” 这个词。Bob 把它划掉，分数照旧由公式算。" },
    },
    buzz: {
      en: { title: "Talk, not code", text: "MCP: Hacker News up 40%, while papers, new repos and downloads stayed flat." },
      zh: { title: "只有讨论", text: "MCP：Hacker News 多了 40%，论文、新仓库和下载量都没动。" },
    },
    today: {
      en: { title: "New today", text: "Posts and releases from official feeds, matched to entities. Not scored yet. Use + Track to start." },
      zh: { title: "今日新发", text: "官方 feed 的新文章和新版本，已匹配到实体，暂不计分。点 + 追踪 开始跟踪。" },
    },
  };

  // ---------- coach (shared look) ----------
  const STYLE = `
.demo-coach-ring { position: fixed; z-index: 2147483646; pointer-events: none; border-radius: 16px;
  box-shadow: 0 0 0 2px #fbf9f4, 0 0 0 9999px rgba(22,21,19,.58);
  transition: left .3s cubic-bezier(.2,.8,.2,1), top .3s cubic-bezier(.2,.8,.2,1), width .3s cubic-bezier(.2,.8,.2,1), height .3s cubic-bezier(.2,.8,.2,1);
  animation: demo-coach-fade .3s ease both; }
.demo-coach-ring::after { content: ""; position: absolute; inset: -2px; border-radius: inherit; border: 2px solid #fbf9f4;
  animation: demo-coach-pulse 1.6s .3s ease-out 2; opacity: 0; }
.demo-coach-note { position: fixed; z-index: 2147483647; width: max-content; max-width: min(280px, calc(100vw - 24px)); pointer-events: none;
  background: #fbf9f4; color: #26241f; border-radius: 14px; padding: 11px 14px 12px;
  font: 400 13.5px/1.45 -apple-system, "Helvetica Neue", "PingFang SC", sans-serif; letter-spacing: 0;
  box-shadow: 0 1px 0 rgba(255,255,255,.6) inset, 0 18px 40px -12px rgba(0,0,0,.5);
  animation: demo-coach-in .35s .12s cubic-bezier(.2,.8,.2,1) both; }
.demo-coach-note .tag { display: inline-flex; align-items: center; gap: 6px; margin-bottom: 5px;
  font: 600 10.5px/1 -apple-system, "Helvetica Neue", sans-serif; letter-spacing: .08em; color: #8a857a; }
.demo-coach-note .tag::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #26241f; }
.demo-coach-note b { display: block; font-weight: 600; font-size: 15px; line-height: 1.3; margin-bottom: 2px; }
.demo-coach-note span:last-of-type { color: #5b574e; }
.demo-coach-caret { position: absolute; width: 12px; height: 12px; background: #fbf9f4; transform: rotate(45deg); border-radius: 2px; }
@keyframes demo-coach-fade { from { opacity: 0; } }
@keyframes demo-coach-in { from { opacity: 0; transform: translateY(var(--from, 6px)) scale(.98); } }
@keyframes demo-coach-pulse { 0% { opacity: .9; inset: -2px; } 100% { opacity: 0; inset: -14px; } }
@media (prefers-reduced-motion: reduce) { .demo-coach-ring, .demo-coach-ring::after, .demo-coach-note { animation: none; transition: none; } }
`;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  let current = null;
  const clearCoach = () => { current?.stop(); current = null; };

  async function coach(find, title, text, tag, host) {
    clearCoach();
    await wait(150);
    let target = null;
    for (let i = 0; i < 40 && !target; i++) { target = find(); if (!target) await wait(100); }
    if (!target) return;
    target.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    await wait(350);
    if (!document.getElementById("demo-coach-style")) {
      const style = document.createElement("style");
      style.id = "demo-coach-style"; style.textContent = STYLE; document.head.appendChild(style);
    }
    const ring = document.createElement("div"); ring.className = "demo-coach-ring";
    const note = document.createElement("div"); note.className = "demo-coach-note"; note.setAttribute("role", "status");
    note.innerHTML = `<i class="demo-coach-caret"></i><div class="tag"></div><b></b><span></span>`;
    if (tag) note.querySelector(".tag").textContent = tag; else note.querySelector(".tag").remove();
    note.querySelector("b").textContent = title;
    note.querySelector("span").textContent = text;
    const caret = note.querySelector(".demo-coach-caret");
    // A popover sits in the top layer, so the ring has to live inside it to be seen. Inside the (scrolling)
    // panel it is positioned absolutely against the panel instead of the viewport.
    if (host) { ring.style.position = "absolute"; note.style.position = "absolute"; }
    const origin = () => {
      if (!host) return { left: 0, top: 0 };
      const h = host.getBoundingClientRect();
      return { left: h.left + host.clientLeft - host.scrollLeft, top: h.top + host.clientTop - host.scrollTop };
    };
    (host || document.body).append(ring, note);

    let frame = 0;
    const place = () => {
      if (!target.isConnected) { const again = find(); if (!again) return stop(); target = again; }
      const o = origin(), pad = 6;
      const r = target.getBoundingClientRect();
      const box = { left: r.left - o.left, top: r.top - o.top, width: r.width, height: r.height, bottom: r.bottom - o.top };
      Object.assign(ring.style, { left: `${box.left - pad}px`, top: `${box.top - pad}px`, width: `${box.width + pad * 2}px`, height: `${box.height + pad * 2}px` });
      const nb = note.getBoundingClientRect();
      const below = box.bottom + pad + 14;
      const fitsBelow = below + o.top + nb.height < innerHeight - 12;
      const top = fitsBelow ? below : Math.max(12 - o.top, box.top - pad - 14 - nb.height);
      const left = Math.min(Math.max(12 - o.left, box.left + box.width / 2 - nb.width / 2), innerWidth - o.left - nb.width - 12);
      Object.assign(note.style, { left: `${left}px`, top: `${top}px` });
      note.style.setProperty("--from", fitsBelow ? "6px" : "-6px");
      const caretX = Math.min(Math.max(14, box.left + box.width / 2 - left - 6), nb.width - 26);
      Object.assign(caret.style, { left: `${caretX}px`, top: fitsBelow ? "-5px" : "", bottom: fitsBelow ? "" : "-5px" });
      frame = requestAnimationFrame(place);
    };
    place();
    function stop() {
      cancelAnimationFrame(frame); ring.remove(); note.remove();
      removeEventListener("pointerdown", stop, true); removeEventListener("keydown", stop, true);
    }
    setTimeout(() => { addEventListener("pointerdown", stop, true); addEventListener("keydown", stop, true); }, 50);
    current = { stop };
  }

  // ---------- steps ----------
  const $ = s => document.querySelector(s);
  const panel = () => $("#panel");
  const go = cmd => postMessage({ bobpulse: cmd }, location.origin); // app.js deep links
  const openPanel = async id => {
    go({ open: id });
    for (let i = 0; i < 30 && !panel()?.matches(":popover-open"); i++) await wait(50);
    await wait(250);
    panel().scrollTop = 0;
  };

  async function run(step, tag) {
    const note = NOTES[step]?.[lang];
    if (!note) return;
    clearCoach();
    if (step === "lead") {
      go({ scroll: "top" });
      return coach(() => $("#lead"), note.title, note.text, tag);
    }
    if (step === "verify") {
      await openPanel("browser-agent");
      return coach(() => $("#p-body .ins"), note.title, note.text, tag, panel());
    }
    if (step === "strike") {
      await openPanel("crewai");
      return coach(() => $("#p-body li.bad"), note.title, note.text, tag, panel());
    }
    if (step === "buzz") {
      go({ tab: "protocols", scroll: "board" });
      return coach(() => $('#board tr[data-id="mcp"]'), note.title, note.text, tag);
    }
    if (step === "today") {
      go({ scroll: "today" });
      return coach(() => $("#today"), note.title, note.text, tag);
    }
  }

  // ---------- the Tour button and panel ----------
  const UI = {
    en: {
      tour: "Tour", back: "← Zhaoqing Tan", try: "Try", orJust: "or just click around",
      steps: ["Today’s riser", "Bob checks the links", "A struck link", "Talk, not code", "New today"],
      how: "How it works",
      flow: [["14 entities", "MCP, LangGraph, CrewAI…"], ["4 official APIs", "arXiv, GitHub, PyPI, HN · 8 days"],
        ["Score", "z against its own last 7 days"], ["IBM Bob", "opens every link, strikes noise"], ["This page", "reads one JSON, computes nothing"]],
      note: "Real data from 9 Dec 2026, frozen", run: "Bob’s run ↗", deck: "Pitch deck ↗", code: "Code ↗",
      reset: "Reset", close: "Close", other: "中文",
    },
    zh: {
      tour: "导览", back: "← Zhaoqing Tan", try: "试试", orJust: "或者随便点点",
      steps: ["今日升温", "Bob 核验链接", "被划掉的链接", "只有讨论", "今日新发"],
      how: "原理",
      flow: [["14 个实体", "MCP、LangGraph、CrewAI…"], ["4 个官方 API", "arXiv、GitHub、PyPI、HN · 8 天"],
        ["打分", "每个实体只和自己前 7 天比"], ["IBM Bob", "逐条打开链接，划掉噪声"], ["本页", "只读一个 JSON，不做计算"]],
      note: "2026-12-09 的真实数据，已冻结", run: "Bob 的运行记录 ↗", deck: "Pitch deck ↗", code: "代码 ↗",
      reset: "重置", close: "关闭", other: "EN",
    },
  }[lang];
  const STEP_IDS = ["lead", "verify", "strike", "buzz", "today"];
  const STATE_KEYS = ["bobpulse.feeds", "bobpulse.tracked"];
  const h = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  // The page has <base href="web/">, so resolve demo links against the page itself.
  const here = (path) => new URL(path, location.origin + location.pathname).href;
  const link = (text, href, external) => { const a = h("a", null, text); a.href = href; if (external) { a.target = "_blank"; a.rel = "noopener"; } return a; };

  const pane = h("div", "demo-pane"); pane.id = "demo-pane"; pane.popover = "auto"; pane.dataset.keepPanel = "";
  pane.setAttribute("role", "dialog"); pane.setAttribute("aria-label", UI.tour);
  const top = h("div", "demo-top");
  const langLink = link(UI.other, here(`?lang=${lang === "zh" ? "en" : "zh"}`)); langLink.lang = lang === "zh" ? "en" : "zh";
  const reset = h("button", null, UI.reset); reset.type = "button";
  reset.addEventListener("click", () => { try { STATE_KEYS.forEach(k => sessionStorage.removeItem(k)); } catch {} location.reload(); });
  const close = h("button", "demo-x", "×"); close.type = "button"; close.setAttribute("aria-label", UI.close);
  close.addEventListener("click", () => pane.hidePopover());
  top.append(link(UI.back, "https://zhaoqingtan.de/#projects"), h("span", "demo-gap"), langLink, reset, close);

  const ol = h("ol", "demo-steps");
  UI.steps.forEach((label, i) => {
    const b = h("button", null, label); b.type = "button";
    b.prepend(h("span", "demo-n", String(i + 1)));
    b.addEventListener("click", () => {
      ol.querySelectorAll("button").forEach(x => x.removeAttribute("aria-current"));
      b.setAttribute("aria-current", "step");
      pane.hidePopover();
      run(STEP_IDS[i], `${i + 1} / ${STEP_IDS.length}`);
    });
    const li = h("li"); li.append(b); ol.append(li);
  });
  const flow = h("ol", "demo-flow");
  for (const [name, sub] of UI.flow) { const li = h("li", null, name); li.append(h("small", null, sub)); flow.append(li); }
  const links = h("p", "demo-links");
  links.append(link(UI.run, here("web/trace.html"), true), link(UI.deck, here("web/deck.html"), true), link(UI.code, "https://github.com/T-64/bobpulse", true));
  pane.append(top, h("p", "demo-label", UI.try), ol, h("p", "demo-hint", UI.orJust), h("p", "demo-label", UI.how), flow,
    h("p", "demo-hint", UI.note), links);

  const fab = h("button", "demo-fab", UI.tour); fab.type = "button"; fab.dataset.keepPanel = "";
  fab.setAttribute("popovertarget", "demo-pane");
  document.body.append(fab, pane);

  // First visit in this tab: open the panel once so the tour is easy to find.
  try {
    if (!sessionStorage.getItem("bobpulse.demo-seen")) {
      sessionStorage.setItem("bobpulse.demo-seen", "1");
      requestAnimationFrame(() => pane.showPopover());
    }
  } catch {}
})();
