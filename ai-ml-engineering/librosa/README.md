# Librosa Gallery

合成 WAV 与 CPU 特征（STFT/MFCC/RMS/tempo/time_stretch/resample/frames_to_time）。共 **8** 例（全部 local）。

本机若缺 `_lzma`，示例会经 `examples/_gallery_runtime.py` shim 后再跑 librosa（不假装提供真实 lzma 压缩）。

```bash
cd Gallery_Taxonomy/ai-ml-engineering/librosa
/tmp/gallery-batch-venvs/librosa/bin/pip install -r requirements.txt
/tmp/gallery-batch-venvs/librosa/bin/python scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4563
```
