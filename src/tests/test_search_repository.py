"""Hakurepositorion SQL-testit eristetyllä SQLite-tietokannalla."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, text

from repositories import citation_repository

SCHEMA = Path(__file__).resolve().parents[1] / "schema.sql"

pytestmark = pytest.mark.usefixtures("search_database")


@pytest.fixture
def search_database(monkeypatch):
    engine = create_engine("sqlite+pysqlite:///:memory:")
    raw = engine.raw_connection()
    try:
        raw.executescript(SCHEMA.read_text(encoding="utf-8"))
        raw.commit()
    finally:
        raw.close()

    with engine.connect() as connection:
        monkeypatch.setattr(citation_repository, "db", SimpleNamespace(session=connection))
        connection.execute(
            text(
                "INSERT INTO citations (citation_key, author, title, journal, year, type) "
                "VALUES ('ART2024', 'Ada Lovelace', 'Testing methods', 'Science Review', 2024, 'article')"
            )
        )
        connection.execute(
            text(
                "INSERT INTO citations "
                "(citation_key, author, title, year, pages, publisher, edition, type) "
                "VALUES ('BK2023', 'Grace Hopper', 'Algorithms explained', 2023, "
                "'100-150', 'Otava', 'Second Edition', 'book')"
            )
        )
        connection.execute(
            text(
                "INSERT INTO citations "
                "(citation_key, author, title, year, conference_name, city, type) "
                "VALUES ('CONF2022', 'Linus Torvalds', 'Distributed tools', 2022, "
                "'Open Source Summit', 'Tampere', 'conference_article')"
            )
        )
        connection.execute(
            text("INSERT INTO category (name) VALUES ('Machine Learning'), ('Learning Theory')")
        )
        connection.execute(
            text(
                "INSERT INTO citation_categories (citation_id, category_id) "
                "SELECT c.id, cat.id FROM citations c CROSS JOIN category cat "
                "WHERE c.citation_key = 'ART2024'"
            )
        )
        connection.commit()
        yield connection
    engine.dispose()


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("testing", "ART2024"),        # otsikko
        ("ada", "ART2024"),            # kirjoittaja
        ("science review", "ART2024"), # lehti
        ("ART2024", "ART2024"),        # viiteavain
        ("2024", "ART2024"),           # vuosi
        ("algorithms", "BK2023"),      # kirjan otsikko
        ("grace", "BK2023"),           # kirjan kirjoittaja
        ("100-150", "BK2023"),         # sivut
        ("otava", "BK2023"),           # kustantaja
        ("second edition", "BK2023"),  # painos
        ("book", "BK2023"),           # lähdetyyppi
        ("summit", "CONF2022"),        # konferenssi
        ("tampere", "CONF2022"),       # kaupunki
        ("learning", "ART2024"),      # kategoria
    ],
)
def test_search_matches_source_fields_and_categories(query, expected):
    results = citation_repository.search_citations(query)
    assert [citation.citation_key for citation in results] == [expected]


def test_search_ignores_surrounding_whitespace():
    results = citation_repository.search_citations("  Ada  ")
    assert [citation.citation_key for citation in results] == ["ART2024"]


def test_empty_search_returns_all_sources():
    results = citation_repository.search_citations("  ")
    assert len(results) == 3


def test_missing_query_returns_no_results():
    assert citation_repository.search_citations("Does not exist") == []


def test_literal_wildcard_does_not_match_all_sources():
    assert citation_repository.search_citations("%") == []
    # Alaviiva esiintyy tyypissä conference_article: sitä ei tulkita jokeriksi.
    results = citation_repository.search_citations("_")
    assert [citation.citation_key for citation in results] == ["CONF2022"]


def test_source_is_returned_only_once_with_multiple_matching_categories():
    results = citation_repository.search_citations("learning")
    assert [citation.citation_key for citation in results] == ["ART2024"]
