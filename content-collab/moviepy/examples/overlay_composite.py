"""Formal: CompositeVideoClip overlay."""
def main():
    from moviepy import ColorClip, CompositeVideoClip
    base = ColorClip(size=(320, 180), color=(20, 20, 20), duration=1)
    fg = ColorClip(size=(80, 40), color=(255, 200, 0), duration=1)
    if hasattr(fg, "with_position"):
        fg = fg.with_position((20, 20))
    else:
        fg = fg.set_position((20, 20))
    comp = CompositeVideoClip([base, fg])
    assert comp.w == 320 and comp.h == 180
    print("composite ok")
    print("PASS")
if __name__ == "__main__":
    main()
