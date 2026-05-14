from __future__ import annotations

import re
import textwrap
from pathlib import Path

from fpdf import FPDF


def markdown_to_plain(md: str) -> str:
    text = re.sub(r"```.*?```", "", md, flags=re.S)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^#+\s*", "", text, flags=re.M)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()


def write_pdf_from_markdown(md: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    plain = markdown_to_plain(md)
    safe = plain.encode("ascii", errors="replace").decode("ascii")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(12, 12, 12)
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)

    usable_w = pdf.w - pdf.l_margin - pdf.r_margin
    for raw_line in safe.splitlines():
        line = raw_line.strip() or " "
        chunks = textwrap.wrap(line, width=95, break_long_words=True, replace_whitespace=False) or [" "]
        for chunk in chunks:
            pdf.multi_cell(usable_w, 5, chunk)
    pdf.output(str(dest))
    return dest
