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
        "FROM category c "
        "JOIN citation_categories cc ON cc.category_id = c.id "
        "WHERE cc.citation_id = :citation_id "
        "ORDER BY c.name"
    )
    rows = db.session.execute(sql, {"citation_id": str(citation_id)}).fetchall()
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

def add_citation_category(citation_id: int, category_name: str):
    sql = text(
        "INSERT INTO citation_categories (citation_id, category_id) "
        "SELECT :citation_id, cat.id "
        "FROM category cat "
        "WHERE cat.name = :category_name"
    )
    try:
        db.session.execute(
            sql, {"citation_id": citation_id, "category_name": category_name}
        )
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise DuplicateCategory from error

def delete_citation_category(citation_id: int, category_name: str):
    sql = text(
        "DELETE FROM citation_categories "
        "WHERE citation_id = :citation_id "
        "AND category_id = (SELECT id FROM category WHERE name = :category_name)"
    )
    db.session.execute(
        sql, {"citation_id": citation_id, "category_name": category_name}
    )
    db.session.commit()
