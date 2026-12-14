# VERIFY：tokenizers Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| batch-encode | local | 0 |
| bpe-train-from-iterator | local | 0 |
| encode-decode-ids | local | 0 |
| offset-mapping | local | 0 |
| save-load-tokenizer | local | 0 |
| special-tokens-ids | local | 0 |
| truncate-and-pad | local | 0 |
| vocab-size-get | local | 0 |

## batch-encode

- 状态：`local`
- 命令：`python3 examples/batch_encode.py`
- 退出码：0
- 完整输出：`reports/logs/batch_encode.log`

```text
n=3
PASS
```

## bpe-train-from-iterator

- 状态：`local`
- 命令：`python3 examples/bpe_train_from_iterator.py`
- 退出码：0
- 完整输出：`reports/logs/bpe_train_from_iterator.log`

```text
ids=[50, 54]
PASS
```

## encode-decode-ids

- 状态：`local`
- 命令：`python3 examples/encode_decode_ids.py`
- 退出码：0
- 完整输出：`reports/logs/encode_decode_ids.log`

```text
ids=[14, 15] text='hello world'
PASS
```

## offset-mapping

- 状态：`local`
- 命令：`python3 examples/offset_mapping.py`
- 退出码：0
- 完整输出：`reports/logs/offset_mapping.log`

```text
offsets ok
PASS
```

## save-load-tokenizer

- 状态：`local`
- 命令：`python3 examples/save_load_tokenizer.py`
- 退出码：0
- 完整输出：`reports/logs/save_load_tokenizer.log`

```text
equal=True
PASS
```

## special-tokens-ids

- 状态：`local`
- 命令：`python3 examples/special_tokens_ids.py`
- 退出码：0
- 完整输出：`reports/logs/special_tokens_ids.log`

```text
pad=[PAD]
PASS
```

## truncate-and-pad

- 状态：`local`
- 命令：`python3 examples/truncate_and_pad.py`
- 退出码：0
- 完整输出：`reports/logs/truncate_and_pad.log`

```text
lens=[4, 4]
PASS
```

## vocab-size-get

- 状态：`local`
- 命令：`python3 examples/vocab_size_get.py`
- 退出码：0
- 完整输出：`reports/logs/vocab_size_get.log`

```text
vocab_size=25
PASS
```
