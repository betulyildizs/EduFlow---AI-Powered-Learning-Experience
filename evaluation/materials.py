"""Ders materyalini (TXT, PPTX, PDF) düz metne çevirir."""


def read_material(path: str) -> str:
    if path.endswith(".txt"):
        return open(path, encoding="utf-8").read()
    if path.endswith(".pptx"):
        from pptx import Presentation  # pip install python-pptx
        parts = []
        for slide in Presentation(path).slides:
            for sh in slide.shapes:
                if sh.has_text_frame and sh.text_frame.text.strip():
                    parts.append(sh.text_frame.text.strip())
                if getattr(sh, "has_table", False) and sh.has_table:
                    parts += [" | ".join(c.text for c in r.cells) for r in sh.table.rows]
        return "\n".join(parts)
    if path.endswith(".pdf"):
        from pypdf import PdfReader  # pip install pypdf
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    raise ValueError(f"Desteklenmeyen dosya türü: {path}")
