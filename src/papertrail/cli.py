"""The commands you type."""
from pathlib import Path

import typer
from groq import GroqError
from rich.console import Console
from rich.table import Table

from . import db, llm, pdf

app = typer.Typer(help="Find the least you need to read.", no_args_is_help=True)
console = Console()


@app.command()
def add(file: Path = typer.Argument(..., exists=True, dir_okay=False)):
    """Reads a PDF and store its concepts. Safe to re-run if it stops halfway."""
    sections = pdf.read_sections(str(file))
    if not sections:
        console.print("No text found. Is this a scanned PDF?")
        raise typer.Exit(1)

    conn = db.connect()
    paper_id = db.get_or_create_paper(conn, file.stem, str(file.resolve()))

    for position, (heading, text) in enumerate(sections):
        if db.has_section(conn, paper_id, position):
            continue
        console.print(f"{position + 1}/{len(sections)}  {heading}", markup=False)
        try:
            found = llm.extract_concepts(heading, text)
        except (GroqError, RuntimeError) as exc:
            console.print(f"Stopped: {exc}", markup=False)
            console.print("Run the same command again to continue.")
            raise typer.Exit(1)
        db.save_section(conn, paper_id, position, heading, text, found)

    console.print("Done.")


@app.command()
def know(concept: str):
    """Mark a concept as already understood."""
    if db.mark_known(db.connect(), concept):
        console.print(f"Marked as known: {concept}", markup=False)
    else:
        console.print("Not found. Run 'papertrail concepts' to see the names.")
        raise typer.Exit(1)


@app.command()
def concepts():
    """List stored concepts."""
    table = Table("Concept", "Sections", "Known")
    for name, known, count in db.list_concepts(db.connect()):
        table.add_row(name, str(count), "yes" if known else "")
    console.print(table)


if __name__ == "__main__":
    app()