# 统一案例规范（CrewAI Gallery）

主规范对齐：`../langchain/content/CASE_SPEC.md`。本文件补充 CrewAI 口径。

## 文件布局

```text
content/
  taxonomy.json
  versions.json
  refs.json
  verification.json
  cases/<id>.json
examples/<id_with_underscores>.py
examples/_gallery_llm.py   # 共享本地 LLM 工厂（可选引用，须在 case.setup.files 声明）
```

## cases/<id>.json 必填字段

与 LangChain CASE_SPEC 相同：`id`、`domain`/`group`、`level`、`title`、`goal`、`result`、`setup`、`packages`、`run`、`input`、`explain`、`modify`、`limits`、`refs`、`tags`、`kind`、`verification`、`related`。

`verification.status`：`local` | `external` | `mock` | `partial` | `unverified`

## CrewAI 硬规则

1. 每个案例自带 `Agent` / `Task` / `Crew`（或 Flow）组装与 `kickoff` 入口。
2. LLM 默认用 `crewai.LLM(model="ollama/...", base_url=...)`；禁止隐式依赖未声明的全局 Key。
3. 网页展示代码必须与 `examples/` 同源（`build_content.py` 注入）。
4. Mock / partial 不得标成 local。
