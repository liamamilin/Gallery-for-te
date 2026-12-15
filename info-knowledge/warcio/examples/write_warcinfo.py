"""写入 warcinfo。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter


def main() -> None:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    payload = BytesIO(b"software: gallery-demo\nformat: WARC File Format 1.0\n")
    rec = w.create_warc_record("urn:uuid:warcinfo", "warcinfo", payload=payload)
    w.write_record(rec)
    first = next(ArchiveIterator(BytesIO(buf.getvalue())))
    print(f"type={first.rec_type}")
    assert first.rec_type == "warcinfo"
    print("PASS")


if __name__ == "__main__":
    main()
