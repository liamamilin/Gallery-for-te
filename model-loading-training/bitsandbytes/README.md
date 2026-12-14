# BitsAndBytes Gallery

**诚实验证**：多数量化路径需 **CUDA**。本机无 GPU 时案例代码完整，运行会 `SKIP_EXTERNAL`，VERIFY 标 `external`。共 **8** 例。

```bash
cd Gallery_Taxonomy/model-loading-training/bitsandbytes
pip install -r requirements.txt   # Linux+CUDA 环境才有完整能力
python3 scripts/verify_examples.py
npm run dev   # :4359
```
