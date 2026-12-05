"""Converts course material (TXT, PPTX, PDF) to plain text."""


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
    raise ValueError(f"Unsupported file type: {path}")


def read_slides(path: str) -> list[tuple[str, str]]:
    """Material split into slides/pages: [("Slide 1", text), ...]."""
    if path.endswith(".pptx"):
        from pptx import Presentation
        out = []
        for i, slide in enumerate(Presentation(path).slides, 1):
            parts = []
            for sh in slide.shapes:
                if sh.has_text_frame and sh.text_frame.text.strip():
                    parts.append(sh.text_frame.text.strip())
                if getattr(sh, "has_table", False) and sh.has_table:
                    parts += [" | ".join(c.text for c in r.cells) for r in sh.table.rows]
            if parts:
                out.append((f"Slide {i}", "\n".join(parts)))
        return out
    if path.endswith(".pdf"):
        from pypdf import PdfReader
        return [(f"Page {i}", p.extract_text() or "") for i, p in enumerate(PdfReader(path).pages, 1)]
    text = read_material(path)
    if "--- Slide" in text:
        chunks = [c for c in text.split("--- Slide") if c.strip()]
        return [(f"Slide {c.split('---', 1)[0].strip()}", c.split("---", 1)[-1].strip()) for c in chunks]
    paras = [p for p in text.split("\n\n") if p.strip()]
    return [(f"Part {i}", p) for i, p in enumerate(paras, 1)]
