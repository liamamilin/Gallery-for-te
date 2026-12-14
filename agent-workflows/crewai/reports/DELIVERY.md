# CrewAI Gallery — 交付报告

日期：2026-12-14  
路径：`Gallery_Taxonomy/agent-workflows/crewai/`  
端口：`4325`

## 1. 网站

```bash
npm install --prefix site
npm run dev   # http://127.0.0.1:4325/
```

`site/src/main.js`：首页 h1 使用 `bundle.title`；验证徽章支持 local / external / mock / partial。

## 2. 锁定版本

- Python 3.12 venv
- `crewai==1.15.52`（含 crewai-core / crewai-cli）
- 已核对：`Agent` `Task` `Crew` `Process` `LLM` `crewai.tools` `crewai.flow.flow`

## 3. 分类（taxonomy）

crews / agents / tasks / process / tools / flows / common

## 4. 案例（10）

| id | verification |
|---|---|
| first-sequential-crew | local |
| crew-kickoff-output | local |
| agent-role-goal-backstory | local |
| task-context-chain | local |
| hierarchical-manager | local |
| custom-tool-search | local |
| simple-flow-state | local |
| yaml-style-config | local |
| llm-ollama-openai-compat | local |
| memory-crew | **partial**（缺 chromadb，已降级可跑） |

## 5. 验证证据

- `research/VERIFY.md`
- `research/build-a/run-log.txt`
- `content/verification.json`

## 6. 已知限制

- Ollama `think` 不能经 OpenAI SDK `additional_params` 传递
- hierarchical / 工具调用延迟高
- 完整 Crew memory 需 `pip install 'crewai[chromadb]'`

## 7. 构建

`python3 scripts/build_content.py` → `site/public/content/bundle.json`
