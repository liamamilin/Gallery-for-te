# hypothesis Gallery

`hypothesis` 属性测试案例库（**10**）：@given、assume、settings、composite、find、轻量 stateful。

```bash
cd Gallery_Taxonomy/software-dev/hypothesis
pip install -r requirements.txt
python3 examples/given_integers.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4545
```

说明：案例用 Hypothesis 装饰器直接调用或 `find` API，不依赖完整 pytest 插件。
