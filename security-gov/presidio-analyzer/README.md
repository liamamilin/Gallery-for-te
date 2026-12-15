# presidio-analyzer Gallery

`presidio-analyzer` 操作案例库（**8**）：EMAIL/PHONE/PERSON、Registry、deny_list、阈值与 Pattern。

```bash
cd Gallery_Taxonomy/security-gov/presidio-analyzer
source /tmp/gallery-batch-venvs/presidio-analyzer/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python3 examples/analyze_email_phone.py
python3 scripts/build_content.py
npm run dev   # :4561
```

依赖 spaCy 模型 `en_core_web_sm`。

> 案例通过 `NlpEngineProvider` 固定使用 `en_core_web_sm`，避免默认下载 lg。
