"""写入 WARC response。"""
from io import BytesIO
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def main() -> None:
    buf = BytesIO()
    writer = WARCWriter(buf, gzip=False)
    http = StatusAndHeaders(
        "200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0"
    )
    record = writer.create_warc_record(
        "http://example.com/",
        "response",
        payload=BytesIO(b"hello"),
        http_headers=http,
    )
    writer.write_record(record)
    raw = buf.getvalue()
    print(f"has_warc={b'WARC/1.0' in raw}")
    print(f"uri_ok={b'http://example.com/' in raw}")
    assert b"WARC/1.0" in raw and b"hello" in raw
    print("PASS")


if __name__ == "__main__":
    main()
