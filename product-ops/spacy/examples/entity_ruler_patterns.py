#!/usr/bin/env python3
def main():
    import spacy
    nlp = spacy.blank("en")
    ruler = nlp.add_pipe("entity_ruler")
    ruler.add_patterns([{"label": "PRODUCT", "pattern": "Gallery"}])
    doc = nlp("Operation Gallery rocks")
    print("ents=", [(e.text, e.label_) for e in doc.ents])
    assert any(e.label_ == "PRODUCT" for e in doc.ents)
    print("OK: EntityRuler")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

