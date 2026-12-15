#!/usr/bin/env python3
def main():
    import spacy
    from spacy.matcher import Matcher
    nlp = spacy.blank("en")
    matcher = Matcher(nlp.vocab)
    matcher.add("HELLO", [[{"ORTH": "Hello"}]])
    doc = nlp("Hello world")
    matches = matcher(doc)
    print("n_matches=", len(matches))
    for mid, s, e in matches:
        print("span=", doc[s:e].text, "rule=", nlp.vocab.strings[mid])
    assert matches
    print("OK: Matcher")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

