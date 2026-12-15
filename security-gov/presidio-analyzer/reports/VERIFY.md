# VERIFY：presidio-analyzer Gallery

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 解释器：`/tmp/gallery-batch-venvs/presidio-analyzer/bin/python`
- 模式：local_preferred
- NLP：`en_core_web_sm`（经 NlpEngineProvider 固定，避免默认 lg）

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| analyze-email-phone | local | 0 |
| analyze-person | local | 0 |
| batch-analyze-texts | local | 0 |
| deny-list-custom | local | 0 |
| entity-span-fields | local | 0 |
| pattern-recognizer-custom | local | 0 |
| registry-list-recognizers | local | 0 |
| score-threshold-filter | local | 0 |

**结果：8/8 PASS**；build_content：OK

## 构建

```text
wrote /Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/security-gov/presidio-analyzer/site/public/content/bundle.json (8 cases, local=8)
```

各案例完整输出见 `reports/logs/*.log`。
