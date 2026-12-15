const state = {
  bundle: null,
  route: parseRoute(),
};

const app = document.getElementById("app");

function parseRoute() {
  const hash = location.hash.replace(/^#/, "") || "/";
  const [path, qs = ""] = hash.split("?");
  const params = new URLSearchParams(qs);
  const parts = path.split("/").filter(Boolean);
  if (parts[0] === "domain" && parts[1]) {
    return { name: "domain", domainId: parts[1], q: params.get("q") || "" };
  }
  if (parts[0] === "case" && parts[1]) {
    return { name: "case", caseId: parts[1] };
  }
  if (parts[0] === "search") {
    return { name: "search", q: params.get("q") || "" };
  }
  if (parts[0] === "common") {
    return { name: "domain", domainId: "common", q: params.get("q") || "" };
  }
  return { name: "home", q: params.get("q") || "" };
}

function navigate(to) {
  location.hash = to;
}

window.addEventListener("hashchange", () => {
  state.route = parseRoute();
  render();
  window.scrollTo({ top: 0, behavior: "instant" });
});

function resolveBundleUrl() {
  const params = new URLSearchParams(location.search);
  const theme = params.get("theme");
  const pkg = params.get("pkg");
  if (theme && pkg) {
    return new URL(`../artifacts/${encodeURIComponent(theme)}/${encodeURIComponent(pkg)}/bundle.json`, location.href).href;
  }
  return new URL("./content/bundle.json", location.href).href;
}

async function loadBundle() {
  const url = resolveBundleUrl();
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) {
    throw new Error("缺少 bundle.json：" + url);
  }
  return res.json();
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function domainById(id) {
  return state.bundle.taxonomy.find((d) => d.id === id);
}

function casesForDomain(domainId) {
  return state.bundle.cases.filter((c) => c.domain === domainId);
}

function groupLabel(domain, groupId) {
  const hit = domain?.groups?.find(([id]) => id === groupId);
  return hit ? hit[1] : groupId;
}

function vStatus(c) {
  return c.verification_status || c.verification?.status || c.verification || "unverified";
}

function verificationBadge(c) {
  const v = vStatus(c);
  const labels = {
    local: "本地已跑通",
    external: "需 API · 未端到端实测",
    partial: "部分验证",
    mock: "模拟验证",
    formal: "形式验证",
    analysis: "分析验证",
    unverified: "未验证",
  };
  const label = labels[v] || "未验证";
  return `<span class="badge ${escapeHtml(v)}">${label}</span>`;
}

function levelBadge(level) {
  if (!level) return "";
  const map = { basic: "基础", standard: "标准", intermediate: "中级", variant: "变体", advanced: "进阶" };
  return `<span class="badge">${map[level] || level}</span>`;
}

function shell(content, { active } = {}) {
  const current = active || state.route.name;
  const hasCatalog = new URLSearchParams(location.search).has("pkg");
  const pkgLabel = (state.bundle?.title || "Operation Gallery").replace(/ Gallery.*/, "");
  return `
    <header class="topbar">
      <div class="shell topbar-inner">
        ${hasCatalog ? `<a class="back-catalog" href="../">← 总库</a>` : ""}
        <a class="brand-mark" href="#/">${escapeHtml(pkgLabel)} <span>Gallery</span></a>
        <nav class="nav-links" aria-label="包内导航">
          <a href="#/" class="${current === "home" ? "is-active" : ""}">首页</a>
          ${state.bundle?.taxonomy?.some((d) => d.id === "common") && casesForDomain("common").length ? `<a href="#/common" class="${state.route.domainId === "common" ? "is-active" : ""}">通用操作</a>` : ""}
          <a href="#/search?q=" class="${current === "search" ? "is-active" : ""}">搜索</a>
        </nav>
      </div>
    </header>
    <main>${content}</main>
    <footer class="footer">
      <div class="shell">
        面向实际任务的完整可运行案例库。每个案例应能独立配置、运行并得到明确结果。
      </div>
    </footer>
  `;
}

function searchBox(value = "") {
  return `
    <form class="search-row" data-search>
      <input name="q" type="search" placeholder="搜索想完成的事情、案例名、API…" value="${escapeHtml(value)}" />
      <button type="submit">搜索</button>
    </form>
  `;
}

function caseRow(c, domainName) {
  const resultHint = c.result?.summary || c.goal || c.description || "";
  return `
    <a class="case-row" href="#/case/${escapeHtml(c.id)}">
      <div>
        <h3>${escapeHtml(c.title)}</h3>
        <p>${domainName ? escapeHtml(domainName) + " · " : ""}${escapeHtml(resultHint)}</p>
      </div>
      <div class="badges">
        ${levelBadge(c.level)}
        ${verificationBadge(c)}
      </div>
    </a>`;
}

function renderHome() {
  const { taxonomy, stats, cases } = state.bundle;
  const outcome = taxonomy.filter((d) => d.kind !== "common");
  const common = taxonomy.find((d) => d.id === "common");

  const statusCounts = {};
  for (const c of cases) {
    const s = vStatus(c);
    statusCounts[s] = (statusCounts[s] || 0) + 1;
  }

  const statChips = [
    `<span class="chip">${cases.length} 个完整案例</span>`,
    statusCounts.local ? `<span class="chip is-ok">${statusCounts.local} 本地已跑通</span>` : "",
    statusCounts.formal ? `<span class="chip is-formal">${statusCounts.formal} 形式验证</span>` : "",
    statusCounts.analysis ? `<span class="chip is-formal">${statusCounts.analysis} 分析验证</span>` : "",
    statusCounts.external ? `<span class="chip is-ext">${statusCounts.external} 需 API</span>` : "",
    statusCounts.mock ? `<span class="chip">${statusCounts.mock} 模拟验证</span>` : "",
    statusCounts.partial ? `<span class="chip">${statusCounts.partial} 部分验证</span>` : "",
    stats?.basic ? `<span class="chip">${stats.basic} 个基础入口</span>` : "",
  ]
    .filter(Boolean)
    .join("");

  const cards = outcome
    .map((domain, index) => {
      const list = casesForDomain(domain.id);
      const basic = list
        .filter((c) => c.level === "basic")
        .sort((a, b) => {
          const ag = domain.groups.findIndex(([id]) => id === a.group);
          const bg = domain.groups.findIndex(([id]) => id === b.group);
          return ag - bg || a.id.localeCompare(b.id);
        })
        .slice(0, 2);
      const presentGroups = new Set(list.map((c) => c.group));
      const groups = domain.groups
        .filter(([id]) => presentGroups.has(id))
        .map(([, label]) => `<span>${escapeHtml(label)}</span>`)
        .join("");
      const basics = basic
        .map((c) => `<li><a href="#/case/${escapeHtml(c.id)}">${escapeHtml(c.title)}</a></li>`)
        .join("");
      return `
        <article class="domain-card color-${escapeHtml(domain.color)}" style="animation-delay:${index * 36}ms">
          <a href="#/domain/${escapeHtml(domain.id)}"><h3>${escapeHtml(domain.name)}</h3></a>
          <p>${escapeHtml(domain.description)}</p>
          <div class="domain-meta"><span>${list.length} 个案例</span>${groups}</div>
          ${basics ? `<ul class="mini-list">${basics}</ul>` : ""}
        </article>`;
    })
    .join("");

  const featured = cases
    .filter((c) => c.level === "basic")
    .slice(0, 8)
    .map((c) => caseRow(c))
    .join("");

  return shell(`
    <section class="shell hero">
      <div class="hero-kicker">Complete runnable cases</div>
      <h1>${escapeHtml(state.bundle.title || "Operation Gallery")}</h1>
      <p>${escapeHtml(state.bundle.description || state.bundle.blurb || "按你要完成的事情组织完整案例：看结果、配环境、复制代码、本地跑通、改成自己的应用。")}</p>
      ${searchBox()}
      <div class="stats">${statChips}</div>
    </section>
    <section class="shell section">
      <div class="section-head">
        <div>
          <h2>按目标成果浏览</h2>
          <p>分类来自真实任务，不是官方模块目录的照搬。</p>
        </div>
      </div>
      <div class="domain-grid">${cards}</div>
    </section>
    ${
      common
        ? `<section class="shell section">
            <div class="section-head">
              <div>
                <h2>通用操作</h2>
                <p>${escapeHtml(common.description)}</p>
              </div>
              <a class="btn" href="#/common">打开通用操作</a>
            </div>
          </section>`
        : ""
    }
    <section class="shell section">
      <div class="section-head">
        <div>
          <h2>基础案例入口</h2>
          <p>每个方向先看这些能独立跑通的最小完整实现。</p>
        </div>
      </div>
      <div class="case-list">${featured}</div>
    </section>
  `);
}

function filterCases(cases, q) {
  const needle = q.trim().toLowerCase();
  if (!needle) return cases;
  return cases.filter((c) => {
    const hay = [
      c.title,
      c.goal,
      c.description,
      c.id,
      c.result?.summary,
      c.result?.sample,
      ...(c.tags || []),
      ...(c.packages || []),
      ...(c.refs || []),
      ...(c.explain || []).map((e) => `${e.target} ${e.text}`),
    ]
      .join(" ")
      .toLowerCase();
    return hay.includes(needle);
  });
}

function renderDomain() {
  const domain = domainById(state.route.domainId);
  if (!domain) {
    return shell(`<div class="shell empty">未找到分类：${escapeHtml(state.route.domainId)}</div>`);
  }
  const q = state.route.q || "";
  const cases = filterCases(casesForDomain(domain.id), q);
  const byGroup = new Map();
  for (const c of cases) {
    if (!byGroup.has(c.group)) byGroup.set(c.group, []);
    byGroup.get(c.group).push(c);
  }

  const sections = domain.groups
    .filter(([id]) => byGroup.has(id))
    .map(([groupId, label]) => {
      const items = byGroup
        .get(groupId)
        .slice()
        .sort((a, b) => {
          const order = { basic: 0, standard: 1, intermediate: 2, variant: 3, advanced: 4 };
          return (order[a.level] ?? 9) - (order[b.level] ?? 9);
        });
      return `
        <details class="group-block" open>
          <summary>
            <span>${escapeHtml(label)}</span>
            <span class="chip">${items.length}</span>
          </summary>
          <div class="case-list">${items.map((c) => caseRow(c)).join("")}</div>
        </details>`;
    })
    .join("");

  return shell(`
    <div class="shell">
      <div class="breadcrumb">
        <a href="#/">首页</a><span>/</span><span>${escapeHtml(domain.name)}</span>
      </div>
      <section class="hero" style="padding-top:0.8rem">
        <h1>${escapeHtml(domain.name)}</h1>
        <p>${escapeHtml(domain.description)}</p>
        ${searchBox(q)}
      </section>
      ${sections || '<div class="empty">没有匹配的案例。</div>'}
    </div>
  `);
}

function renderSearch() {
  const q = state.route.q || "";
  const cases = filterCases(state.bundle.cases, q);
  return shell(
    `
    <div class="shell">
      <section class="hero">
        <h1>搜索案例</h1>
        <p>按想完成的事情、案例名、标签或 API 名称检索。</p>
        ${searchBox(q)}
      </section>
      <div class="case-list" style="padding-bottom:3rem">${
        cases.length
          ? cases.map((c) => caseRow(c, domainById(c.domain)?.name)).join("")
          : '<div class="empty">没有匹配结果。</div>'
      }</div>
    </div>
  `,
    { active: "search" }
  );
}

function renderCase() {
  const allCases = state.bundle.cases;
  const idx = allCases.findIndex((x) => x.id === state.route.caseId);
  const c = allCases[idx];
  if (!c) {
    return shell(`<div class="shell empty">未找到案例：${escapeHtml(state.route.caseId)}</div>`);
  }
  const prevCase = idx > 0 ? allCases[idx - 1] : null;
  const nextCase = idx >= 0 && idx < allCases.length - 1 ? allCases[idx + 1] : null;

  const domain = domainById(c.domain);
  const setup = c.setup || {};
  const installList = setup.install || [];
  const install = installList.map((x) => `<code>${escapeHtml(x)}</code>`).join("<br>");
  const env = (setup.env || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li>无</li>";
  const files = (setup.files || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li>无额外文件</li>";
  const runCmd = c.run || `python examples/${c.id.replaceAll("-", "_")}.py`;
  const codeLines = (c.code || "").split("\n").length;

  const explain = (c.explain || [])
    .map(
      (e) => `
      <div class="explain-item">
        <dt><code>${escapeHtml(e.target)}</code></dt>
        <dd>${escapeHtml(e.text)}</dd>
      </div>`
    )
    .join("");
  const modify = (c.modify || [])
    .map(
      (m) => `
      <div class="explain-item">
        <dt>${escapeHtml(m.change)}</dt>
        <dd>${escapeHtml(m.how)}</dd>
      </div>`
    )
    .join("");
  const refs = (c.refs || [])
    .map((id) => {
      const ref = state.bundle.refs?.[id];
      if (!ref) return "";
      return `<li><a href="${escapeHtml(ref.url)}" target="_blank" rel="noreferrer">${escapeHtml(ref.title)}</a></li>`;
    })
    .join("");
  const related = (c.related || [])
    .map((id) => {
      const hit = allCases.find((x) => x.id === id);
      if (!hit) return "";
      return `<li><a href="#/case/${escapeHtml(id)}">${escapeHtml(hit.title)}</a></li>`;
    })
    .join("");
  const packages = (c.packages || [])
    .map((p) => {
      const ver = state.bundle.versions?.[p];
      return `<span class="chip">${escapeHtml(ver || p)}</span>`;
    })
    .join(" ");
  const vnote = typeof c.verification === "object" ? c.verification.note : "";

  return shell(`
    <div class="shell">
      <div class="breadcrumb">
        <a href="#/">首页</a><span>/</span>
        <a href="#/domain/${escapeHtml(c.domain)}">${escapeHtml(domain?.name || c.domain)}</a><span>/</span>
        <span>${escapeHtml(groupLabel(domain, c.group))}</span>
      </div>
      <div class="detail-layout">
        <section class="panel stack">
          <div class="badges" style="justify-content:start">
            ${levelBadge(c.level)}
            ${verificationBadge(c)}
            ${c.kind ? `<span class="badge">${escapeHtml(c.kind)}</span>` : ""}
          </div>
          <h1>${escapeHtml(c.title)}</h1>
          <p class="lede">${escapeHtml(c.goal || c.description || "")}</p>

          <div class="result-box">
            <h2>运行后你会得到什么</h2>
            <p>${escapeHtml(c.result?.summary || "")}</p>
            <pre class="result-sample">${escapeHtml(c.result?.sample || "")}</pre>
          </div>

          <div>
            <h2>环境与运行</h2>
            <div class="meta-grid">
              <div><dt>Python</dt><dd>${escapeHtml(setup.python || ">=3.10")}</dd></div>
              <div><dt>安装</dt><dd>${install || "见 requirements.txt"}</dd></div>
              <div><dt>环境变量</dt><dd><ul class="plain">${env}</ul></dd></div>
              <div><dt>附加文件</dt><dd><ul class="plain">${files}</ul></dd></div>
              <div><dt>依赖口径</dt><dd style="display:flex;flex-wrap:wrap;gap:0.35rem;margin-top:0.35rem">${packages || "无"}</dd></div>
            </div>
            <div class="cmd-bar">
              <code>${escapeHtml(runCmd)}</code>
              <button type="button" class="cmd-copy" data-copy-text="${escapeHtml(runCmd)}">复制命令</button>
            </div>
          </div>

          <div class="code-wrap">
            <div class="code-toolbar">
              <span>${escapeHtml(c.id.replaceAll("-", "_"))}.py · ${codeLines} 行</span>
              <button type="button" data-copy>复制完整代码</button>
            </div>
            <pre><code id="case-code">${escapeHtml(c.code || "")}</code></pre>
          </div>
        </section>

        <aside class="panel stack">
          <div>
            <h2>关键实现说明</h2>
            <div class="meta-grid">${explain || "<p class='muted'>本案例以代码自解释为主。</p>"}</div>
          </div>
          <div>
            <h2>如何改成你的应用</h2>
            <div class="meta-grid">${modify || "<p class='muted'>先跑通，再替换数据与工具函数。</p>"}</div>
          </div>
          <div>
            <h2>验证状态</h2>
            <p>${verificationBadge(c)}</p>
            <p class="muted">${escapeHtml(vnote || "")}</p>
            <p class="muted">${escapeHtml(c.limits || "")}</p>
          </div>
          <div>
            <h2>参考来源</h2>
            <ul class="ref-list">${refs || "<li>无</li>"}</ul>
          </div>
          <div>
            <h2>相关案例</h2>
            <ul class="related-list">${related || "<li>无</li>"}</ul>
          </div>
        </aside>
      </div>

      ${
        prevCase || nextCase
          ? `<nav class="case-pager" aria-label="案例翻页">
              ${
                prevCase
                  ? `<a class="pager-link" href="#/case/${escapeHtml(prevCase.id)}">
                      <span class="pager-dir">← 上一个案例</span>
                      <span class="pager-title">${escapeHtml(prevCase.title)}</span>
                    </a>`
                  : ""
              }
              ${
                nextCase
                  ? `<a class="pager-link is-next" href="#/case/${escapeHtml(nextCase.id)}">
                      <span class="pager-dir">下一个案例 →</span>
                      <span class="pager-title">${escapeHtml(nextCase.title)}</span>
                    </a>`
                  : ""
              }
            </nav>`
          : ""
      }
    </div>
  `);
}

function bindUi() {
  const form = app.querySelector("[data-search]");
  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const q = new FormData(form).get("q") || "";
      if (state.route.name === "domain") {
        navigate(`/domain/${state.route.domainId}?q=${encodeURIComponent(q)}`);
      } else {
        navigate(`/search?q=${encodeURIComponent(q)}`);
      }
    });
  }
  const copyBtn = app.querySelector("[data-copy]");
  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const code = document.getElementById("case-code")?.textContent || "";
      await navigator.clipboard.writeText(code);
      copyBtn.textContent = "已复制";
      setTimeout(() => {
        copyBtn.textContent = "复制完整代码";
      }, 1400);
    });
  }
  for (const btn of app.querySelectorAll("[data-copy-text]")) {
    btn.addEventListener("click", async () => {
      await navigator.clipboard.writeText(btn.dataset.copyText || "");
      const old = btn.textContent;
      btn.textContent = "已复制";
      setTimeout(() => {
        btn.textContent = old;
      }, 1400);
    });
  }
}

function render() {
  if (!state.bundle) {
    app.innerHTML = shell(`<div class="shell empty">正在加载案例…</div>`);
    return;
  }
  document.title = `${state.bundle.title || "Operation Gallery"} · Gallery for TE`;
  if (state.route.name === "domain") app.innerHTML = renderDomain();
  else if (state.route.name === "case") app.innerHTML = renderCase();
  else if (state.route.name === "search") app.innerHTML = renderSearch();
  else app.innerHTML = renderHome();
  bindUi();
}

async function boot() {
  try {
    state.bundle = await loadBundle();
    render();
  } catch (error) {
    app.innerHTML = shell(`<div class="shell empty">${escapeHtml(error.message || String(error))}</div>`);
  }
}

boot();
