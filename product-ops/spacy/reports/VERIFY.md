# VERIFY：spacy

## 环境

- 日期：2026-12-15
- 模式：formal（HEAVY）
- venv：`/tmp/gallery-batch-venvs/spacy`（spacy 3.8.21）
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| spacy-import-probe | local | OK |
| blank-language-factory | local | OK |
| token-attrs-blank-doc | local | OK |
| matcher-api-structure | local | OK |
| entity-ruler-patterns | local | OK |
| pipeline-component-names | local | OK（blank pipe 检查） |
| custom-component-register | local | OK |
| displacy-html-blank | local | OK |
| load-pretrained-model-note | unverified | SKIP：未安装 en_core_web_sm（exit 0，未伪造成功） |

## 构建

```text
python3 scripts/build_content.py
# wrote site/public/content/bundle.json (9 cases, local=8)
```
