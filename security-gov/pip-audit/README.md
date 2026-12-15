# pip-audit Gallery

`pip-audit` 操作案例库（**8**）：requirements 审计、JSON、忽略漏洞、退出码与 API。

```bash
cd Gallery_Taxonomy/security-gov/pip-audit
source /tmp/gallery-batch-venvs/pip-audit/bin/activate
pip install -r requirements.txt
python3 examples/audit_requirements_fixture.py
python3 scripts/build_content.py
npm run dev   # :4557
```

多数案例需外网访问漏洞库。
