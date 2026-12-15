#!/usr/bin/env python3
def main():
    import spacy
    nlp = spacy.blank("en")
    doc = nlp("Hello, spaCy!")
    for t in doc:
        print(f"i={t.i} text={t.text!r} is_punct={t.is_punct} is_space={t.is_space}")
    print("OK: token attrs")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

