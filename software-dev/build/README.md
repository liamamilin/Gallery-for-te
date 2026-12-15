# build Gallery

PyPA `build` 案例库（**9**）：CLI / ProjectBuilder、sdist/wheel、隔离与元数据检查。

```bash
cd Gallery_Taxonomy/software-dev/build
pip install -r requirements.txt
python3 examples/cli_build_sdist.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4546
```

注意：仓库目录名也是 `build`；示例在 `examples/` 下运行，`import build` 指向已安装的 PyPA 包。
