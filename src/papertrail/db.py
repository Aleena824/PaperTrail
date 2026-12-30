import sqlite3
from pathlib import Path

from .models import Extraction

SCHEMA = Path(__file__).with_name("schema.sql")

#opens the database and runs schema.sql to create the tables if they don't exist
def connect(path: str = "papertrail.db") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    return conn

#Adds a paper if new and returns its id
def get_or_create_paper(conn, title: str, path:str) -> int:
    with conn:
        conn.execute("INSERT OR IGNORE INTO papers (title,path) VALUES (?,?)", (title,path))
        return conn.execute("SELECT id FROM papers WHERE path = ?", (path,)).fetchone()[0]

def has_section(conn, paper_id: int, position: int) -> bool:
    with conn:
        row = conn.execute("SELECT 1 FROM sections WHERE paper_id = ? AND position = ?", (paper_id, position)).fetchone()
        return row is not None

ALIASES = {
    "rag": "retrieval augmented generation",
    "llm": "large language model",
    "rerank": "reranking",
    "query rewrite": "query rewriting",
    "rag evaluation": "evaluation framework",
}
VAGUE = {"ecosystem", "task", "tools", "repetition", "modular",
         "required abilities", "production ready", "metrics"}

#Removes extra spaces and lowercases a name
def _clean(name: str) -> str:
    name = " ".join(name.lower().replace("-", " ").replace("_", " ").split())
    name = ALIASES.get(name, name)
    return "" if name in VAGUE else name

#Adds a concept if needed and returns its id
def _concept_id(conn, name:str) -> int:
    conn.execute("INSERT OR IGNORE INTO concepts (name) VALUES (?)", (name,))
    return conn.execute("SELECT id FROM concepts WHERE name = ?", (name,)).fetchone()[0]

#Each section is saved to the database so progress is not lost when a run is stopped by rate limit 
# and when the command is run again, it resumes from where it left off
def save_section(conn, paper_id :int, position: int, heading: str, section_text: str, found: Extraction) -> None:
    with conn:
        section_id = conn.execute("INSERT INTO sections (paper_id, heading, position, section_text, word_count)" "VALUES (?,?,?,?,?)", (paper_id, heading, position, section_text, len(section_text.split())),).lastrowid

        for name in map(_clean, found.concepts):
            if name:
                conn.execute("INSERT OR IGNORE INTO section_concepts VALUES (?,?)",(section_id, _concept_id(conn, name)))

        for link in found.prerequisites:
            concept, requires = _clean(link.concept), _clean(link.requires)
            if concept and requires and concept != requires:
                conn.execute("INSERT OR IGNORE INTO prerequisites VALUES (?, ?)", (_concept_id(conn, concept), _concept_id(conn, requires)))

def mark_known(conn, name: str) -> bool:
    with conn:
        cursor = conn.execute("UPDATE concepts SET known = 1 WHERE name = ?", (_clean(name),))
    return cursor.rowcount > 0


def list_concepts(conn) -> list[tuple[str, int, int]]:
    return conn.execute(
        "SELECT c.name, c.known, COUNT(sc.section_id) FROM concepts c "
        "LEFT JOIN section_concepts sc ON sc.concept_id = c.id "
        "GROUP BY c.id ORDER BY COUNT(sc.section_id) DESC, c.name").fetchall()
