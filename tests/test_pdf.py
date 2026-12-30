import pymupdf

from papertrail.pdf import read_sections

BODY = "dense passage retrieval encoder " * 15


def make_pdf(path, text):
    doc = pymupdf.open()
    doc.new_page().insert_textbox((50, 50, 550, 750), text)
    doc.save(path)


def test_splits_by_heading_and_stops_at_references(tmp_path):
    file = tmp_path / "paper.pdf"
    make_pdf(file, f"1 Introduction\n{BODY}\n2\nMethods\n{BODY}\nReferences\n{BODY}")
    assert [h for h, _ in read_sections(str(file))] == ["1 Introduction", "2 Methods"]


def test_table_numbers_are_not_headings(tmp_path):
    file = tmp_path / "paper.pdf"
    make_pdf(file, f"1 Introduction\n{BODY}\n81.3 Multi\n{BODY}")
    assert [h for h, _ in read_sections(str(file))] == ["1 Introduction"]