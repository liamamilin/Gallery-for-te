"""Formal: subclip duration check."""
def main():
    from moviepy import ColorClip
    clip = ColorClip(size=(160, 90), color=(0, 0, 255), duration=2)
    if hasattr(clip, "subclipped"):
        part = clip.subclipped(0, 0.5)
    else:
        part = clip.subclip(0, 0.5)
    assert abs(part.duration - 0.5) < 1e-6
    print(f"subclip duration={part.duration}")
    print("PASS")
if __name__ == "__main__":
    main()
