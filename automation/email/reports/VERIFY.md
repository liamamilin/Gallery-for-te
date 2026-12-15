# VERIFY：email

## 环境

- 日期：2026-12-15
- 模式：local_preferred
- venv：`/tmp/gallery-batch-venvs/email`
- 日志：`reports/logs/*.log`
- SMTP：未连接（仅构造/解析）

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| emailmessage-text | local | OK |
| emailmessage-html-alt | local | OK |
| emailmessage-attachment | local | OK |
| header-utf8-encode | local | OK |
| email-policy-smtp | local | OK（policy，非真实 SMTP） |
| mime-multipart-mixed | local | OK |
| as-bytes-size | local | OK |
| message-from-bytes | local | OK |

## 构建

```text
python3 scripts/build_content.py
# wrote .../bundle.json (8 cases, local=8)
```
