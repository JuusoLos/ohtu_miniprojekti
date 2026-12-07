from sqlalchemy import text

from config import db

from .utils import row_to_model
from entities.category import Category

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
    db.session.execute(sql, {"name": name})
    db.session.commit()

def category_exists(name: str):
    sql = text("SELECT * FROM WHERE name = :name")
    row = db.session.execute(sql, {"name": name}).fetchone()
    return row and len(row) == 1

def add_event_category(citation_name: str, category_name: str):
    sql = text(
    "INSERT INTO citation_categories (event_id, category_id) "
        "SELECT c.id, cat.id "
        "FROM citations c "
        "JOIN categories cat ON cat.name = :category_name "
        "WHERE c.name = :citation_name"
    )
    db.session.execute(sql, {"citation_name": citation_name, "category_name": category_name})
    db.session.commit()
