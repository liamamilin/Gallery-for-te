# VERIFY：diffusers Gallery

## 环境

- 日期：2026-12-15
- Python：3.10.13
- venv：`/tmp/gallery-batch-venvs/diffusers`
- 依赖：见 `requirements.txt`
- 批量：`python scripts/verify_examples.py → **8/8 passed**`
- 状态汇总：local=7, external=1

- 说明：formal；`from_pretrained` 无模型时 SKIP，不伪造成功。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| autoencoderkl-structure | local | 0 |
| ddim-scheduler-config | local | 0 |
| diffusers-import-probe | local | 0 |
| diffusion-pipeline-structure | local | 0 |
| from-pretrained-or-skip | external | 0 |
| stable-diffusion-pipeline-import | local | 0 |
| unet-config-structure | local | 0 |
| vae-image-processor | local | 0 |

## autoencoderkl-structure

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/autoencoderkl_structure.py`
- 退出码：0
- 完整输出：`reports/logs/autoencoderkl_structure.log`

```text
W1215 13:29:26.617000 22732 /private/tmp/gallery-batch-venvs/diffusers/lib/python3.10/site-packages/torch/distributed/elastic/multiprocessing/redirects.py:35] NOTE: Redirects are currently not supported in MacOs.
latent_channels= 4
PASS
```
## ddim-scheduler-config

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/ddim_scheduler_config.py`
- 退出码：0
- 完整输出：`reports/logs/ddim_scheduler_config.log`

```text
config_keys_sample= ['num_train_timesteps', 'beta_start', 'beta_end', 'beta_schedule', 'trained_betas', 'clip_sample', 'set_alpha_to_one', 'steps_offset']
num_train_timesteps= 1000
PASS
```
## diffusers-import-probe

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/diffusers_import_probe.py`
- 退出码：0
- 完整输出：`reports/logs/diffusers_import_probe.log`

```text
diffusers= 0.41.0 torch= 2.14.1
cuda= False
PASS
```
## diffusion-pipeline-structure

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/diffusion_pipeline_structure.py`
- 退出码：0
- 完整输出：`reports/logs/diffusion_pipeline_structure.log`

```text
W1215 13:29:41.195000 23261 /private/tmp/gallery-batch-venvs/diffusers/lib/python3.10/site-packages/torch/distributed/elastic/multiprocessing/redirects.py:35] NOTE: Redirects are currently not supported in MacOs.
has_from_pretrained= True
PASS
```
## from-pretrained-or-skip

- 状态：`external`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/from_pretrained_or_skip.py`
- 退出码：0
- 完整输出：`reports/logs/from_pretrained_or_skip.log`

```text
SKIP_EXTERNAL: set DIFFUSERS_MODEL to a local or hub id to run inference
PASS
```
## stable-diffusion-pipeline-import

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/stable_diffusion_pipeline_import.py`
- 退出码：0
- 完整输出：`reports/logs/stable_diffusion_pipeline_import.log`

```text
W1215 13:29:44.881000 23438 /private/tmp/gallery-batch-venvs/diffusers/lib/python3.10/site-packages/torch/distributed/elastic/multiprocessing/redirects.py:35] NOTE: Redirects are currently not supported in MacOs.
[transformers] `CLIPImageProcessor` requires torchvision (not installed); falling back to `CLIPImageProcessorPil` for backward compatibility. Install torchvision to use the default backend, or import `CLIPImageProcessorPil` directly to silence this warning.
[transformers] `SiglipImageProcessor` requires torchvision (not installed); falling back to `SiglipImageProcessorPil` for backward compatibility. Install torchvision to use the default backend, or import `SiglipImageProcessorPil` directly to silence this warning.
<class 'diffusers.pipelines.stable_diffusion.pipeline_stable_diffusion.StableDiffusionPipeline'>
PASS
```
## unet-config-structure

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/unet_config_structure.py`
- 退出码：0
- 完整输出：`reports/logs/unet_config_structure.log`

```text
W1215 13:29:48.070000 23803 /private/tmp/gallery-batch-venvs/diffusers/lib/python3.10/site-packages/torch/distributed/elastic/multiprocessing/redirects.py:35] NOTE: Redirects are currently not supported in MacOs.
sample_size= 32
PASS
```
## vae-image-processor

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/diffusers/bin/python examples/vae_image_processor.py`
- 退出码：0
- 完整输出：`reports/logs/vae_image_processor.log`

```text
  "do_binarize": false,
  "do_convert_grayscale": false,
  "do_convert_rgb": false,
  "do_normalize": true,
  "do_resize": true,
  "reducing_gap": null,
  "resample": "lanczos",
  "vae_latent_channels": 4,
  "vae_scale_factor": 8
}

PASS
```

