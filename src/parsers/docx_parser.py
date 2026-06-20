from __future__ import annotations

from pathlib import Path

from docx import Document


class DOCXParser:
    def extract_text(self, file_path: str | Path) -> str:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"DOCX 文件不存在: {path}")
        if path.suffix.lower() != ".docx":
            raise ValueError(f"仅支持 .docx 格式，不支持: {path.suffix}")
        doc = Document(str(path))
        parts: list[str] = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                prefix = "## " if para.style.name.startswith("Heading") else ""
                parts.append(f"{prefix}{text}")
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n\n".join(parts)
