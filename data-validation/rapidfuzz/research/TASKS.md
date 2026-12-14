# TASKS：用户想用 rapidfuzz 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

SCOPE：rapidfuzz 的 fuzz / process / distance 核心能力；中文匹配与近重复去重、本地工具路由为组合场景。不依赖外网。

## 给两段文本打相似度分
- ✅ 对比 ratio / partial / token_sort / token_set → `fuzz-ratio-family`
- ✅ WRatio vs QRatio（含 processor、空串）→ `wratio-qratio`
- ⬜ partial_ratio_alignment 可视化对齐窗口
- ⬜ partial_token_* 系列独立入口

## 在候选列表里模糊检索
- ✅ extractOne 最佳匹配 → `process-extract-one`
- ✅ extract Top-K → `process-extract-topk`
- ✅ score_cutoff 过滤 / 返回 None → `score-cutoff-filter`
- ⬜ extract_iter 流式消费
- ⬜ 自定义纯 Python scorer 接入 process

## 距离与成对矩阵
- ✅ Levenshtein.distance / normalized_similarity / weights → `levenshtein-distance`
- ✅ process.cdist 成对矩阵 → `process-cdist-matrix`
- ⬜ Hamming / Jaro / JaroWinkler 独立案例
- ⬜ cpdist（配对向量）独立案例

## 中文匹配与近重复去重
- ✅ 中文错别字与区名部分匹配 → `chinese-fuzzy-match`
- ✅ 人名/标签近重复去重 → `dedupe-near-names`
- ⬜ 大规模分块去重（百万级）

## 查询路由到工具名
- ✅ 本地 Agent：查询 → 工具名（名+描述双通道）→ `route-query-to-tools`
- ⬜ 与真实 LLM function-calling 串联（需外网/Key，本轮不做）

## 通用操作
- ✅ score_cutoff / processor 已在多案例出现 → 归入 `score-cutoff-filter` 与 WRatio 案例
- ⬜ utils.default_process 独立最小案例（已在多处演示）

## 覆盖结论

核心操作空间（四种 ratio、W/QRatio、extractOne/extract、cutoff、cdist、Levenshtein、中文、去重、工具路由）已有独立可运行案例。剩余缺口多为低频 API 或需外部服务的端到端场景。
