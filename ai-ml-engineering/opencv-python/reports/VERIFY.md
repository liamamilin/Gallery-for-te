# VERIFY：opencv-python Gallery

## 环境

- 日期：2026-12-15
- Python：3.10.13
- venv：`/tmp/gallery-batch-venvs/opencv-python`
- 依赖：见 `requirements.txt`
- 批量：`python scripts/verify_examples.py → **10/10 passed**`
- 状态汇总：local=9, external=1

- 说明：CPU 图像 local；DNN 无模型文件 external SKIP；VideoCapture 用缺失路径做结构探测（不碰摄像头）。

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| canny-edges | local | 0 |
| cv2-import-probe | local | 0 |
| cvtcolor-bgr-gray | local | 0 |
| dnn-readnet-skip | external | 0 |
| find-contours-simple | local | 0 |
| gaussian-blur | local | 0 |
| imread-imwrite-fixture | local | 0 |
| resize-image | local | 0 |
| threshold-binary | local | 0 |
| videocapture-structure-skip | local | 0 |

## canny-edges

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/canny_edges.py`
- 退出码：0
- 完整输出：`reports/logs/canny_edges.log`

```text
edge_pixels=312
PASS
```
## cv2-import-probe

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/cv2_import_probe.py`
- 退出码：0
- 完整输出：`reports/logs/cv2_import_probe.log`

```text
cv2=5.1.0
PASS
```
## cvtcolor-bgr-gray

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/cvtcolor_bgr_gray.py`
- 退出码：0
- 完整输出：`reports/logs/cvtcolor_bgr_gray.log`

```text
gray_shape=[16, 16]
PASS
```
## dnn-readnet-skip

- 状态：`external`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/dnn_readnet_skip.py`
- 退出码：0
- 完整输出：`reports/logs/dnn_readnet_skip.log`

```text
has_dnn_module=True
SKIP_EXTERNAL: set OPENCV_DNN_MODEL to a network file
PASS
```
## find-contours-simple

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/find_contours_simple.py`
- 退出码：0
- 完整输出：`reports/logs/find_contours_simple.log`

```text
n_contours=1 area=1600
PASS
```
## gaussian-blur

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/gaussian_blur.py`
- 退出码：0
- 完整输出：`reports/logs/gaussian_blur.log`

```text
unique_out=16
PASS
```
## imread-imwrite-fixture

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/imread_imwrite_fixture.py`
- 退出码：0
- 完整输出：`reports/logs/imread_imwrite_fixture.log`

```text
write_ok=True shape=[32, 48, 3]
PASS
```
## resize-image

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/resize_image.py`
- 退出码：0
- 完整输出：`reports/logs/resize_image.log`

```text
out_shape=[20, 30, 3]
PASS
```
## threshold-binary

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/threshold_binary.py`
- 退出码：0
- 完整输出：`reports/logs/threshold_binary.log`

```text
unique=[0, 255]
PASS
```
## videocapture-structure-skip

- 状态：`local`
- 命令：`/tmp/gallery-batch-venvs/opencv-python/bin/python examples/videocapture_structure_skip.py`
- 退出码：0
- 完整输出：`reports/logs/videocapture_structure_skip.log`

```text
OpenCV: Couldn't read video stream from file "___gallery_missing_video___.mp4"
VideoCapture_methods=['isOpened', 'read', 'release', 'get', 'set']
missing_source_opened=False
PASS
```

