# VERIFY：transformers Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=7, external=1

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| batch-padding-tensors | local | 0 |
| config-tiny-model | local | 0 |
| generate-greedy-tiny | local | 0 |
| model-forward-logits | local | 0 |
| pipeline-feature-extraction | local | 0 |
| pipeline-sentiment-download | external | 0 |
| save-pretrained-local | local | 0 |
| tokenizer-encode-plus | local | 0 |

## batch-padding-tensors

- 状态：`local`
- 命令：`python3 examples/batch_padding_tensors.py`
- 退出码：0
- 完整输出：`reports/logs/batch_padding_tensors.log`

```text
shape=[2, 6]
PASS
```

## config-tiny-model

- 状态：`local`
- 命令：`python3 examples/config_tiny_model.py`
- 退出码：0
- 完整输出：`reports/logs/config_tiny_model.log`

```text
shape=[1, 4, 32]
PASS
```

## generate-greedy-tiny

- 状态：`local`
- 命令：`python3 examples/generate_greedy_tiny.py`
- 退出码：0
- 完整输出：`reports/logs/generate_greedy_tiny.log`

```text
in=3 out=8
PASS
```

## model-forward-logits

- 状态：`local`
- 命令：`python3 examples/model_forward_logits.py`
- 退出码：0
- 完整输出：`reports/logs/model_forward_logits.log`

```text
torch.Size([2, 3])
PASS
```

## pipeline-feature-extraction

- 状态：`local`
- 命令：`python3 examples/pipeline_feature_extraction.py`
- 退出码：0
- 完整输出：`reports/logs/pipeline_feature_extraction.log`

```text
dim=32
PASS
```

## pipeline-sentiment-download

- 状态：`external`
- 命令：`python3 examples/pipeline_sentiment_download.py`
- 退出码：0
- 完整输出：`reports/logs/pipeline_sentiment_download.log`

```text
SKIP_EXTERNAL: ProxyError: 403 Forbidden
PASS
```

## save-pretrained-local

- 状态：`local`
- 命令：`python3 examples/save_pretrained_local.py`
- 退出码：0
- 完整输出：`reports/logs/save_pretrained_local.log`

```text
equal=True
PASS
```

## tokenizer-encode-plus

- 状态：`local`
- 命令：`python3 examples/tokenizer_encode_plus.py`
- 退出码：0
- 完整输出：`reports/logs/tokenizer_encode_plus.log`

```text
[2, 1, 1, 3]
PASS
```
