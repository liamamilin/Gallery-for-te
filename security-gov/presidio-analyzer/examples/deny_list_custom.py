"""用 deny_list 识别自定义敏感词。"""
from presidio_analyzer import PatternRecognizer
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity="PROJECT_CODENAME",
        deny_list=["ProjectZephyr", "OperationGallery"],
        name="codename_deny_list",
    ))
    text = "Kickoff for ProjectZephyr starts Monday."
    results = analyzer.analyze(text=text, language="en", entities=["PROJECT_CODENAME"])
    print([(r.entity_type, text[r.start:r.end]) for r in results])
    assert any(text[r.start:r.end] == "ProjectZephyr" for r in results)
    print("PASS")

if __name__ == "__main__":
    main()
