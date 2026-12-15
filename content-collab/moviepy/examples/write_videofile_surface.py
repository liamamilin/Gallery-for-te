"""Analysis: write_videofile surface; NEVER encode here."""
def main():
    from moviepy import ColorClip
    clip = ColorClip(size=(64, 36), color=(255, 255, 255), duration=0.1)
    fn = getattr(clip, "write_videofile", None)
    assert callable(fn)
    print("SKIP real encode (ffmpeg heavy)")
    print("expected: write_videofile('out.mp4', fps=24, codec='libx264', audio=False)")
    print("write_videofile surface only")
    print("PASS")
if __name__ == "__main__":
    main()
