"""Export a report's markdown content as HTML or PDF. Markdown itself needs no conversion —
it's the canonical stored form (Report.content_md).

PDF export uses fpdf2 (pure Python, no system libraries like Pango/Cairo required) with a plain
text/paragraph layout — good enough for an internal report, not a pixel-perfect render of the
markdown's formatting. If richer PDF styling is ever needed, swap this function's
implementation; nothing else depends on how the PDF is built.
"""

import re

import markdown as md_lib
from fpdf import FPDF


def export_html(content_md: str) -> str:
    body = md_lib.markdown(content_md, extensions=["extra", "sane_lists"])
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<style>body{font-family:sans-serif;max-width:800px;margin:2rem auto;line-height:1.5;}"
        "h1,h2{border-bottom:1px solid #ddd;padding-bottom:0.3rem;}</style></head>"
        f"<body>{body}</body></html>"
    )


def export_pdf(content_md: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    for raw_line in content_md.splitlines():
        line = re.sub(r"[*_`]", "", raw_line).strip()
        if not line:
            pdf.ln(4)
            continue
        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 18)
            pdf.multi_cell(0, 10, line[2:])
        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 14)
            pdf.multi_cell(0, 8, line[3:])
        elif line.startswith("- ") or re.match(r"^\d+\.\s", line):
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, f"  {line}")
        else:
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, line)

    return bytes(pdf.output())
