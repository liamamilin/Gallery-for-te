const THEME_META = {
  "model-loading-training": {
    name: "模型加载与训练",
    blurb: "张量、预训练模型、Tokenizer、数据集与微调相关工具。",
  },
  "model-api": {
    name: "模型 API 调用",
    blurb: "云端与本地模型接口、统一路由与重试。",
  },
  "data-validation": {
    name: "数据处理与验证",
    blurb: "结构校验、结构化输出、Token 计数与重试。",
  },
  "rag-vector": {
    name: "RAG 与向量检索",
    blurb: "Embedding、向量库、索引与文档解析。",
  },
  "agent-workflows": {
    name: "Agent 与工作流",
    blurb: "Agent 框架、图工作流、MCP 与多 Agent 协作。",
  },
  "api-serving": {
    name: "API 服务与推理部署",
    blurb: "服务框架、HTTP 客户端、推理服务与流式输出。",
  },
  "eval-observability": {
    name: "评估与可观测性",
    blurb: "测试、RAG 评估、追踪与实验管理。",
  },
  stdlib: {
    name: "Python 标准库",
    blurb: "异步、并发、日志、类型与路径等工程基础。",
  },
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function galleryHref(theme, pkg) {
  const q = new URLSearchParams({ theme, pkg });
  return `./gallery/?${q.toString()}`;
}

async function main() {
  const res = await fetch("./galleries.json", { cache: "no-store" });
  if (!res.ok) {
    throw new Error("缺少 galleries.json，请先运行 python3 scripts/prepare_pages.py");
  }
  const data = await res.json();
  const themesEl = document.getElementById("themes");
  const statsEl = document.getElementById("stats");
  const q = document.getElementById("q");

  const totalCases = data.galleries.reduce((n, g) => n + (g.cases || 0), 0);
  const priorityA = data.galleries.filter((g) => g.priority === "A").length;

  statsEl.innerHTML = `
    <div><dt>Galleries</dt><dd>${data.galleries.length}</dd></div>
    <div><dt>Themes</dt><dd>${data.themes.length}</dd></div>
    <div><dt>Cases</dt><dd>${totalCases}</dd></div>
    <div><dt>Priority A</dt><dd>${priorityA}</dd></div>
  `;

  const byTheme = new Map(data.themes.map((t) => [t.id, []]));
  for (const g of data.galleries) {
    if (!byTheme.has(g.theme)) byTheme.set(g.theme, []);
    byTheme.get(g.theme).push(g);
  }

  themesEl.innerHTML = data.themes
    .map((theme, index) => {
      const meta = THEME_META[theme.id] || { name: theme.id, blurb: "" };
      const pkgs = byTheme.get(theme.id) || [];
      const cards = pkgs
        .map((g) => {
          const hay = `${g.package} ${g.title} ${g.description || ""} ${meta.name}`.toLowerCase();
          return `
            <a class="pkg" data-hay="${escapeHtml(hay)}" href="${galleryHref(g.theme, g.package)}">
              <span class="pkg-name">${escapeHtml(g.package)}</span>
              <span class="pkg-meta">
                <span class="badge ${escapeHtml((g.priority || "").toLowerCase())}">${escapeHtml(g.priority || "?")}</span>
                <span class="badge">${g.cases || 0} cases</span>
              </span>
              <p class="pkg-desc">${escapeHtml(g.description || g.title || "")}</p>
            </a>
          `;
        })
        .join("");

      return `
        <article class="theme" data-theme="${escapeHtml(theme.id)}" style="animation-delay:${index * 40}ms">
          <div class="theme-head">
            <div>
              <h2>${escapeHtml(meta.name)}</h2>
              <p>${escapeHtml(meta.blurb)}</p>
            </div>
            <span class="theme-count">${pkgs.length} packages · ${theme.id}</span>
          </div>
          <div class="pkg-grid">${cards}</div>
        </article>
      `;
    })
    .join("");

  const filter = () => {
    const needle = q.value.trim().toLowerCase();
    for (const theme of themesEl.querySelectorAll(".theme")) {
      let visible = 0;
      for (const pkg of theme.querySelectorAll(".pkg")) {
        const show = !needle || pkg.dataset.hay.includes(needle);
        pkg.classList.toggle("hidden", !show);
        if (show) visible += 1;
      }
      theme.classList.toggle("hidden", visible === 0);
    }
  };

  q.addEventListener("input", filter);
}

main().catch((err) => {
  document.getElementById("themes").innerHTML = `<p style="color:#8a1f1f">${escapeHtml(err.message)}</p>`;
});
