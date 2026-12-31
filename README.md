# PaperTrail

Video demo: https://youtu.be/mu7WWc3m5Nc

**Find the least you need to read.**

PaperTrail is a command-line tool for students, developers and researchers facing a pile of papers. It maps which concepts each section explains, then suggests what to read, and in what order, based on what you already know.

## Why
Computer science is vast, and a long reading list is easy to put off. Most of the time you don't need every page. You need the sections that teach what you don't know yet.

## Features
| Command | What it does |
|---|---|
| `add <pdf>` | Splits a paper into sections and extracts concepts and prerequisites |
| `concepts` | Lists stored concepts and how many sections explain each |
| `know <concept>` | Marks a concept as understood |
| `solve <question>` | Builds a reading path that fits your time limit |

## Example
Three RAG papers, after marking "dense retrieval" as known (concept lists omitted):

```
$ papertrail solve "how does RAG work?" --time 60
1. Dense_Passage_Retrieval: 2 Background (2 min)
2. RAG_for_LLMs: II. OVERVIEW OF RAG (part 1) (7 min)
3. RAG_for_Knowledge_Intensive_NLP: Abstract (2 min)
4. RAG_for_Knowledge_Intensive_NLP: 3 Experiments (1 min)
Total: 11 min.
```

## How it works
    add:    PDF -> sections -> LLM extracts concepts -> validation -> SQLite
    solve:  question -> LLM picks concepts -> add prerequisites, drop known
            -> greedy selection within time limit -> order by prerequisites

1. PyMuPDF reads the PDF and splits it by headings.
2. A Groq-hosted model names the concepts each section explains and their prerequisites.
3. Pydantic checks each reply, and invalid replies are retried.
4. Results are saved in SQLite, so an interrupted `add` can resume.
5. `solve` repeatedly picks the section with the most new concepts per minute, assuming 150 words per minute.

## Setup
You need Python 3.11 or newer and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Aleena824/PaperTrail.git
cd PaperTrail
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .
```

Create a `.env` file in the project folder:

```
PAPERTRAIL_API_KEY=your_key_here
```

To use a different model, also set `GROQ_MODEL`.

## Usage
```bash
papertrail add papers/your_paper.pdf
papertrail concepts
papertrail know "dense retrieval"
papertrail solve "how does RAG work?" --time 60
```

Run these from the project folder, where `papertrail.db` is created.

## Tests
```bash
pip install pytest
pytest
```

The tests cover section splitting and the solver.

## Project structure
```
src/papertrail/
├── cli.py       # commands
├── pdf.py       # PDF reading and section splitting
├── llm.py       # Groq requests and retries
├── models.py    # expected shape of LLM replies
├── db.py        # database queries
├── solver.py    # choosing and ordering sections
└── schema.sql   # tables
tests/
```

## Limitations
- Works on text-based PDFs, not scanned pages.
- Section splitting relies on heading patterns and may miss unusual layouts.
- The model may give one concept several names, or get a prerequisite wrong.
- Some prerequisites are not explained by any section, so they are listed for you to look up.
- Greedy selection is fast but not always optimal.
- Section text, questions and concept names are sent to Groq, so don't add private documents.
- Concept extraction accuracy has not been measured yet.