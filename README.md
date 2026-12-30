# PaperTrail

**Find the least you need to read.**

PaperTrail is a command-line tool for students, developers and researchers facing a pile of papers. It maps which concepts each section explains, so that it can work out what to read, and in what order, based on what you already know.

## Why
Computer science is vast, and a long reading list is easy to put off. Most of the time you don't need every page. You need the sections that teach what you don't know yet.

## Features
| Command | What it does |
|---|---|---|
| `add <pdf>` | Splits a paper into sections and extracts concepts and prerequisites |
| `concepts` | Lists stored concepts and how many sections explain each |
| `know <concept>` | Marks a concept as understood |
| `solve <question>` | Builds a reading path that fits your time limit |

## How it works
    PDF -> sections -> LLM extracts concepts -> validation -> SQLite

1. PyMuPDF reads the PDF and splits it by headings.
2. Each section is sent to a Groq-hosted model, which names the concepts it explains and their prerequisites.
3. Pydantic checks the reply. Badly formed answers are retried.
4. Results are saved in SQLite. Saved sections are not sent again, so an interrupted run can resume.

The planned solver will drop concepts you know, pick sections that cover the rest within your time limit, and order them by prerequisites.

## Setup
You need Python 3.11 or newer and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Aleena824/Papertrail.git
cd papertrail
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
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
papertrail know "embedding"
```

Run these from the project folder, where `papertrail.db` is created.

## Project structure
```
src/papertrail/
├── cli.py       # commands
├── pdf.py       # PDF reading and section splitting
├── llm.py       # Groq requests and retries
├── models.py    # expected shape of LLM replies
├── db.py        # database queries
└── schema.sql   # tables
```

## Limitations
- Works on text-based PDFs, not scanned pages.
- Section splitting relies on heading patterns and may miss unusual layouts.
- The model may give one concept several names, or get a prerequisite wrong.
- Section text is sent to Groq, so don't add private documents.
