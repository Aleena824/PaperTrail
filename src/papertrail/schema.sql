CREATE TABLE IF NOT EXISTS papers(
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    path TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS sections(
    id INTEGER PRIMARY KEY,
    paper_id INTEGER NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
    heading TEXT NOT NULL,
    position INTEGER NOT NULL,
    section_text TEXT NOT NULL,
    word_count INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS concepts(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    known INTEGER NOT NULL DEFAULT 0 CHECK (known IN (0,1))
);

CREATE TABLE IF NOT EXISTS section_concepts(
    section_id INTEGER NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    PRIMARY KEY (section_id, concept_id)
);

CREATE TABLE IF NOT EXISTS prerequisites(
    concept_id INTEGER NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    requires_id INTEGER NOT NULL REFERENCeS concepts(id) ON DELETE CASCADE,
    PRIMARY KEY (concept_id, requires_id),
    CHECK (concept_id <> requires_id)
);
