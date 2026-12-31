"""The commands you type."""
from pathlib import Path

import typer
from groq import GroqError
from rich.console import Console
from rich.table import Table

from . import db, llm, pdf, solver

app = typer.Typer(help="Find the least you need to read.", no_args_is_help=True)
console = Console()

#Reads a PDF and store its concepts. Safe to re-run if it stops halfway.
@app.command()
def add(file: Path = typer.Argument(..., exists=True, dir_okay=False)):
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

#Mark a concept as already understood.
@app.command()
def know(concept: str):
    if db.mark_known(db.connect(), concept):
        console.print(f"Marked as known: {concept}", markup=False)
    else:
        console.print("Not found. Run 'papertrail concepts' to see the names.")
        raise typer.Exit(1)

#List stored concepts.
@app.command()
def concepts():
    table = Table("Concept", "Sections", "Known")
    for name, known, count in db.list_concepts(db.connect()):
        table.add_row(name, str(count), "yes" if known else "")
    console.print(table)

#Building a reading path for the user's question.
@app.command()
def solve(question: str, minutes: float = typer.Option(60, "--time", help="Minutes you have.")):
    sections, requires, names, known = db.load_for_solver(db.connect())

    try:
        picked = llm.pick_concepts(question, names)
    except (GroqError, ValueError) as exc:
        console.print(f"Using simple word matching instead: {exc}", markup=False)
        picked = solver.match(question, names)
    console.print("Looking for: " + ", ".join(sorted(picked - known)), markup=False)
    targets = solver.expand(picked, requires, known)

    chosen = solver.choose(sections, targets, minutes)
    chosen.sort(key=sections.index)   # ties keep the papers' reading order
    path = solver.order(chosen, requires)
   
    if not path:
        console.print("Nothing to read: no match, all known, or too little time.")
        return
    for number, section in enumerate(path, start=1):
        console.print(f"{number}. {section['paper']}: {section['heading']} "
                      f"({solver.minutes_for(section):.0f} min)", markup=False)
        covers = ", ".join(sorted(section["concepts"] & targets))
        console.print(f"   covers: {covers}", markup=False)
    total = sum(map(solver.minutes_for, path))
    missed = targets - set().union(*(s["concepts"] for s in path))
    console.print(f"Total: {total:.0f} min.")
    if missed:
        console.print("Not in this path (look up if unfamiliar): " + ", ".join(sorted(missed)), markup=False)

if __name__ == "__main__":
    app()