import pytest
from sqlalchemy import text

from app import app
from config import db
from db_helper import setup_db
from repositories.category_repository import (
    add_citation_category,
    create_new_category,
    get_categories,
)
from repositories.citation_repository import create_article, get_citations


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{tmp_path / 'test.db'}"

    with app.app_context():
        setup_db()
        with app.test_client() as test_client:
            yield test_client
        db.session.remove()


def test_category_accordion_renders_its_citations_as_homepage_cards(client):
    with app.app_context():
        for key, title in (
            ("CAT1", "First citation in category"),
            ("CAT2", "Second citation in category"),
            ("CAT3", "Citation outside category"),
        ):
            create_article({
                "citation_key": key,
                "author": "Test author",
                "title": title,
                "journal": "Test journal",
                "year": 2026,
                "type": "article",
            })
        create_new_category("Testing")
        citation_ids = db.session.execute(
            text("SELECT id FROM citations WHERE citation_key IN ('CAT1', 'CAT2')")
        ).scalars().all()
        for citation_id in citation_ids:
            add_citation_category(citation_id, "Testing")
        create_new_category("Another category")

    category_html = client.get("/categories").get_data(as_text=True)
    home_html = client.get("/").get_data(as_text=True)

    assert category_html.count('class="source-card"') == 2
    assert category_html.count('class="category-accordion"') == 2
    assert 'name="category-accordion"' not in category_html
    assert 'href="/citations/' in category_html
    assert 'id="citation-selection-form" action="/bibtex"' in category_html
    assert 'name="citation_ids"' in category_html
    assert 'id="delete-citations-button"' in category_html
    assert 'id="generate-bibtex-button"' in category_html
    for expected in (
        'class="source-card-title"',
        'class="source-card-link"',
        'class="source-card-meta"',
        "Test author · 2026",
    ):
        assert expected in category_html
        assert expected in home_html
    for title in ("First citation in category", "Second citation in category"):
        assert title in category_html
        assert title in home_html
    assert "Citation outside category" not in category_html


def test_category_page_bibtex_selection_deduplicates_citations_in_multiple_categories(client):
    with app.app_context():
        citation_id = create_article({
            "citation_key": "MULTI",
            "author": "Test author",
            "title": "Citation in multiple categories",
            "journal": "Test journal",
            "year": 2026,
            "type": "article",
        })
        for category_name in ("First category", "Second category"):
            create_new_category(category_name)
            add_citation_category(citation_id, category_name)

    category_html = client.get("/categories").get_data(as_text=True)
    assert category_html.count(f'value="{citation_id}"') == 2

    response = client.post(
        "/bibtex",
        data={"citation_ids": [str(citation_id), str(citation_id)]},
    )

    assert response.status_code == 200
    assert response.data.count(b"@article{MULTI,") == 2
    with app.app_context():
        assert len(get_citations()) == 1

    delete_response = client.post(
        "/citations/delete",
        data={"citation_ids": str(citation_id)},
    )

    assert delete_response.status_code == 302
    with app.app_context():
        assert get_citations() == []
        assert get_categories() == []
