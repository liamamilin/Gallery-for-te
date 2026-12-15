# pytesseract Gallery

`pytesseract` 操作案例库。共 **9** 个案例。

当前环境 **未安装 tesseract 二进制**，验证状态均为 `formal`（import/API 分析），不宣称 OCR 本地成功。

```bash
cd Gallery_Taxonomy/info-knowledge/pytesseract
pip install -r requirements.txt
# 可选：brew install tesseract
python3 examples/import_api_surface.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4502
```
