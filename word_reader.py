import re
from docx import Document


def read_docx_text(file_path: str) -> str:
    """
    读取 docx 文本，包括段落和表格。
    """
    doc = Document(file_path)
    parts = []

    # 段落
    for p in doc.paragraphs:
        text = (p.text or "").strip()
        if text:
            parts.append(text)

    # 表格
    for table in doc.tables:
        for row in table.rows:
            row_values = []
            for cell in row.cells:
                cell_text = (cell.text or "").strip()
                if cell_text:
                    row_values.append(cell_text)
            if row_values:
                parts.append(" | ".join(row_values))

    text = "\n".join(parts)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text