#!/usr/bin/env python3
"""Render a Markdown report to a styled HTML + PDF.

Usage:
    python3 report/build_report.py report/report.md
    python3 report/build_report.py report/full_project_report.md

Requires: python3-markdown and weasyprint (both present in the dev image).
Output is written next to the source file as <name>.html and <name>.pdf.
"""
import re
import sys
from pathlib import Path

import markdown
from weasyprint import HTML, CSS

HERE = Path(__file__).resolve().parent
CSS_FILE = HERE / "report.css"


def build(src: Path) -> None:
    src = src.resolve()
    text = src.read_text(encoding="utf-8")

    html_body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html", "toc"],
    )

    # Give the manual "Table of Contents" list the .toc class so the CSS can
    # draw dotted leaders and page numbers.
    html_body = re.sub(
        r'(<h2 id="table-of-contents">.*?</h2>\s*)(<ol>)',
        r'\1<ol class="toc">',
        html_body,
        count=1,
        flags=re.DOTALL,
    )

    doc = (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        f"<title>{src.stem}</title>\n</head>\n<body>\n"
        f"{html_body}\n</body>\n</html>\n"
    )

    html_out = src.with_suffix(".html")
    html_out.write_text(doc, encoding="utf-8")

    pdf_out = src.with_suffix(".pdf")
    HTML(string=doc, base_url=str(src.parent)).write_pdf(
        target=str(pdf_out), stylesheets=[CSS(filename=str(CSS_FILE))]
    )
    print(f"wrote {html_out.name} and {pdf_out.name}")


if __name__ == "__main__":
    targets = sys.argv[1:] or [str(HERE / "report.md"), str(HERE / "full_project_report.md")]
    for t in targets:
        build(Path(t))
