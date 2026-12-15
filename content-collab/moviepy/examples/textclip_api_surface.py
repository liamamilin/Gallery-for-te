"""Analysis: TextClip import/surface; no render."""
def main():
    import moviepy
    TextClip = getattr(moviepy, "TextClip", None)
    if TextClip is None:
        try:
            from moviepy.video.VideoClip import TextClip as TextClip  # type: ignore
        except Exception:
            TextClip = None
    assert TextClip is not None, "TextClip symbol missing"
    # Document expected flow only
    print("expected: TextClip(text=..., font_size=...) -> with_duration -> (optional) write_videofile")
    print("note: often requires ImageMagick; skipped render")
    print("TextClip surface checked")
    print("PASS")
if __name__ == "__main__":
    main()
