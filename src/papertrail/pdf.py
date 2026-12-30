"""Turning a PDF into a list of (heading, text) sections."""
import re

import pymupdf

NUMBER = r"([1-9]|1[0-5])(\.\d{1,2})*"

HEADING = re.compile(
    r"^((?i:abstract|references|acknowledge?ments?)"
    rf"|({NUMBER}|[IVX]{{1,5}})\.?\s+[A-Z][A-Za-z ,:()\-]{{2,60}})$"
)
# arXiv often puts the section number and its title on separate lines.
NUMBER_LINE = re.compile(rf"^({NUMBER}|[IVX]{{1,5}}\.)$")

MAX_WORDS = 1000  # keeps each request small enough for the free tier


def read_sections(path: str) -> list[tuple[str, str]]:
    pages = []
    with pymupdf.open(path) as doc:
        for number, page in enumerate(doc, start=1):
            lines = [l.strip() for l in page.get_text().splitlines() if l.strip()]
            if lines and lines[0] == str(number):   # page number at the top
                lines.pop(0)
            if lines and lines[-1] == str(number):  # or at the bottom
                lines.pop()
            pages.append("\n".join(lines))
    raw = "\n".join(pages)

    lines: list[str] = []
    for line in (l.strip() for l in raw.splitlines()):
        if lines and NUMBER_LINE.match(lines[-1]) and line[:1].isupper():
            lines[-1] = f"{lines[-1]} {line}"
        elif line:
            lines.append(line)

    sections: list[tuple[str, list[str]]] = [("Start", [])]
    for line in lines:
        if HEADING.match(line):
            if line.lower() == "references": #Stops grouping text when it reaches references of a research paper
                break
            sections.append((line, []))
        else:
            sections[-1][1].append(line)

    result = []
    for heading, body in sections:
        words = " ".join(body).split()
        if len(words) < 30: #skipping sections under 30 words
            continue
        for i in range(0, len(words), MAX_WORDS):
            part = f" (part {i // MAX_WORDS + 1})" if len(words) > MAX_WORDS else ""
            result.append((heading + part, " ".join(words[i:i + MAX_WORDS])))
    return result # returns pairs of (heading, text)