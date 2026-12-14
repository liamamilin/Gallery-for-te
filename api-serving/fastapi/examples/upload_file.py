"""UploadFile：接收 multipart 文件并返回文件名与字节数。"""

from fastapi import FastAPI, File, UploadFile
from fastapi.testclient import TestClient

app = FastAPI(title="upload-file")


@app.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict:
    data = await file.read()
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(data),
        "preview": data[:20].decode("utf-8", errors="replace"),
    }


def main() -> None:
    client = TestClient(app)
    payload = b"hello upload\nline2"
    r = client.post(
        "/upload",
        files={"file": ("note.txt", payload, "text/plain")},
    )
    print("上传结果:", r.status_code, r.json())


if __name__ == "__main__":
    main()
