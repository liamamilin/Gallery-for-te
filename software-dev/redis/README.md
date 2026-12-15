# redis Gallery

redis-py 操作案例库（**9**），全部 **formal**（需 Redis Server；本馆仅 `py_compile`）。

```bash
cd Gallery_Taxonomy/software-dev/redis
pip install -r requirements.txt
# 实跑还需 redis-server；本地可用 fakeredis 对照，但不改本馆目标
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4536
```

日期：2026-12-15
