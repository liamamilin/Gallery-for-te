# TASKS：用户想用 pytest 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

SCOPE：pytest 核心测试能力 + pytest-asyncio；面向 LLM 应用测试（假客户端、prompt 表、日志与相似度断言）。案例驱动在临时目录写测试并实跑 pytest，不依赖外网与真实模型 API。

## 写出并跑通第一个测试
- ✅ 断言 + 收集 + 退出码 → `basic-first-test`

## 用 fixture 共享准备与清理
- ✅ 共享 FakeLLM setup → `fixture-share-setup`
- ✅ yield teardown 关会话 → `fixture-yield-teardown`
- ✅ 工厂 fixture 多客户端 → `fixture-factory-client`
- ⬜ fixture 参数化（`params=` / `request.param`）独立案例
- ⬜ autouse fixture 独立入口

## 参数化与标记
- ✅ 多 prompt 一张表 → `parametrize-llm-prompts`
- ✅ skip / xfail / 自定义 mark + `-m` → `marks-skip-xfail-custom`
- ✅ 可读 ids → `parametrize-with-ids`
- ⬜ `pytest.param` marks 组合的独立教程

## 临时文件、环境与依赖替换
- ✅ tmp_path 黄金 JSON → `tmp-path-golden-json`
- ✅ monkeypatch env + 客户端 → `monkeypatch-env-client`
- ⬜ `recwarn` / `capsys` 独立案例

## 浮点近似与日志捕获
- ✅ approx 相似度 → `approx-embedding-score`
- ✅ caplog 捕获 logger → `caplog-capture-logger`

## 异步 LLM 调用测试
- ✅ pytest-asyncio + AsyncFakeLLM → `asyncio-mock-llm`（mock）
- ⬜ 真实 AsyncOpenAI 外网端到端（需 Key，本轮不做）

## 缺口（本轮不收）
- 插件生态：pytest-cov、pytest-xdist、hypothesis、syrupy 等
- 插件编写（hookimpl）与自定义断言重写
- Django/Flask 专用插件
