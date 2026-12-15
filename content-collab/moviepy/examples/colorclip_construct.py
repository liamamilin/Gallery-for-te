"""Formal: construct ColorClip, no encode."""
def main():
    from moviepy import ColorClip
    clip = ColorClip(size=(320, 180), color=(255, 0, 0), duration=1)
    assert clip.duration == 1
    assert clip.size == (320, 180) or getattr(clip, "w", None) == 320
    print(f"ColorClip size=(320,180) duration={clip.duration}")
    print("PASS")
if __name__ == "__main__":
    main()
