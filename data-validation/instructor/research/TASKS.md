# TASKS：用户想用 instructor 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

## 从文本抽取结构化对象
- ✅ 一句自我介绍 → 单对象 `UserInfo` → `extract-basic-user-info`
- ✅ 发票/订单嵌套模型（含 Enum、date、本地合计）→ `extract-nested-invoice`
- ✅ 一段纪要抽出多联系人（`List[T]` 与包装模型）→ `extract-list-contacts`
- ✅ 工单/意图枚举分类 → `enum-classify-ticket`
- ⬜ 图片 / 多模态抽取（需 vision 模型与真实 API）
- ⬜ Anthropic / Gemini 等非 OpenAI 兼容 provider（本 Gallery 聚焦 OpenAI 兼容）

## 校验失败后自动重试
- ✅ `Field` + `field_validator` 失败 → 把错误塞回 messages 再抽 → `validation-retry-feedback`
- ⬜ 自定义 Tenacity `Retrying` 策略、`token_budget`
- ⬜ `context` / `ValidationInfo` 引用原文校验（如 citation 必须出现在源文本）

## 流式结构化输出
- ✅ `create_partial`：字段逐步从 None 填满 → `stream-partial-user`
- ✅ `create_iterable`：每完成一条记录就 yield → `stream-iterable-users`
- ⬜ 异步 `AsyncInstructor` + `create_partial` / `create_iterable`

## 客户端与协议模式
- ✅ `OPENAI_API_KEY` / `OPENAI_API_BASE` / `OPENAI_MODEL` → `openai-compatible-env`
- ✅ `Mode.TOOLS` vs `Mode.JSON` 请求形态对比 → `mode-json-vs-tools`
- ⬜ `Mode.JSON_SCHEMA` / Responses API（`RESPONSES_TOOLS`）
- ⬜ `from_provider("openai/...")` 新入口（文档已推；本库案例统一 `from_openai` 以兼容 OpenAI 兼容网关）

## 缺口与刻意不做
- 真实 LLM 质量回归：无 API Key，不伪造 external 成功。
- 多文件 Agent / 工具编排：超出「structured output」范围。
- 把官方文档目录直接当网站结构：已避免；分类按任务成果组织。
