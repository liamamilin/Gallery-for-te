# VERIFY：pytesseract Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=0, formal=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| custom-config-params | formal | 0 |
| detect-tesseract-binary | formal | 0 |
| get-languages-api | formal | 0 |
| image-to-boxes-api | formal | 0 |
| image-to-data-output-keys | formal | 0 |
| image-to-osd-api | formal | 0 |
| image-to-string-signature | formal | 0 |
| import-api-surface | formal | 0 |
| override-tesseract-cmd | formal | 0 |

## custom-config-params

- 状态：`formal`
- 命令：`python3 examples/custom_config_params.py`
- 退出码：0
- 完整输出：`reports/logs/custom_config_params.log`

```text
config=--oem 3 --psm 6
psm_meanings={3: '全自动分页（默认）', 6: '假定单一均匀文字块', 7: '将图像视为单行文本', 11: '稀疏文本'}
oem_meanings={0: 'Legacy', 1: 'LSTM', 2: 'Legacy+LSTM', 3: '默认'}
PASS
```

## detect-tesseract-binary

- 状态：`formal`
- 命令：`python3 examples/detect_tesseract_binary.py`
- 退出码：0
- 完整输出：`reports/logs/detect_tesseract_binary.log`

```text
status=missing
error_type=TesseractNotFoundError
PASS
```

## get-languages-api

- 状态：`formal`
- 命令：`python3 examples/get_languages_api.py`
- 退出码：0
- 完整输出：`reports/logs/get_languages_api.log`

```text
callable=True
params=['config']
status=no_binary
PASS
```

## image-to-boxes-api

- 状态：`formal`
- 命令：`python3 examples/image_to_boxes_api.py`
- 退出码：0
- 完整输出：`reports/logs/image_to_boxes_api.log`

```text
params=['image', 'lang', 'config', 'nice', 'output_type', 'timeout']
doc_prefix='Returns string containing recognized characters and their box boundaries'
PASS
```

## image-to-data-output-keys

- 状态：`formal`
- 命令：`python3 examples/image_to_data_output_keys.py`
- 退出码：0
- 完整输出：`reports/logs/image_to_data_output_keys.log`

```text
dict_keys=['level', 'page_num', 'block_num', 'par_num', 'line_num', 'word_num', 'left', 'top', 'width', 'height', 'conf', 'text']
output_types=['BYTES', 'DATAFRAME', 'DICT', 'STRING']
PASS
```

## image-to-osd-api

- 状态：`formal`
- 命令：`python3 examples/image_to_osd_api.py`
- 退出码：0
- 完整输出：`reports/logs/image_to_osd_api.log`

```text
api=image_to_osd
params=['image', 'lang', 'config', 'nice', 'output_type', 'timeout']
PASS
```

## image-to-string-signature

- 状态：`formal`
- 命令：`python3 examples/image_to_string_signature.py`
- 退出码：0
- 完整输出：`reports/logs/image_to_string_signature.log`

```text
params=['image', 'lang', 'config', 'nice', 'output_type', 'timeout']
PASS
```

## import-api-surface

- 状态：`formal`
- 命令：`python3 examples/import_api_surface.py`
- 退出码：0
- 完整输出：`reports/logs/import_api_surface.log`

```text
apis=['image_to_string', 'image_to_data', 'image_to_boxes', 'image_to_osd', 'image_to_pdf_or_hocr', 'get_languages']
has_binary=False
PASS
```

## override-tesseract-cmd

- 状态：`formal`
- 命令：`python3 examples/override_tesseract_cmd.py`
- 退出码：0
- 完整输出：`reports/logs/override_tesseract_cmd.log`

```text
overridden=True
restored=True
PASS
```
