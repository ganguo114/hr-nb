from __future__ import annotations

from pathlib import Path

import fitz


class PDFParser:
    def __init__(self, dpi: int = 200):
        self.dpi = dpi

    def to_images(self, file_path: str | Path, max_pages: int = 5) -> list[Path]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF 文件不存在: {path}")
        doc = fitz.open(str(path))
        image_paths: list[Path] = []
        zoom = self.dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        for i in range(min(len(doc), max_pages)):
            pix = doc[i].get_pixmap(matrix=mat)
            img_path = path.parent / f"{path.stem}_page{i + 1}.png"
            pix.save(str(img_path))
            image_paths.append(img_path)
        doc.close()
        return image_paths

    def extract_text(self, file_path: str | Path, max_pages: int = 5) -> str:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF 文件不存在: {path}")
        doc = fitz.open(str(path))
        parts: list[str] = []
        for i in range(min(len(doc), max_pages)):
            text = doc[i].get_text("text").strip()
            if text:
                parts.append(text)
        doc.close()
        return "\n\n".join(parts)
