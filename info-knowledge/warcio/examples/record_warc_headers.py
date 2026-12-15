"""读取 WARC 头。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def main() -> None:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
    w.write_record(
        w.create_warc_record(
            "http://example.com/h",
            "response",
            payload=BytesIO(b"x"),
            http_headers=http,
        )
    )
    rec = next(ArchiveIterator(BytesIO(buf.getvalue())))
    warc_type = rec.rec_headers.get_header("WARC-Type")
    has_date = bool(rec.rec_headers.get_header("WARC-Date"))
    print(f"warc_type={warc_type} has_date={has_date}")
    assert warc_type == "response" and has_date
    print("PASS")


if __name__ == "__main__":
    main()
