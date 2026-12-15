#!/usr/bin/env python3
def main():
    import spacy
    from spacy import displacy
    nlp = spacy.blank("en")
    doc = nlp("Hello gallery")
    html = displacy.render(doc, style="dep", jupyter=False)
    print("html_prefix=", html[:80].replace("\n", " "))
    assert isinstance(html, str) and len(html) > 10
    print("OK: displacy HTML")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

