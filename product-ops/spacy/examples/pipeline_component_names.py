#!/usr/bin/env python3
def main():
    import spacy
    nlp = spacy.blank("en")
    print("pipe_names=", list(nlp.pipe_names))
    analysis = nlp.analyze_pipes(pretty=False)
    print("analysis_keys=", sorted(analysis.keys()))
    print("OK: pipeline names")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

