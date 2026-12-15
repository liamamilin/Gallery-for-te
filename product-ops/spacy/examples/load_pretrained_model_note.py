#!/usr/bin/env python3
def main():
    import spacy
    name = "en_core_web_sm"
    if not spacy.util.is_package(name):
        print("SKIP: model not installed:", name)
        print("HINT: python -m spacy download", name)
        return 0
    nlp = spacy.load(name)
    doc = nlp("Apple is looking at buying a U.K. startup.")
    print("ents=", [(e.text, e.label_) for e in doc.ents])
    print("OK: pretrained model")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

