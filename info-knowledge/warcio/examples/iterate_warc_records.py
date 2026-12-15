"""遍历 WARC 记录。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def build() -> bytes:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
    rec = w.create_warc_record(
        "http://example.com/a", "response", payload=BytesIO(b"A"), http_headers=http
    )
    w.write_record(rec)
    return buf.getvalue()


def main() -> None:
    types = []
    for rec in ArchiveIterator(BytesIO(build())):
        types.append(rec.rec_type)
        print(rec.rec_headers.get_header("WARC-Target-URI"))
    print(f"types={types}")
    assert types == ["response"]
    print("PASS")


if __name__ == "__main__":
    main()
