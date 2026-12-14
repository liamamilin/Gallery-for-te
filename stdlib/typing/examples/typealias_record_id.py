"""TypeAlias + NewType：区分普通 str 与 RecordId。"""
from typing import NewType, TypeAlias

JsonDict: TypeAlias = dict[str, object]
RecordId = NewType("RecordId", str)


def load_record(rid: RecordId) -> JsonDict:
    return {"id": str(rid), "ok": True}


def main() -> None:
    rid = RecordId("rec-1")
    row = load_record(rid)
    print(row)
    assert row["id"] == "rec-1"
    # NewType 运行时仍是 str
    assert isinstance(rid, str)
    print("PASS")


if __name__ == "__main__":
    main()
