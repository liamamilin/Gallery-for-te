"""RequirementSource + Auditor 编程式审计。"""
from pathlib import Path

from pip_audit._audit import Auditor
from pip_audit._service import PyPIService
from pip_audit._dependency_source import RequirementSource

ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "fixtures" / "requirements_vuln.txt"


def main() -> None:
    # 新版 RequirementSource 接受可迭代的路径
    source = RequirementSource([REQ])
    findings = list(Auditor(PyPIService()).audit(source))
    total = 0
    names = []
    for dep, vulns in findings:
        names.append(getattr(dep, "canonical_name", None) or str(dep))
        total += len(list(vulns))
    print("deps", names)
    print("vulns", total)
    assert total > 0
    print("PASS")


if __name__ == "__main__":
    main()
