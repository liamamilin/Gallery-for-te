# 统一案例规范（DSPy Gallery）

主 Agent 定稿；建设阶段必须遵守。字段对齐 langchain `CASE_SPEC.md` V2。

## 文件布局

```text
content/
  taxonomy.json
  versions.json
  refs.json
  verification.json          # 可选汇总
  cases/<id>.json
  CASE_SPEC.md
  LOCAL_MODEL.md
examples/<id_with_underscores>.py
examples/_gallery_runtime.py   # 共享 LM 配置（案例显式 import）
fixtures/
research/VERIFY.md
reports/DELIVERY.md
```

## cases/<id>.json 必填字段

| 字段 | 说明 |
|---|---|
| `id` | kebab-case，与文件名一致 |
| `domain` / `group` | 对应 taxonomy |
| `level` | `basic` \| `standard` \| `advanced` |
| `title` | 最终能实现什么（动词开头、结果明确） |
| `goal` | 使用场景 / 解决什么问题 |
| `result.summary` / `result.sample` | 运行后得到什么 |
| `setup.python` / `setup.install[]` / `setup.env[]` / `setup.files[]` | 环境与安装 |
| `packages[]` | 依赖包名 |
| `run` | 运行命令 |
| `input` | 测试输入说明 |
| `explain[]` | `{target, text}` |
| `modify[]` | `{change, how}` |
| `limits` | 边界与限制 |
| `refs[]` | refs.json 键 |
| `tags[]` | 搜索标签 |
| `kind` | 如「官方能力」「组合模式」 |
| `verification` | `{status, note, evidence?}` |
| `related[]` | 相关案例 id |

`verification.status`：`local` | `external` | `mock` | `partial` | `unverified`

## 完整性硬规则

1. 单案例可独立运行：自带 Signature/Module、模型初始化、入口与打印结果。
2. 共享 `_gallery_runtime.py` 必须在 `setup.files` 声明；禁止隐性依赖其他案例。
3. Mock 结果不得冒充真实模型端到端结果。
4. 网页展示代码由 `build_content.py` 从 `examples/` 读取，禁止双份手写。
5. DSPy 3.5：`Assert`/`Suggest` 已移除，约束类案例使用 `Refine` / `BestOfN`。
