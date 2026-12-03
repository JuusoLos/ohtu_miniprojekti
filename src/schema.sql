CREATE TABLE citations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    citation_key TEXT NOT NULL UNIQUE,
    author TEXT NOT NULL,
    title TEXT NOT NULL,
    journal TEXT,
    year INTEGER NOT NULL,
    pages TEXT,
    publisher TEXT,
    edition TEXT,
    conference_name TEXT,
    city TEXT,
    type TEXT NOT NULL
);

CREATE TABLE category (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE citation_categories (
    citation_id INTEGER NOT NULL REFERENCES citations(id) ON DELETE CASCADE,
    category_id INTEGER NOT NULL REFERENCES category(id) ON DELETE CASCADE,
    PRIMARY KEY (citation_id, category_id)
);