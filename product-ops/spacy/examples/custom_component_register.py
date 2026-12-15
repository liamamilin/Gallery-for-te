#!/usr/bin/env python3
def main():
    import spacy
    from spacy.language import Language
    from spacy.tokens import Doc
    Doc.set_extension("flag", default=False, force=True)
    @Language.component("set_flag")
    def set_flag(doc):
        doc._.flag = True
        return doc
    nlp = spacy.blank("en")
    nlp.add_pipe("set_flag")
    doc = nlp("x")
    print("flag=", doc._.flag)
    assert doc._.flag is True
    print("OK: custom component")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

