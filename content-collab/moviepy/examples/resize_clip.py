"""Formal: resize without encode."""
def main():
    from moviepy import ColorClip
    clip = ColorClip(size=(320, 180), color=(100, 100, 100), duration=1)
    if hasattr(clip, "resized"):
        out = clip.resized(width=160)
    else:
        out = clip.resize(width=160)
    assert out.w == 160
    print(f"resized w={out.w}")
    print("PASS")
if __name__ == "__main__":
    main()
