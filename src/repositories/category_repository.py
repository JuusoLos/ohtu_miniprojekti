from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from config import db

from .utils import row_to_model
from entities.category import Category

class DuplicateCategory(Exception):
    """Katekoria on jo olemassa."""

def get_categories():
    sql = text("SELECT id, name FROM category ORDER BY name")
    rows = db.session.execute(sql).fetchall()
    return [row_to_model(Category, row) for row in rows]

def get_categories_by_citation_id(citation_id: int):
    sql = text(
        "SELECT c.id, c.name "
        "FROM category from c "
        "JOIN citation_categories cc ON cc.category_id = c.id "
        "WHERE cc.citation_id = :citation_id "
        "ORDER BY c.name"
    )
    rows = db.session.execute(sql, {"citation_id": citation_id}).fetchall()
    return [row_to_model(Category, row) for row in rows]

def create_new_category(name: str):
    sql = text("INSERT INTO category (name) VALUES (:name)")
    try:
        db.session.execute(sql, {"name": name})
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCategory from error

def category_exists(name: str):
    sql = text("SELECT * FROM category WHERE name = :name")
    row = db.session.execute(sql, {"name": name}).fetchone()
    return row and len(row) == 1

def add_citation_category(citation_name: str, category_name: str):
    sql = text(
    "INSERT INTO citation_categories (citation_id, category_id) "
        "SELECT c.id, cat.id "
        "FROM citations c "
        "JOIN category cat ON cat.name = :category_name "
        "WHERE c.title = :citation_name"
    )
    try:
        db.session.execute(sql, {"citation_name": citation_name, "category_name": category_name})
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCategory from error
