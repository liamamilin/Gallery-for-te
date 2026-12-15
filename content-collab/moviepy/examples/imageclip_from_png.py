"""Formal: ImageClip from PNG, no encode."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PNG = ROOT / "fixtures" / "frame.png"
def main():
    from PIL import Image
    from moviepy import ImageClip
    PNG.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (64, 36), (0, 128, 255)).save(PNG)
    clip = ImageClip(str(PNG)).with_duration(1)
    assert clip.duration == 1
    print("ImageClip ok")
    print("PASS")
if __name__ == "__main__":
    main()
