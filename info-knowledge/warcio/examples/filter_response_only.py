"""过滤 response。"""
from io import BytesIO
from warcio.archiveiterator import ArchiveIterator
from warcio.warcwriter import WARCWriter
from warcio.statusandheaders import StatusAndHeaders


def build() -> bytes:
    buf = BytesIO()
    w = WARCWriter(buf, gzip=False)
    info = w.create_warc_record("urn:warc:info", "warcinfo", payload=BytesIO(b"k:v\n"))
    w.write_record(info)
    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
    resp = w.create_warc_record(
        "http://example.com/", "response", payload=BytesIO(b"body"), http_headers=http
    )
    w.write_record(resp)
    return buf.getvalue()


def main() -> None:
    n = sum(1 for r in ArchiveIterator(BytesIO(build())) if r.rec_type == "response")
    print(f"n_response={n}")
    assert n == 1
    print("PASS")


if __name__ == "__main__":
    main()
