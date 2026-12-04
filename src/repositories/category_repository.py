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

