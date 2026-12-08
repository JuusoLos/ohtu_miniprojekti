from config import db, app
from sqlalchemy import text
import os

from entities.article import Article
from entities.book import Book
from entities.category import Category
from entities.conference_article import ConferenceArticle
from repositories.citation_repository import get_citation_by_id, get_citations
from repositories.category_repository import get_categories_by_citation_id


def get_citations_with_categories() -> list[tuple[Article | Book | ConferenceArticle, list[Category]]]:
  citations = get_citations()
  return [(citation, get_categories_by_citation_id(citation.id)) for citation in citations]

def get_citation_by_id_with_categories(id) -> tuple[Article | Book | ConferenceArticle, list[Category]]:
  return get_citation_by_id(id), get_categories_by_citation_id(id)


def reset_db():
    """Tyhjentaa artikkelitaulun testeja varten."""
    db.session.execute(text("DELETE FROM category"))
    db.session.commit()
    db.session.execute(text("DELETE FROM citation_categories"))
    db.session.commit()
    db.session.execute(text("DELETE FROM citations"))
    db.session.commit()

def tables():
  """Returns all table names from the database"""
  sql = text(
    "SELECT name FROM sqlite_master "
    "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
  )

  result = db.session.execute(sql)
  return [row[0] for row in result.fetchall()]

def setup_db():
  """
    Creating the database
    If database tables already exist, those are dropped before the creation
  """
  tables_in_db = tables()
  if len(tables_in_db) > 0:
    print(f"Tables exist, dropping: {', '.join(tables_in_db)}")
    for table in tables_in_db:
      sql = text(f"DROP TABLE {table}")
      db.session.execute(sql)
    db.session.commit()

  print("Creating database")
  
  # Read schema from schema.sql file
  schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
  with open(schema_path, 'r') as f:
    schema_sql = f.read().strip()

  raw = db.engine.raw_connection()
  try:
      raw.executescript(schema_sql)
      raw.commit()
  finally:
      raw.close()

if __name__ == "__main__":
    with app.app_context():
      setup_db()
