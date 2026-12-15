"""Formal: concatenate clips in memory."""
def main():
    from moviepy import ColorClip, concatenate_videoclips
    a = ColorClip(size=(320, 180), color=(255, 0, 0), duration=1)
    b = ColorClip(size=(320, 180), color=(0, 255, 0), duration=1)
    out = concatenate_videoclips([a, b])
    assert abs(out.duration - 2.0) < 1e-6
    print(f"concat duration={out.duration}")
    print("PASS")
if __name__ == "__main__":
    main()
