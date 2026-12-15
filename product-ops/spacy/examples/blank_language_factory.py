#!/usr/bin/env python3
def main():
    import spacy
    nlp = spacy.blank("en")
    doc = nlp("Hello spaCy gallery")
    print("pipes=", list(nlp.pipe_names))
    print("doc.text=", doc.text)
    print("tokens=", [t.text for t in doc])
    assert len(doc) >= 3
    print("OK: blank Language")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

