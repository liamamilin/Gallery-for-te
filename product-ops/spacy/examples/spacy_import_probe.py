#!/usr/bin/env python3
"""探测 spaCy 是否可导入。"""
def main():
    try:
        import spacy
        print("spacy=", spacy.__version__)
        print("OK: import spaCy")
    except Exception as e:
        print("SKIP: cannot import spaCy:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

