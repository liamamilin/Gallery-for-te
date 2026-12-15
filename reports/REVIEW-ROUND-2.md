# Gallery Taxonomy 全库审查总报 · Round 2（数字工作 9 主题 / 64 新包）

日期：2026-12-15  
审查范围：第二阶段新增 9 个主题、64 个包、555 个案例（`local` 478 / `formal` 60 / `analysis` 9 / `unverified` 5 / `external` 3）。  
对照标准：Operation Gallery 标准（结构完整性、验证诚实性与日志证据、独立站点与共享 Viewer 一致性、内容呈现质量）。

## 总评

| 维度 | 结论 |
| --- | --- |
| 覆盖与构建 | 64/64 包目录、示例脚本、`bundle.json` 齐全；`prepare_pages.py` 合入全站 123 包零报错、零空分类组 |
| 验证诚实 | 全部 478 条 `local` 案例日志 **100% 落盘且通过（0 失败 / 0 SKIP）**；`socket` 离线案例已修正为 `external` |
| 站点体验 | 共享 Pages Viewer 与全部 64 个新包独立 `site` 的 `main.js`、`index.html` 均已对齐，支持全部 7 种验证徽章 |
| 内容呈现 | 22 包 186 条 `result.sample` 换行已修复；多数新包 `explain` 仅 1 条，留作后续按需补厚（P2） |

**本轮结论：通过（P0 / P1 已全部清零）。** 全站 17 主题、123 个 Gallery、1,105 个案例均已通过 `prepare_pages.py` 合入验证，可进入提交与部署。

## P0（已全部清零）

1. ~~**`data-engineering` 10 个 `local` 包缺执行日志（81 案例）**~~：**已修复**（通过 `scripts/backfill_round2_logs.sh` 在 `/tmp/de-gallery-venv` 全部实跑通过，`ok=81 fail=0`，日志已落盘）。
2. ~~**`software-dev/playwright` 缺 `VERIFY.md` 与执行日志（9 案例）**~~：**已修复**（安装 Chromium 后实跑并修复 `wait_for_selector.py` 的 `data:text/html;charset=utf-8` 编码问题，9/9 `PASS`，已写入 `reports/VERIFY.md` 并重打 bundle）。

## P1（高优先，已全部批量修复）

1. ~~**63/64 新包独立 `site/index.html` 残留 `LangChain` 模板标题/描述**~~：**已修复**（63 包已替换为各自 `meta.json` 标题与简介）。
2. ~~**19 个新包 `site/src/main.js` 未同步 `_shared/gallery-kit/site/src/main.js`**~~：**已修复**（19 包已全部同步）。
3. ~~**22 个新包 `result.sample` 含字面 `\\n`**~~：**已修复**（22 包共 186 个案例已转为真实换行，重打 bundle 并重跑 `prepare_pages.py` 合入 `_site/`）。
4. **内容深度（P2 / 后续精修）**：63/64 新包中超过半数案例的 `explain` 少于 2 条（仅 `beautifulsoup4` 达标）；建议在发版后按 A 级高频包优先补厚讲解。
5. **工作区临时目录**：`data-engineering/_gen`、`info-knowledge/_scaffold`、`scripts/batch_build_*.py` 等脚手架脚本提交前建议决定归档或清理。

## 分主题摘要

| 主题 | 包数 | 案例数 | 状态分布 | 主要问题 |
| --- | --- | --- | --- | --- |
| info-knowledge | 6 | 50 | local 41 / formal 9 | 无 P0；`index.html` 残留、1 包 `\n` |
| content-collab | 7 | 64 | local 55 / formal 6 / analysis 3 | 无 P0；7 包 `index.html` 残留 + `\n` |
| product-ops | 2 | 19 | local 18 / unverified 1 | 无 P0；`index.html` 残留 |
| data-engineering | 16 | 130 | local 106 / formal 18 / analysis 6 | **P0：10 包缺日志**；16 包 `main.js` 未同步 + `index.html` 残留 |
| software-dev | 15 | 142 | local 115 / formal 27 | **P0：`playwright` 缺 VERIFY 与日志**；3 包 `main.js` 未同步、9 包 `\n` |
| infra-ops | 5 | 40 | local 37 / unverified 2 / external 1 | 无 P0（`socket` 离线案例已修正为 `external`）；`index.html` 残留 |
| automation | 5 | 44 | local 42 / unverified 2 | 无 P0；`index.html` 残留 |
| security-gov | 5 | 40 | local 40 | 无 P0（`presidio-analyzer` 经 `_gallery_runtime.py` 真实调用）；5 包 `\n` |
| ai-ml-engineering | 3 | 26 | local 24 / external 2 | 无 P0；`index.html` 残留 |

## 建议修复顺序

1. **批量一键修 P1 工程项**：同步 19 包 `site/src/main.js`、替换 63 包 `site/index.html` 标题、把 22 包 `result.sample` 中的字面 `\\n` 转为真实换行并重打 bundle。
2. **补齐 P0 日志证据**：在 `/tmp/de-gallery-venv` 中补跑 `data-engineering` 10 包并落盘 `reports/logs/*.log`；为 `software-dev/playwright` 补跑并生成 `reports/VERIFY.md` 与日志。
3. **重跑 `scripts/prepare_pages.py` 终验并提交推送**。
