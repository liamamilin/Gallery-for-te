"""提取 HTTP 负载。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def build() -> bytes:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    http = StatusAndHeaders(
        "200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0"
    )
    rec = w.create_warc_record(
        "http://example.com/p",
        "response",
        payload=BytesIO(b"payload-ok"),
        http_headers=http,
    )
    w.write_record(rec)
    return buf.getvalue()


def main() -> None:
    rec = next(ArchiveIterator(BytesIO(build())))
    body = rec.content_stream().read().decode("utf-8")
    status = rec.http_headers.get_statuscode() if rec.http_headers else None
    print(f"body={body} status={status}")
    assert body == "payload-ok"
    print("PASS")


if __name__ == "__main__":
    main()
