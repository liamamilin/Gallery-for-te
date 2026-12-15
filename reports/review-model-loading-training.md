# 独立质量审查：model-loading-training

- **审查角色**：未参与建设的独立质量审查 Agent  
- **根目录**：`Gallery_Taxonomy/model-loading-training/`  
- **包范围**：accelerate, bitsandbytes, datasets, peft, safetensors, tokenizers, torch, transformers, trl  
- **审查日期**：2026-12-15  
- **对照标准**：Operation Gallery SPEC（结构、完整案例、真实验证、中文内容+英文 API、覆盖与可复用）

---

## 总评

九包**目录结构齐全**（README、`content/{taxonomy,cases,meta,refs,versions}`、`examples`、`reports/VERIFY`、`site/public/content/bundle.json`），案例数均 **≥8**，case id 与 example 文件名 **`-`→`_` 一一对应**，bundle 已嵌入源码。多数包（torch / datasets / safetensors / tokenizers / peft / accelerate）本地验证与日志一致，**未发现把 SKIP 伪造成 local 的大规模造假**。

主要短板集中在三点：

1. **站点 hero 未使用 `meta.description`**：`build_content.py` 只写入 `title`，首页 hero 文案为全站通用套话，包用途说明停在 meta 文件、不进用户可见 hero。  
2. **bitsandbytes 包保真度弱**：`requirements.txt` 注释掉 `bitsandbytes`；两个 `local` 案例完全不 import 该包；真正量化路径多为 `SKIP_EXTERNAL`；另有两例配置案例实跑成功却标 `external`。  
3. **trl 验证记录内部不一致**：`data-collator-completion` 的 case / 汇总表为 `external`，VERIFY 详情节却写 `local`，且 `result.sample` 与日志不符。

主题整体：**可用作基础入口浏览与 CPU 侧演示，但 bitsandbytes / 部分宣传口径 / 站点 hero 需优先修补后才能视为达标交付。**

---

## 逐包表

| 包 | 状态 | 案例数 | local/external | 严重问题 | 中等问题 |
|---|---|---:|---|---|---|
| accelerate | 基本通过 | 8 | 8/0 | 无 | 描述承诺多卡/混合精度/分布式，案例仅单进程 CPU；全 basic |
| bitsandbytes | **不通过/薄弱** | 8 | 2/6 | 见下 | 见下 |
| datasets | 通过 | 9 | 9/0 | 无 | 重复 lzma shim；缺 Hub/`load_from_disk` 等常见入口（可接受为范围取舍） |
| peft | 通过 | 8 | 8/0 | 无 | 仅 LoRA，无 Prompt/IA3；`result.sample` 与日志偶发不一致 |
| safetensors | 通过 | 8 | 8/0 | 无 | 覆盖偏基础 IO，可接受 |
| tokenizers | 通过 | 8 | 8/0 | 无 | `result.sample` 多为占位句，与日志不完全一致 |
| torch | 通过 | 9 | 9/0 | 无 | 无 CUDA 专例（有 device 选择）；全 basic |
| transformers | 基本通过 | 8 | 7/1 | 无 | meta 写「多模态」无对应案例；Hub pipeline 为 external（诚实） |
| trl | **有条件通过** | 8 | 7/1 | VERIFY 详情与 case 状态冲突 | GRPO/DPOTrainer 缺口；collator sample 失真；lzma shim |

### bitsandbytes（展开）

**严重**

- 目标包在 `requirements.txt` 中被注释（`# bitsandbytes>=0.43`），按文档安装**不能保证**装上研究对象本身；`bnb-import-probe` 日志为 `ModuleNotFoundError`。  
- 两个 `local` 案例（`cuda-availability-check`、`cpu-fp32-fallback-note`）仅用 `torch`/`nn.Linear`，**不触及 bitsandbytes API**，却计入该包「本地已跑通」。  
- 实质 8bit/4bit 加载与 `Linear8bitLt` 均为 `SKIP_EXTERNAL`（无 CUDA / 未装包）——保留完整代码本身符合 SPEC 8.3，但与「bitsandbytes Gallery」名义相比，**可复用的已验证核心过少**。

**中等**

- `bitsandbytes-config-4bit` / `8bit` 通过 `transformers.BitsAndBytesConfig` **实跑成功且无 SKIP**，却标 `external`（过度保守 / 状态错标）。  
- 站点徽章文案「需 API」用于 CUDA 跳过场景易误导。

### trl（展开）

**严重**

- `data-collator-completion`：case JSON 与 VERIFY 汇总表为 `external`（与日志 `SKIP_EXTERNAL: cannot import name 'DataCollatorForCompletionOnlyLM'` 一致），但 VERIFY **详情节写状态 `local`** → 验证记录不自洽。

**中等**

- 同案 `result.sample` 为 `ok\nPASS`，与 SKIP 日志不符。  
- meta 提及 GRPO，无案例；DPO 仅有 `DPOConfig` 字段，无 `DPOTrainer` 最小步进。  
- 多例嵌入相同 `_ensure_lzma_shim` 环境补丁，可运行但降低「干净独立」观感。

---

## 跨包共性问题

1. **Hero / 包用途展示断裂（语言与产品面）**  
   - `content/meta.json` 的 `description` 均为针对包用途的中文说明（质量合格）。  
   - `scripts/build_content.py` **未把 description 写入 bundle**；`site/src/main.js` hero 固定为：  
     「按你要完成的事情组织完整案例：看结果、配环境、复制代码、用本机模型跑通、改成自己的应用。」  
   - 结果：用户打开任一包站点，**看不到包级用途介绍**，只见通用套话。属跨包系统性中等问题（相对审查项 4 接近严重）。

2. **验证诚实性总体尚可，局部瑕疵**  
   - 未发现「日志 SKIP 却 case=`local`」的伪造模式（除 trl VERIFY 详情笔误）。  
   - 多包 `result.sample` 使用概括句（如 `loss_start>loss_end`），与真实日志不完全一致——展示层中等问题，一般不构成伪造 local。  
   - `external` + `SKIP_EXTERNAL` + 退出码 0 + VERIFY 记录：对 CUDA/Hub 限制大体诚实；但 VERIFY「N/N passed」易被误解为「端到端能力已实测」。

3. **案例层级与覆盖深度**  
   - 九包案例几乎全是 `level: basic`，无 standard/advanced。  
   - 对主题承诺的「加载与训练」：torch/datasets/peft/tokenizers/safetensors 基础入口充分；accelerate 缺混合精度/多进程；transformers 缺 Trainer/多模态；trl 缺真实偏好优化步进；bitsandbytes 缺可验证量化核心。

4. **技术抽查（1–2 例/代表）**  
   - `torch/tiny_train_loop_cpu.py`：MSE 拟合 y=2x，断言损失下降——合理。  
   - `peft/lora_config_attach.py`：微型 Bert + LoRA forward——合理。  
   - `transformers/generate_greedy_tiny.py`：随机小 GPT2 greedy generate——合理（有 tokenizer id 告警属边角）。  
   - `accelerate/grad_accumulation.py`：`Accelerator(gradient_accumulation_steps=2)` + `accumulate`——合理。  
   - `safetensors/save_load_torch.py`：save/load roundtrip——合理。  
   - `bitsandbytes` 配置例依赖 transformers 配置类而非 bnb 本体——合理作配置演示，但归属与 verification 标签需澄清。  
   - `trl/sft_trainer_tiny.py`：极小 vocab + 1 step SFT——能跑通；`train_loss: 0` 与极短序列有关，作「跑通 Trainer」可接受，作「学会」证据弱。

5. **结构与可运行性**  
   - 结构检查九包全绿；examples 可独立 `python examples/...`（依赖本机已装对应库）。  
   - case↔example 映射无缺失；bundle `cases` 数与文件数一致。

---

## 建议修复优先级

### P0（先修，影响可信度 / 包名义）

1. **trl**：统一 `data-collator-completion` 的 VERIFY 详情状态为 `external`；同步修正 `result.sample` 为真实 SKIP 摘要。  
2. **bitsandbytes**：  
   - 明确安装矩阵（macOS/无 CUDA → 文档声明无法端到端；Linux+CUDA → 取消注释并实装验证）；  
   - 将「不调用 bnb 的 torch 探针」降级说明或移出主线，避免虚增 local；  
   - 把已实跑的 `BitsAndBytesConfig` 案例改为 `local`（或注明「via transformers，无需 bnb 运行时」）。  
3. **站点 hero**：`build_content.py` 写入 `meta.description`；`renderHome` 使用包级 description，替换通用套话。

### P1（覆盖与口径）

4. 收紧 meta 宣传：accelerate 去掉未覆盖的多卡/混合精度措辞或补案例；transformers 去掉「多模态」或补一例；trl 对 GRPO 同理。  
5. 统一 `result.sample` 与 VERIFY 日志首行（或标明「示意」）。  
6. bitsandbytes / CUDA external 的站点徽章改为「需 GPU/外部条件」类文案，避免「需 API」误导。

### P2（增强，非阻断）

7. 每包补 1–2 个 standard 级案例（如 accelerate `autocast`/多进程笔记、transformers `Trainer` 微步、trl `DPOTrainer` 微步）。  
8. 抽取公共 `_ensure_lzma_shim` / gallery runtime，减少案例噪音。  
9. 在 VERIFY 汇总中区分 `passed_run` vs `passed_with_skip`，避免「8/8 passed」被误读。

---

## 附录：结构核对摘要

| 检查项 | 九包结果 |
|---|---|
| README.md | 全有 |
| content/taxonomy, meta, refs, versions | 全有 |
| content/cases ≥8 | 全有（8 或 9） |
| examples 与 case id 对应 | 全匹配 |
| reports/VERIFY.md + logs | 全有，日志齐全 |
| site/public/content/bundle.json | 全有且含 code |
| 伪造 local（SKIP→local） | 未发现系统性伪造；trl VERIFY 详情笔误 1 处 |
| meta.description 包用途 | 文件层合格；站点 hero 未展示 |

---

*本报告仅审查、不修改业务代码（除本报告文件本身）。*
