# 独立质量审查：eval-observability

- **主题根目录**：`Gallery_Taxonomy/eval-observability/`
- **包**：deepeval, langfuse, mlflow, opentelemetry, pytest, ragas
- **审查日期**：2026-12-15
- **审查范围**：结构、案例独立、验证诚实（mock/external）、description、基础入口、代码抽查
- **约束**：独立审查；不大规模改代码

---

## 总览

| 包 | 案例数 | 结构 | 验证标注 | 案例独立 | 基础入口 | 说明文案 | 总体 |
|---|---:|---|---|---|---|---|---|
| pytest | 12 | 优 | 状态正确，但 case note 过期 | 优 | 优 | 优 | 主题标杆 |
| mlflow | 8 | 良 | local 诚实 | 良（共享 store） | 良（taxonomy 有空组） | 偏薄 | 可用 |
| opentelemetry | 8 | 良 | local 诚实 | 优 | **弱**（traces/basic 空） | 偏薄 | 可用 |
| deepeval | 8 | 良 | local/external 诚实 | 良（共享自定义 Metric） | 良 | 偏薄 | 可用 |
| ragas | 8 | 良 | local/external 诚实 | 良（lzma shim） | 良 | 偏薄 | 可用 |
| langfuse | 8 | 结构齐但分类空组 | mock 标注诚实 | 依赖 Mock 运行时 | 分类空组 | 偏薄 | **严重质量问题** |

六包目录骨架一致：`content/`、`examples/`、`site/`、`scripts/build_content.py`、`reports/VERIFY.md`、`README` 启动入口与端口（4341–4346）。案例 JSON ↔ `examples/*.py` 一一对应，bundle 均能嵌入源码。

---

## 严重问题

### S1. langfuse：默认路径几乎不验证真实 SDK（违反 SPEC §8.3）

**证据**

- `_gallery_runtime.make_client()` 无密钥时直接返回 `MockLangfuse()`，**不 import `langfuse`**。
- 验证日志一律 `mode= mock` / `MockLangfuse`（见 `reports/logs/*.log`）。
- `event_and_metadata.py`、`score_trace.py` 源码中甚至不出现 `langfuse` 字样；`nested_spans_mock.py` 在有密钥时仍**强制改回 Mock**。
- `create_trace_span.py` 在 mock 路径演示 `client.trace().span()`；有密钥分支却改走 `@observe`，与案例标题「创建 Trace 与 Span」不一致。

**判定**：verification 标 `mock` 本身诚实，但把真实 tracing API **整体替换**成自研内存 Mock，且默认验收不触达 SDK——属于「无意义模拟冒充包能力」。用户复制案例代码无法迁移到真实 Langfuse。

**建议（不在本次改码）**：至少 1–2 个案例在无密钥时用真实 SDK + local/disabled exporter 或明确 `partial`；mock 案例在 `limits`/标题中标明「Mock API 非 SDK」；有密钥路径 API 与标题对齐。

### S2. Taxonomy 空组：导航宣称的基础入口无案例

| 包 | 空组 | 影响 |
|---|---|---|
| **langfuse** | `client/init`、`client/mock` | 客户端初始化/Mock 模式在分类树无落点 |
| **opentelemetry** | `traces/basic` | 「基础 span」类别空；实际 bootstrap 落在 `common/setup` |
| mlflow | `common/setup` | 次要 |
| deepeval | `common/mock` | 次要 |

**判定**：opentelemetry / langfuse 的空组直接损害「第一次接触能否找到基础入口」（SPEC §6.4 / §10.3）。

### S3. pytest：VERIFY 已通过，但 case JSON 验证 note 仍写「待实跑后更新」

- `reports/VERIFY.md`：12/12 退出码 0，含日志路径。
- 全部 `content/cases/*.json` 的 `verification.note` 仍为「待实跑后更新」，且多数**缺 `evidence` 字段**。
- 网站/bundle 会展示过期 note，削弱验证诚实性的展示层（状态 `local`/`mock` 本身正确）。

---

## 中等问题

1. **说明文案（description / explain）偏薄**（deepeval / langfuse / mlflow / otel / ragas）：多数 `explain` 仅一句；pytest 明显更好。`meta.description` 各包有，但 `build_content.py` **未写入 bundle**，站点首页拿不到包级 description。
2. **mlflow 工作区污染**：包根目录存在 `.deepeval/` 缓存（他包运行残留）；`fixtures/mlruns` 空、`mlruns-fresh` 有数据，默认 `STORE_DIR` 与验证时 env 可能不一致。
3. **langfuse / otel / mlflow `versions.json`** 部分写 `"pip"` 而非钉死版本；langfuse 尤其无法对照「验过哪版 SDK」。
4. **deepeval / ragas**：`import-probe` 作为独立案例价值偏低；GEval / Faithfulness / AnswerRelevancy 的「basic」案例在无密钥时仅 SKIP——入口诚实但教学价值有限（可接受，宜在分类上引导到可本地跑的 custom/nonllm 案例）。
5. **案例对 `_gallery_runtime` 的依赖**：除 pytest 外普遍存在；setup.files 有声明，独立可跑，但用户「单文件复制」会缺辅助模块（langfuse Mock、otel setup、mlflow configure、ragas lzma shim、deepeval KeywordOverlapMetric）。

---

## 分项检查

### 结构

- 主题六包布局统一，端口不冲突，README 含 venv / build / `npm run dev`。
- 无主题级聚合站（若上层 `_site` 负责则不在本审查扣分）。

### 案例独立

- 每案例独立 `examples/*.py` + `run` 命令；无跨案例「先跑 A 再跑 B」硬依赖。
- mlflow 共享 file/sqlite store 目录，并行或脏 store 可能互相影响（中等）。
- langfuse / deepeval 共享 helper 可接受；langfuse 问题在于 helper **替代**了包本身。

### 验证诚实（mock / external / local）

| 包 | 结论 |
|---|---|
| pytest | status 正确；note/evidence 展示层过期（S3） |
| deepeval | 2× external 日志为 SKIP/EXTERNAL，未伪造分数；local 有日志 |
| ragas | Faithfulness external 诚实；nonllm local 诚实 |
| langfuse | 全部 mock，标注诚实，但能力被 Mock 掏空（S1） |
| mlflow | 全部 local，日志有 run_id / artifact 行为 |
| opentelemetry | 全部 local，Console exporter 日志可见真实 SDK span |

### description

- 包级 `content/meta.json` → `description`：六包均有一句定位，质量合格。
- 案例级无独立 `description` 字段（schema 用 `goal` + `explain[]`）；非 pytest 包 explain 过短。
- bundle 缺 meta.description（集成缺口）。

### 基础入口

- **pytest**：`basic-first-test` 清晰，各类均有可跑 basic。
- **mlflow**：tracking URI + start_run 入口清楚。
- **ragas / deepeval**：样本/自定义指标可本地入门；LLM 指标诚实 external。
- **opentelemetry**：缺 `traces/basic` 挂载（S2）。
- **langfuse**：缺 `client/*` 挂载，且入门案例不接触 SDK（S1+S2）。

### 代码抽查摘要

- **pytest**：驱动写临时测试再调 pytest，模式清晰；`asyncio-mock-llm` FakeLLM 与 mock 标注一致。
- **opentelemetry**：`http_client_manual_span` 本地 HTTPServer，无外网；`llm_ish` 明确 fake complete + gen_ai 属性。
- **mlflow**：`configure()` + 真实 `mlflow.start_run`；sklearn autolog 关闭大模型落盘，合理。
- **deepeval**：`KeywordOverlapMetric` 继承 `BaseMetric`，走真实 `assert_test`；失败演示捕获 AssertionError，退出成功语义正确。
- **ragas**：nonllm 指标调真实 `ragas.metrics.collections`；lzma shim 为环境垫片，需在 limits 保持可见。
- **langfuse**：见 S1。

---

## 每包一句话

| 包 | 一句话 |
|---|---|
| **deepeval** | 自定义 Metric + assert/evaluate 本地闭环扎实，LLM 指标 external 诚实，但 explain 偏薄且含偏弱的 import-probe。 |
| **langfuse** | 验证标 mock 诚实，然而默认整包用自研 MockLangfuse、基本不触达 SDK，属主题最严重质量缺陷。 |
| **mlflow** | 本地 Tracking/file store 案例可复现且标注 local，需清理 `.deepeval` 残留并理顺 fixtures store 路径。 |
| **opentelemetry** | Console exporter 下 traces/metrics/HTTP 抽查为真 SDK，但 taxonomy 的 `traces/basic` 空组损害基础入口。 |
| **pytest** | 主题质量标杆：12 案例独立可跑、文案充分；务必回写 case `verification.note/evidence` 与 VERIFY 对齐。 |
| **ragas** | 非 LLM 指标本地真实、Faithfulness external 诚实；依赖 lzma shim 与偏短 explain，整体可接受。 |

---

## 建议优先级（供主 Agent，本审查不改码）

1. **P0**：重做或收缩 langfuse——真实 SDK 路径 + 标明 Mock 边界；填 `client/init|mock` 或删空组。
2. **P0**：opentelemetry 将 `provider-console-setup`（或新建最小 span）挂到 `traces/basic`，或删除空组。
3. **P1**：pytest 批量更新 case verification note/evidence。
4. **P1**：build_content 注入 `meta.description`；加厚非 pytest 包的 `explain`。
5. **P2**：清理 mlflow `.deepeval/`；versions 钉版本；弱化纯 import-probe。

---

## 审查结论

主题骨架与多数包的 **local/external/mock 状态标注**大体可信；**pytest / mlflow / opentelemetry / deepeval / ragas** 达到可浏览、可本地演示的水平。  
**不得视为主题完成**的阻断项：**langfuse 默认 Mock 掏空 SDK（S1）**、**taxonomy 空组导致基础入口断裂（S2）**、**pytest 验证展示层过期（S3）**。
