"""写入 resource 记录。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter


def main() -> None:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    rec = w.create_warc_record(
        "urn:ex:obj", "resource", payload=BytesIO(b"raw-bytes")
    )
    w.write_record(rec)
    out = next(ArchiveIterator(BytesIO(buf.getvalue())))
    body = out.content_stream().read().decode()
    print(f"type={out.rec_type} body={body}")
    assert out.rec_type == "resource" and body == "raw-bytes"
    print("PASS")


if __name__ == "__main__":
    main()
