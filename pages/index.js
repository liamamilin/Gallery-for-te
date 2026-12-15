const THEME_META = {
  "model-loading-training": {
    name: "模型加载与训练",
    blurb: "张量、预训练模型、Tokenizer、数据集与微调相关工具。",
    track: "ai",
    color: "#0b6e6a",
  },
  "model-api": {
    name: "模型 API 调用",
    blurb: "云端与本地模型接口、统一路由与重试。",
    track: "ai",
    color: "#1b5e8a",
  },
  "data-validation": {
    name: "数据处理与验证",
    blurb: "结构校验、结构化输出、Token 计数与重试。",
    track: "ai",
    color: "#5b4b8a",
  },
  "rag-vector": {
    name: "RAG 与向量检索",
    blurb: "Embedding、向量库、索引与文档解析。",
    track: "ai",
    color: "#0f766e",
  },
  "agent-workflows": {
    name: "Agent 与工作流",
    blurb: "Agent 框架、图工作流、MCP 与多 Agent 协作。",
    track: "ai",
    color: "#9a4a1a",
  },
  "api-serving": {
    name: "API 服务与推理部署",
    blurb: "服务框架、HTTP 客户端、推理服务与流式输出。",
    track: "ai",
    color: "#1d4f91",
  },
  "eval-observability": {
    name: "评估与可观测性",
    blurb: "测试、RAG 评估、追踪与实验管理。",
    track: "ai",
    color: "#8c3558",
  },
  stdlib: {
    name: "Python 标准库",
    blurb: "异步、并发、日志、类型与路径等工程基础。",
    track: "ai",
    color: "#445563",
  },
  "info-knowledge": {
    name: "信息与知识管理",
    blurb: "剪藏、OCR、订阅、书目与存档。",
    track: "digital",
    color: "#0e7490",
  },
  "content-collab": {
    name: "内容生产与协作",
    blurb: "办公文档、图像、Markdown、PDF 与媒体加工。",
    track: "digital",
    color: "#a15c12",
  },
  "product-ops": {
    name: "产品设计与运营",
    blurb: "反馈文本分析与原型流程图。",
    track: "digital",
    color: "#9b3b5a",
  },
  "data-engineering": {
    name: "数据工程与分析",
    blurb: "导入、清洗、统计、机器学习与可视化。",
    track: "digital",
    color: "#1f5a8c",
  },
  "software-dev": {
    name: "软件与应用开发",
    blurb: "CLI、Web、GUI、测试与打包。",
    track: "digital",
    color: "#3f6b1f",
  },
  "infra-ops": {
    name: "计算环境与基础设施",
    blurb: "系统指标、DNS、压缩包与容器。",
    track: "digital",
    color: "#475569",
  },
  automation: {
    name: "自动化与系统集成",
    blurb: "文件批处理、队列、调度与编排。",
    track: "digital",
    color: "#6d4c91",
  },
  "security-gov": {
    name: "安全隐私与治理",
    blurb: "依赖审计、哈希、密钥与隐私识别。",
    track: "digital",
    color: "#991b1b",
  },
  "ai-ml-engineering": {
    name: "AI 与机器学习工程",
    blurb: "生成、音视频输入与相关工程补充。",
    track: "digital",
    color: "#0f6b5c",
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
  const pillsEl = document.getElementById("theme-pills");
  const matchCountEl = document.getElementById("match-count");
  const q = document.getElementById("q");
  const segBtns = Array.from(document.querySelectorAll(".seg-btn"));
  const backTopBtn = document.getElementById("back-top");

  const totalGalleries = data.galleries.length;
  const totalCases = data.galleries.reduce((n, g) => n + (g.cases || 0), 0);
  const priorityA = data.galleries.filter((g) => g.priority === "A").length;

  statsEl.innerHTML = `
    <div><dt>Galleries</dt><dd>${totalGalleries}</dd></div>
    <div><dt>Themes</dt><dd>${data.themes.length}</dd></div>
    <div><dt>Cases</dt><dd>${totalCases.toLocaleString()}</dd></div>
    <div><dt>Priority A</dt><dd>${priorityA}</dd></div>
  `;

  const byTheme = new Map(data.themes.map((t) => [t.id, []]));
  for (const g of data.galleries) {
    if (!byTheme.has(g.theme)) byTheme.set(g.theme, []);
    byTheme.get(g.theme).push(g);
  }

  pillsEl.innerHTML = data.themes
    .map((theme) => {
      const meta = THEME_META[theme.id] || { name: theme.id, track: "digital" };
      const count = (byTheme.get(theme.id) || []).length;
      return `<a class="theme-pill" data-theme-pill="${escapeHtml(theme.id)}" data-track="${escapeHtml(meta.track)}" href="#theme-${escapeHtml(theme.id)}">${escapeHtml(meta.name)} <em>${count}</em></a>`;
    })
    .join("");

  themesEl.innerHTML =
    data.themes
      .map((theme, index) => {
        const meta = THEME_META[theme.id] || { name: theme.id, blurb: "", track: "digital", color: "#0b6e6a" };
        const pkgs = byTheme.get(theme.id) || [];
        const trackLabel = meta.track === "ai" ? "AI / Stdlib" : "数字工作";
        const cards = pkgs
          .map((g) => {
            const hay = `${g.package} ${g.title} ${g.description || ""} ${meta.name} ${theme.id}`.toLowerCase();
            const prio = (g.priority || "?").toUpperCase();
            return `
              <a class="pkg" data-hay="${escapeHtml(hay)}" data-prio="${escapeHtml(prio)}" data-track="${escapeHtml(meta.track)}" href="${galleryHref(g.theme, g.package)}">
                <div class="pkg-top">
                  <span class="pkg-name">${escapeHtml(g.package)}</span>
                  <span class="pkg-arrow" aria-hidden="true">↗</span>
                </div>
                <div class="pkg-meta">
                  <span class="badge ${escapeHtml(prio.toLowerCase())}">${escapeHtml(prio === "A" ? "核心 A" : prio === "B" ? "扩展 B" : prio)}</span>
                  <span class="badge">${g.cases || 0} cases</span>
                </div>
                <p class="pkg-desc">${escapeHtml(g.description || g.title || "")}</p>
              </a>
            `;
          })
          .join("");

        return `
          <article class="theme" id="theme-${escapeHtml(theme.id)}" data-theme="${escapeHtml(theme.id)}" data-track="${escapeHtml(meta.track)}" style="--theme-color:${escapeHtml(meta.color)};animation-delay:${Math.min(index * 28, 280)}ms">
            <div class="theme-head">
              <div>
                <div class="theme-title-row">
                  <span class="theme-dot" aria-hidden="true"></span>
                  <h2>${escapeHtml(meta.name)}</h2>
                  <span class="theme-track-tag">${trackLabel}</span>
                </div>
                <p>${escapeHtml(meta.blurb)}</p>
              </div>
              <span class="theme-count">${pkgs.length} packages · ${theme.id}</span>
            </div>
            <div class="pkg-grid">${cards}</div>
          </article>
        `;
      })
      .join("") +
    `<div class="empty-state" id="empty-state" hidden>
      <p>没有找到匹配的 Gallery 包。</p>
      <button type="button" class="empty-reset" id="empty-reset">清空筛选条件</button>
    </div>`;

  let activeTrack = "all";
  const emptyStateEl = document.getElementById("empty-state");
  const emptyResetBtn = document.getElementById("empty-reset");

  const applyFilter = () => {
    const needle = q.value.trim().toLowerCase();
    let shownPkgs = 0;
    let shownThemes = 0;

    for (const theme of themesEl.querySelectorAll(".theme")) {
      const tid = theme.dataset.theme;
      let visibleInTheme = 0;
      for (const pkg of theme.querySelectorAll(".pkg")) {
        const matchTrack =
          activeTrack === "all" ||
          (activeTrack === "priorityA" ? pkg.dataset.prio === "A" : pkg.dataset.track === activeTrack);
        const matchSearch = !needle || pkg.dataset.hay.includes(needle);
        const show = matchTrack && matchSearch;
        pkg.classList.toggle("hidden", !show);
        if (show) {
          visibleInTheme += 1;
          shownPkgs += 1;
        }
      }
      const themeHidden = visibleInTheme === 0;
      theme.classList.toggle("hidden", themeHidden);
      if (!themeHidden) shownThemes += 1;

      const pill = pillsEl.querySelector(`[data-theme-pill="${CSS.escape(tid)}"]`);
      if (pill) {
        pill.classList.toggle("hidden", themeHidden);
        const em = pill.querySelector("em");
        if (em) em.textContent = String(visibleInTheme);
      }
    }

    matchCountEl.textContent =
      shownPkgs === totalGalleries
        ? `共 ${totalGalleries} 个包 · ${data.themes.length} 主题`
        : `匹配 ${shownPkgs} / ${totalGalleries} 个包 · ${shownThemes} 主题`;
    emptyStateEl.hidden = shownPkgs > 0;
  };

  segBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeTrack = btn.dataset.track || "all";
      segBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-selected", String(active));
      });
      applyFilter();
    });
  });

  q.addEventListener("input", applyFilter);

  emptyResetBtn.addEventListener("click", () => {
    q.value = "";
    activeTrack = "all";
    segBtns.forEach((b) => {
      const active = b.dataset.track === "all";
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-selected", String(active));
    });
    applyFilter();
    q.focus();
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== q && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      q.focus();
      q.select();
    } else if (e.key === "Escape" && (document.activeElement === q || q.value)) {
      q.value = "";
      q.blur();
      applyFilter();
    }
  });

  window.addEventListener(
    "scroll",
    () => {
      backTopBtn.hidden = window.scrollY < 480;
    },
    { passive: true }
  );
  backTopBtn.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  applyFilter();
}

main().catch((err) => {
  document.getElementById("themes").innerHTML = `<p style="color:#991b1b">${escapeHtml(err.message)}</p>`;
});
