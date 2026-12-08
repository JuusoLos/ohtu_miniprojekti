from sqlalchemy import bindparam, text
from sqlalchemy.exc import IntegrityError

from config import db

from .utils import row_to_model
from .category_repository import delete_empty_categories
from entities.article import Article
from entities.book import Book
from entities.conference_article import ConferenceArticle

class DuplicateCitationKeyError(Exception):
    """Viiteavain on jo kaytossa."""

def get_articles():
    sql = text("SELECT * FROM citations WHERE type='article'")
    result = db.session.execute(sql)
    articles = result.fetchall()
    return [Article(*row) for row in articles]

def get_books():
    sql = text("SELECT * FROM citations WHERE type='book'")
    result = db.session.execute(sql)
    books = result.fetchall()
    return [Book(*row) for row in books]

def get_conference_article():
    sql = text("SELECT * FROM citations WHERE type='conference_article'")
    result = db.session.execute(sql)
    conference_articles = result.fetchall()
    return [ConferenceArticle(*row) for row in conference_articles]

def get_citations():
    sql = text("SELECT * FROM citations")
    rows = db.session.execute(sql).fetchall()
    return _rows_to_citations(rows)


def _rows_to_citations(rows):
    model_by_type = {
        "article": Article,
        "book": Book,
        "conference_article": ConferenceArticle,
    }

    citations = []
    for row in rows:
        model = model_by_type.get(row._mapping["type"])
        if model:
            citations.append(row_to_model(model, row))
    return citations


def search_citations(query: str):
    """Hae lähteitä niiden kentistä ja liitettyjen kategorioiden nimistä."""
    query = query.strip()
    if not query:
        return get_citations()

    columns = (
        "citation_key", "author", "title", "journal", "year", "pages",
        "publisher", "edition", "conference_name", "city", "type",
    )
    clauses = [
        f"CAST(c.{column} AS TEXT) LIKE :pattern ESCAPE '\\'"
        for column in columns
    ]
    # EXISTS ei monista lähdettä, vaikka sillä olisi useita osuvia kategorioita.
    sql = text(
        "SELECT c.* FROM citations AS c WHERE ("
        + " OR ".join(clauses)
        + ") OR EXISTS ("
        "SELECT 1 FROM citation_categories AS cc "
        "JOIN category AS cat ON cat.id = cc.category_id "
        "WHERE cc.citation_id = c.id "
        "AND cat.name LIKE :pattern ESCAPE '\\'"
        ") ORDER BY c.id"
    )
    # Prosentti, alaviiva ja kenoviiva ovat tavallisia hakumerkkejä.
    literal = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    rows = db.session.execute(sql, {"pattern": f"%{literal}%"}).fetchall()
    return _rows_to_citations(rows)


def get_citation_by_id(id: int) :
    sql = text("SELECT * FROM citations WHERE id = :id")
    row = db.session.execute(sql, {"id": id}).fetchone()
    if row is None:
        return None

    model_by_type = {
        "article": Article,
        "book": Book,
        "conference_article": ConferenceArticle,
    }
    model = model_by_type.get(row._mapping["type"])
    if model is None:
        return None

    return row_to_model(model, row)

def update_article(article):
    sql = text(
        "UPDATE citations "
        "SET citation_key = :citation_key, author = :author, title = :title, journal = :journal, year = :year "
        "WHERE id = :id"
    )

    try:
        db.session.execute(sql, article)
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error

def update_book(book):
    sql = text(
        "UPDATE citations "
        "SET citation_key = :citation_key, author = :author, title = :title, "
        "year = :year, pages = :pages, publisher = :publisher, edition = :edition "
        "WHERE id = :id"
    )

    try:
        db.session.execute(sql, book)
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error

def update_conference_article(conference_article):
    sql = text(
        "UPDATE citations "
        "SET citation_key = :citation_key, author = :author, title = :title, "
        "year = :year, conference_name = :conference_name, city = :city "
        "WHERE id = :id"
    )

    try:
        db.session.execute(sql, conference_article)
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error

def create_article(article):
    sql = text(
        "INSERT INTO citations "
        "(citation_key, author, title, journal, year, type) "
        "VALUES (:citation_key, :author, :title, :journal, :year, :type)"
    )

    try:
        result = db.session.execute(sql, article)
        db.session.commit()
        return result.lastrowid
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error

def create_book(book):
    sql = text(
        "INSERT INTO citations "
        "(citation_key, author, title, year, pages, publisher, edition, type) "
        "VALUES (:citation_key, :author, :title, :year, :pages, :publisher, :edition, :type)"
    )

    try:
        result = db.session.execute(sql, book)
        db.session.commit()
        return result.lastrowid
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error        

def create_conference_article(conference_article):
    sql = text(
        "INSERT INTO citations "
        "(citation_key, author, title, year, conference_name, city, type) "
        "VALUES (:citation_key, :author, :title, :year, :conference_name, :city, :type)"
    )

    try:
        result = db.session.execute(sql, conference_article)
        db.session.commit()
        return result.lastrowid
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCitationKeyError from error

def delete_citations(citation_ids):
    if not citation_ids:
        return

    params = {"citation_ids": citation_ids}
    delete_links = text(
        "DELETE FROM citation_categories "
        "WHERE citation_id IN :citation_ids"
    ).bindparams(bindparam("citation_ids", expanding=True))
    db.session.execute(delete_links, params)

    delete_rows = text(
        "DELETE FROM citations "
        "WHERE id IN :citation_ids"
    ).bindparams(bindparam("citation_ids", expanding=True))

    db.session.execute(delete_rows, params)
    delete_empty_categories()
    db.session.commit()