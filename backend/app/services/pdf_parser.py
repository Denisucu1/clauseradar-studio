"""PDF text extractor and smart article/clause splitter."""
from __future__ import annotations

import io
import re
from pypdf import PdfReader

# Matches common Romanian & English contract headings at the start of a line:
# e.g. "Art. 1.", "Articolul 4.2 -", "CAPITOLUL II", "Clause 5:", "Section 3.1", "1. Obiectul"
_CLAUSE_HEADING_RE = re.compile(
    r"^(?P<code>"
    r"(?:Art(?:icolul|\.)?\s*\d+(?:\.\d+)?)"
    r"|(?:Clause\s+\d+(?:\.\d+)?)"
    r"|(?:Section\s+\d+(?:\.\d+)?)"
    r"|(?:\d+\.\d+)"
    r"|(?:\d+\.)"
    r")\s*[-–:—.]?\s*(?P<title>[^\n]{2,120})",
    re.IGNORECASE,
)


def extract_pages_from_pdf(pdf_bytes: bytes) -> list[tuple[int, str]]:
    """Read a binary PDF file and return [(page_number, page_text), ...]."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages: list[tuple[int, str]] = []
    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((index, text))
    return pages or [(1, "")]


def text_to_pages(raw_text: str) -> list[tuple[int, str]]:
    """Convert plain text (with optional --- PAGE N --- markers) into [(page_number, text)]."""
    if "--- PAGINA " in raw_text.upper() or "--- PAGE " in raw_text.upper():
        chunks = re.split(r"---\s*PAG(?:INA|E)\s*\d+\s*---", raw_text, flags=re.IGNORECASE)
        cleaned = [c.strip() for c in chunks if c.strip()]
        if cleaned:
            return [(idx, chunk) for idx, chunk in enumerate(cleaned, start=1)]

    # Otherwise group roughly ~2200 characters per virtual page
    paragraphs = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
    pages: list[tuple[int, str]] = []
    current_lines: list[str] = []
    current_len = 0
    page_num = 1
    for para in paragraphs:
        if current_len + len(para) > 2200 and current_lines:
            pages.append((page_num, "\n\n".join(current_lines)))
            page_num += 1
            current_lines = [para]
            current_len = len(para)
        else:
            current_lines.append(para)
            current_len += len(para)
    if current_lines:
        pages.append((page_num, "\n\n".join(current_lines)))
    return pages or [(1, raw_text.strip())]


def split_into_clauses(pages: list[tuple[int, str]]) -> list[dict]:
    """Break pages into structured clauses while keeping track of the exact page number."""
    clauses: list[dict] = []
    current: dict | None = None

    for page_num, page_text in pages:
        for raw_line in page_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            match = _CLAUSE_HEADING_RE.match(line)
            if match:
                if current is not None and current["original_text"].strip():
                    clauses.append(current)
                code = match.group("code").strip().rstrip(".")
                rest = match.group("title").strip()
                # Separate short heading title from body sentence if both sit on the same line
                if "." in rest and len(rest) > 75:
                    title_part, body_part = rest.split(".", 1)
                    title = title_part.strip()[:120]
                    initial_body = f"{code}. {title_part.strip()}. {body_part.strip()}"
                else:
                    title = rest[:120]
                    initial_body = line
                current = {
                    "clause_code": code,
                    "title": title,
                    "page_number": page_num,
                    "original_text": initial_body,
                }
            else:
                if current is None:
                    current = {
                        "clause_code": "Preambul",
                        "title": "Părțile și contextul acordului",
                        "page_number": page_num,
                        "original_text": line,
                    }
                else:
                    current["original_text"] += "\n" + line

    if current is not None and current["original_text"].strip():
        clauses.append(current)

    return clauses
