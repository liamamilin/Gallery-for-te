"""gzip WARC 往返。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def main() -> None:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=True)
    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
    rec = w.create_warc_record(
        "http://example.com/gz",
        "response",
        payload=BytesIO(b"gz-ok"),
        http_headers=http,
    )
    w.write_record(rec)
    out = next(ArchiveIterator(BytesIO(buf.getvalue())))
    body = out.content_stream().read().decode()
    print(f"body={body}")
    assert body == "gz-ok"
    print("PASS")


if __name__ == "__main__":
    main()
