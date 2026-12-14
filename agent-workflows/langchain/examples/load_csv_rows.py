"""load-csv-rows: CSV each row → Document via thin BaseLoader (stdlib csv, no community)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterator

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "fixtures" / "load-csv-rows" / "products.csv"
# Columns copied into Document.metadata (remaining columns stay in page_content).
METADATA_COLUMNS = ("sku", "category")


class LocalCsvRowsLoader(BaseLoader):
    """One Document per CSV data row. Avoids langchain_community CSVLoader."""

    def __init__(
        self,
        file_path: str | Path,
        *,
        metadata_columns: tuple[str, ...] = (),
        encoding: str = "utf-8",
    ) -> None:
        self.file_path = Path(file_path)
        self.metadata_columns = metadata_columns
        self.encoding = encoding

    def lazy_load(self) -> Iterator[Document]:
        with self.file_path.open(newline="", encoding=self.encoding) as fh:
            reader = csv.DictReader(fh)
            if not reader.fieldnames:
                return
            for row_index, row in enumerate(reader):
                content_parts = [
                    f"{key}: {value}"
                    for key, value in row.items()
                    if key is not None and value is not None
                ]
                meta: dict = {
                    "source": str(self.file_path.resolve()),
                    "row": row_index,
                }
                for col in self.metadata_columns:
                    if col in row and row[col] is not None:
                        meta[col] = row[col]
                yield Document(page_content="\n".join(content_parts), metadata=meta)


def main() -> None:
    if not CSV_PATH.is_file():
        raise SystemExit(f"缺少 fixture: {CSV_PATH}")

    docs = list(LocalCsvRowsLoader(CSV_PATH, metadata_columns=METADATA_COLUMNS).lazy_load())
    print(f"rows={len(docs)}")
    if not docs:
        raise SystemExit("CSV produced zero documents")
    first = docs[0]
    preview = " | ".join(first.page_content.splitlines())
    print(
        f"first row={first.metadata.get('row')} "
        f"sku={first.metadata.get('sku')} "
        f"category={first.metadata.get('category')} "
        f"content={preview}"
    )


if __name__ == "__main__":
    main()
