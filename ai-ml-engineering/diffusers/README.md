# Diffusers Gallery

**formal**：import / Pipeline·Scheduler·UNet·VAE 结构为主。`from_pretrained` 未设 `DIFFUSERS_MODEL` 时 `SKIP_EXTERNAL`，不伪造成功。共 **8** 例（local 7 / external 1）。

```bash
cd Gallery_Taxonomy/ai-ml-engineering/diffusers
/tmp/gallery-batch-venvs/diffusers/bin/pip install -r requirements.txt
/tmp/gallery-batch-venvs/diffusers/bin/python scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4562
```
