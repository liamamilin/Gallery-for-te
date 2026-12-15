# VERIFY：librosa Gallery

## 环境

- 日期：2026-12-15
- Python：3.10.13
- venv：`/tmp/gallery-batch-venvs/librosa`
- 依赖：见 `requirements.txt`
- 批量：`python scripts/verify_examples.py → **8/8 passed**`
- 状态汇总：local=8, external=0

- 说明：本机 pyenv 缺 `_lzma`，示例通过 `examples/_gallery_runtime.py` shim 后 CPU 特征实跑通过。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| librosa-import-probe | local | 0 |
| load-synthetic-wav | local | 0 |
| mfcc-features | local | 0 |
| resample-and-frames-to-time | local | 0 |
| rms-energy | local | 0 |
| stft-magnitude | local | 0 |
| tempo-beat | local | 0 |
| time-stretch-effect | local | 0 |

## librosa-import-probe

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/librosa_import_probe.py`
- 退出码：0
- 完整输出：`reports/logs/librosa_import_probe.log`

```text
librosa=0.11.0
PASS
```
## load-synthetic-wav

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/load_synthetic_wav.py`
- 退出码：0
- 完整输出：`reports/logs/load_synthetic_wav.log`

```text
sr=22050 samples=11025
PASS
```
## mfcc-features

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/mfcc_features.py`
- 退出码：0
- 完整输出：`reports/logs/mfcc_features.log`

```text
mfcc_shape=[13, 44]
PASS
```
## resample-and-frames-to-time

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/resample_and_frames_to_time.py`
- 退出码：0
- 完整输出：`reports/logs/resample_and_frames_to_time.log`

```text
resample_out=16000 times=[0.0, 0.23219954648526078]
PASS
```
## rms-energy

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/rms_energy.py`
- 退出码：0
- 完整输出：`reports/logs/rms_energy.log`

```text
rms_shape=[1, 44] mean=0.347
PASS
```
## stft-magnitude

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/stft_magnitude.py`
- 退出码：0
- 完整输出：`reports/logs/stft_magnitude.log`

```text
stft_shape=[513, 44]
PASS
```
## tempo-beat

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/tempo_beat.py`
- 退出码：0
- 完整输出：`reports/logs/tempo_beat.log`

```text
tempo_bpm=117.5
PASS
```
## time-stretch-effect

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/librosa/bin/python examples/time_stretch_effect.py`
- 退出码：0
- 完整输出：`reports/logs/time_stretch_effect.log`

```text
in=22050 out=14700
PASS
```

