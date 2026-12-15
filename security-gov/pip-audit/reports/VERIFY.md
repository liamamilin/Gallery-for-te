# VERIFY：pip-audit Gallery

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 解释器：`/tmp/gallery-batch-venvs/pip-audit/bin/python`
- 模式：local_preferred

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| audit-local-path | local | 0 |
| audit-requirements-fixture | local | 0 |
| desc-on-report | local | 0 |
| exit-code-clean | local | 0 |
| exit-code-with-vulns | local | 0 |
| format-json-report | local | 0 |
| ignore-vuln-id | local | 0 |
| python-api-auditor | local | 0 |

**结果：8/8 PASS**；build_content：OK

## 构建

```text
wrote /Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/security-gov/pip-audit/site/public/content/bundle.json (8 cases, local=8)
```

各案例完整输出见 `reports/logs/*.log`。
