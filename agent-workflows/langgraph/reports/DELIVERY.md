# LangGraph Gallery 交付报告

- **路径**: `Gallery_Taxonomy/agent-workflows/langgraph/`
- **网站端口**: 4321
- **内容语言**: 中文（保留英文 API 名）
- **构建**: `python3 scripts/build_content.py` → 成功（10 cases）

## 案例列表与验证

| # | id | domain/group | level | verification |
|---|---|---|---|---|
| 1 | basic-linear-graph | graphs/basics | basic | local |
| 2 | conditional-intent-router | routing/conditional | basic | local |
| 3 | parallel-fan-out-join | parallel/fanout | basic | local |
| 4 | checkpoint-thread-memory | persistence/memory | basic | local |
| 5 | interrupt-approve-refund | hitl/approve | standard | local |
| 6 | tool-node-weather | tools/toolnode | standard | mock |
| 7 | map-reduce-send | parallel/mapreduce | standard | local |
| 8 | stream-updates | common/streaming | basic | local |
| 9 | retry-until-pass | routing/conditional | standard | local |
| 10 | command-goto-update | routing/command | standard | local |

## 验证分布

- **local**: 9
- **mock**: 1（tool-node-weather）
- **external / partial / unverified**: 0

## 必交付物核对

| 项 | 状态 |
|---|---|
| content/taxonomy.json | ✅ 7 domains |
| content/versions.json | ✅ |
| content/refs.json | ✅ 官方 URL |
| content/CASE_SPEC.md | ✅ |
| content/LOCAL_MODEL.md | ✅ |
| ≥8 cases + examples | ✅ 10 |
| requirements.txt | ✅ |
| README.md（4321） | ✅ |
| reports/DELIVERY.md | ✅ |
| research/VERIFY.md | ✅ |
| build_content.py | ✅ |
| site 首页用 bundle.title | ✅ |
| verificationBadge 五态 | ✅ |

## 主题覆盖

- StateGraph 基础 ✅
- 条件边 ✅
- 并行 fan-out/join ✅
- Send map-reduce ✅
- Checkpoint / 线程记忆 ✅
- interrupt / HITL ✅
- ToolNode 模式 ✅（mock 决策）
- stream updates ✅
- Command goto ✅
- 有限重试循环 ✅

## 启动

```bash
cd Gallery_Taxonomy/agent-workflows/langgraph
python3 scripts/build_content.py
npm --prefix site install
npm run dev   # http://127.0.0.1:4321/
```
