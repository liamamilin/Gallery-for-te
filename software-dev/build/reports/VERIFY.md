# VERIFY：build Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：build/setuptools/wheel（requirements.txt）
- 网络：案例不访问外网（build 隔离构建可能使用本地已缓存 wheel）
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| cli-build-both | local | 0 |
| cli-build-sdist | local | 0 |
| cli-build-wheel | local | 0 |
| get-requires-for-build | local | 0 |
| inspect-dist-artifacts | local | 0 |
| no-isolation-wheel | local | 0 |
| project-builder-sdist | local | 0 |
| project-builder-wheel | local | 0 |
| read-wheel-metadata | local | 0 |

## cli-build-both

- 状态：`local`
- 命令：`python3 examples/cli_build_both.py`
- 退出码：0
- 完整输出：`reports/logs/cli_build_both.log`

```text
both ok
PASS
```

## cli-build-sdist

- 状态：`local`
- 命令：`python3 examples/cli_build_sdist.py`
- 退出码：0
- 完整输出：`reports/logs/cli_build_sdist.log`

```text
sdist tiny_pkg-0.1.0.tar.gz
sdist ok
PASS
```

## cli-build-wheel

- 状态：`local`
- 命令：`python3 examples/cli_build_wheel.py`
- 退出码：0
- 完整输出：`reports/logs/cli_build_wheel.log`

```text
wheel tiny_pkg-0.1.0-py3-none-any.whl
wheel ok
PASS
```

## get-requires-for-build

- 状态：`local`
- 命令：`python3 examples/get_requires_for_build.py`
- 退出码：0
- 完整输出：`reports/logs/get_requires_for_build.log`

```text
writing top-level names to src/tiny_pkg.egg-info/top_level.txt
reading manifest file 'src/tiny_pkg.egg-info/SOURCES.txt'
writing manifest file 'src/tiny_pkg.egg-info/SOURCES.txt'
build_system_requires ['setuptools>=61', 'wheel']
wheel_requires []
sdist_requires []
requires ok
PASS
```

## inspect-dist-artifacts

- 状态：`local`
- 命令：`python3 examples/inspect_dist_artifacts.py`
- 退出码：0
- 完整输出：`reports/logs/inspect_dist_artifacts.log`

```text
files ['tiny_pkg-0.1.0.tar.gz', 'tiny_pkg-0.1.0-py3-none-any.whl']
artifacts ok
PASS
```

## no-isolation-wheel

- 状态：`local`
- 命令：`python3 examples/no_isolation_wheel.py`
- 退出码：0
- 完整输出：`reports/logs/no_isolation_wheel.log`

```text
no-isolation ok
PASS
```

## project-builder-sdist

- 状态：`local`
- 命令：`python3 examples/project_builder_sdist.py`
- 退出码：0
- 完整输出：`reports/logs/project_builder_sdist.log`

```text
copying src/tiny_pkg.egg-info/dependency_links.txt -> tiny_pkg-0.1.0/src/tiny_pkg.egg-info
copying src/tiny_pkg.egg-info/top_level.txt -> tiny_pkg-0.1.0/src/tiny_pkg.egg-info
Writing tiny_pkg-0.1.0/setup.cfg
Creating tar archive
removing 'tiny_pkg-0.1.0' (and everything under it)
api sdist tiny_pkg-0.1.0.tar.gz
api sdist ok
PASS
```

## project-builder-wheel

- 状态：`local`
- 命令：`python3 examples/project_builder_wheel.py`
- 退出码：0
- 完整输出：`reports/logs/project_builder_wheel.log`

```text
adding 'tiny_pkg-0.1.0.dist-info/METADATA'
adding 'tiny_pkg-0.1.0.dist-info/WHEEL'
adding 'tiny_pkg-0.1.0.dist-info/top_level.txt'
adding 'tiny_pkg-0.1.0.dist-info/RECORD'
removing build/bdist.macosx-15.5-arm64/wheel
api wheel tiny_pkg-0.1.0-py3-none-any.whl
api wheel ok
PASS
```

## read-wheel-metadata

- 状态：`local`
- 命令：`python3 examples/read_wheel_metadata.py`
- 退出码：0
- 完整输出：`reports/logs/read_wheel_metadata.log`

```text
Name tiny-pkg
Version 0.1.0
meta ok
PASS
```
