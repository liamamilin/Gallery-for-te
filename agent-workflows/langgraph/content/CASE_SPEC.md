# 统一案例规范（LangGraph Gallery）

主 Agent 定稿；所有 `content/cases/*.json` 与 `examples/` 必须遵守。格式对齐 langchain gallery CASE_SPEC，并面向 LangGraph 1.x。

## 文件布局

```text
content/
  taxonomy.json          # 一级 domain + 二级 group
  versions.json          # 锁定包版本口径
  refs.json              # 官方来源目录（案例 refs[] 引用键）
  cases/<id>.json        # 案例元数据
examples/<id_with_underscores>.py   # 完整可运行代码（单文件优先）
fixtures/                # 共享样例数据（可被案例引用，但案例须自包含说明）
```

## cases/<id>.json 必填字段

| 字段 | 说明 |
|---|---|
| `id` | kebab-case，与文件名一致 |
| `domain` / `group` | 对应 taxonomy |
| `level` | `basic` \| `standard` \| `advanced` |
| `title` | 最终能实现什么（动词开头、结果明确、中文） |
| `goal` | 使用场景 / 解决什么问题 |
| `result.summary` / `result.sample` | 运行后得到什么 |
| `setup.python` / `setup.install[]` / `setup.env[]` / `setup.files[]` | 环境与安装 |
| `packages[]` | 依赖包名 |
| `run` | 运行命令（如 `python examples/foo.py`） |
| `input` | 测试输入说明 |
| `explain[]` | `{target, text}` 关键实现说明 |
| `modify[]` | `{change, how}` 如何改成自己的 |
| `limits` | 边界与限制 |
| `refs[]` | refs.json 键 |
| `tags[]` | 搜索标签 |
| `kind` | 如「官方能力」「组合模式」 |
| `verification` | `{status, note}` |
| `related[]` | 相关案例 id |

`verification.status`：`local` | `external` | `mock` | `partial` | `unverified`

## 完整性硬规则

1. 单案例可独立运行：自带状态定义、图编译、入口与打印结果。
2. 禁止「先去别的案例复制节点」式隐性依赖。
3. Mock / 规则决策不得冒充真实 LLM 端到端结果；`verification` 必须诚实。
4. 网页展示代码必须与 `examples/` 同源（`scripts/build_content.py` 读取 examples，禁止双份手写）。
5. 保留准确英文 API 名（`StateGraph`、`interrupt`、`ToolNode` 等）；说明文字用中文。
