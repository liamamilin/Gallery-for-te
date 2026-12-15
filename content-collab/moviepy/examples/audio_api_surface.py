"""Analysis: audio API surface only."""
def main():
    import moviepy
    names = []
    for n in ("AudioFileClip", "AudioClip"):
        if hasattr(moviepy, n):
            names.append(n)
    if not names:
        try:
            from moviepy.audio.io.AudioFileClip import AudioFileClip  # noqa: F401
            names.append("AudioFileClip")
        except Exception as e:
            raise SystemExit(f"audio API missing: {e}")
    print("expected flow: AudioFileClip(path) -> clip.with_audio(audio) -> export")
    print(f"audio API surface ok names={names}")
    print("PASS")
if __name__ == "__main__":
    main()
