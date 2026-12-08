from dataclasses import field
from urllib.parse import urlparse
from flask import redirect, render_template, request, jsonify, send_file, session, url_for
from io import BytesIO

from db_helper import reset_db
from config import app, test_env
from repositories.category_repository import DuplicateCategory, add_citation_category, category_exists, create_new_category, get_categories
from repositories.citation_repository import get_citation_by_id, get_citations, search_citations, create_book, create_article, create_conference_article, DuplicateCitationKeyError, update_article, update_book, update_conference_article
from validation import validate_article, validate_book, validate_conference_article

CITATION_TYPE_LABELS = {
    "article": "Artikkeli",
    "book": "Kirja",
    "conference_article": "Konferenssijulkaisu",
}
ARTICLE_FIELDS = ("citation_key", "author", "title", "journal", "year", "type")
BOOK_FIELDS = ("citation_key", "author", "title", "year", "pages", "publisher", "edition", "type")
CONFERENCE_ARTICLE_FIELDS = ("citation_key", "author", "title", "year", "conference_name", "city", "type")

def category_context():
    return {
        "categories": [c.name for c in get_categories()],
        "selected_categories": session.get("categories", []),
    }

def add_citation_categories(citation_name):
    try:
        categories = session.pop("categories")

        if not categories:
            return None

        for category in categories:
            if not category_exists(category):
                create_new_category(category)

            try:
                add_citation_category(citation_name, category)
            except DuplicateCategory:
                continue
    except KeyError:
        pass

def delete_session_categories():
    try:
        del session["categories"]
    except KeyError:
        pass

@app.route("/")
def index():
    delete_session_categories()
    query = request.args.get("q", "").strip()
    citations = search_citations(query) if query else get_citations()
    return render_template(
        "index.html",
        citations=citations,
        search_query=query,
        citation_type_labels=CITATION_TYPE_LABELS,
    )

if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        session.clear()
        return jsonify({ 'message': "db reset" })


@app.route("/citations/new", methods=["GET"])
def new_citation():
    return render_template(
        "new_citations.html",
        values={},
        saved=request.args.get("saved") == "1",
        type=request.args.get("type", "article"),
        **category_context(),
    )

def add_citation(fields, validate_citation, create_citation, type):
    values = {
        field: request.form.get(field, "").strip()
        for field in fields
    }
    values["type"] = type

    try:
        citation = validate_citation(values)
        create_citation(citation)
        add_citation_categories(citation["title"])
    except ValueError as error:
        return render_template(
            "new_citations.html",
            values=values,
            error=str(error),
            type=type,
            **category_context(),
        ), 400

    except DuplicateCitationKeyError:
        return render_template(
            "new_citations.html",
            values=values,
            error="Viiteavain on jo käytössä.",
            type=type,
            **category_context(),
        ), 409

    return redirect(f"/citations/new?saved=1&type={type}", code=303)

@app.route("/citations/delete", methods=["POST"])
def delete_citations():
    delete_session_categories()
    from repositories.citation_repository import delete_citations

    citation_ids = request.form.getlist("citation_ids")
    delete_citations([int(citation_id) for citation_id in citation_ids])
    return redirect("/")

@app.route("/articles", methods=["POST"])
def add_article():
    return add_citation(ARTICLE_FIELDS, validate_article, create_article, "article")

@app.route("/books", methods=["POST"])
def add_book():
    return add_citation(BOOK_FIELDS, validate_book, create_book, "book")

@app.route("/conference_articles", methods=["POST"])
def add_conference_article():
    return add_citation(CONFERENCE_ARTICLE_FIELDS, validate_conference_article, create_conference_article, "conference_article")

@app.route("/citations/<int:id>")
def citation(id: int):
    citation = get_citation_by_id(id)

    if not citation:
        return redirect("/")

    values = citation.to_dict()
    return render_template(
        "citation_page.html",
        citation=citation,
        values=values,
        category=request.args.get("category") == "1",
        **category_context(),
    )


def edit_citation(fields, validate_citation, update_citation, id):
    current_citation = get_citation_by_id(id)
    if not current_citation:
        return redirect("/")

    current_values = current_citation.to_dict()
    new_values = {
        field: request.form.get(field, current_values.get(field, "")).strip()
        for field in fields
    }
    new_values["id"] = id 

    try:
        new_citation = validate_citation(new_values)
        del new_values["type"]
        update_citation(new_citation)
        add_citation_categories(new_values["title"])

    except ValueError as error:
        return render_template(
            "citation_page.html",
            citation=current_citation,
            values=new_values,
            error=str(error),
            **category_context(),
        ), 400

    except DuplicateCitationKeyError:
        return render_template(
            "citation_page.html",
            citation=current_citation,
            values=new_values,
            error="Viiteavain on jo käytössä.",
            **category_context(),
        ), 409

    return redirect(f"/citations/{id}", code=303)

@app.route("/citations/<int:id>/articles", methods=["POST"])
def edit_article(id: int):
    return edit_citation(ARTICLE_FIELDS, validate_article, update_article, id)

@app.route("/citations/<int:id>/books", methods=["POST"])
def edit_book(id: int):
    return edit_citation(BOOK_FIELDS, validate_book, update_book, id)

@app.route("/citations/<int:id>/conference_articles", methods=["POST"])
def edit_conference_article(id: int):
    return edit_citation(CONFERENCE_ARTICLE_FIELDS, validate_conference_article, update_conference_article, id)

@app.route("/bibtex", methods=["POST"])
def bibtex():
    delete_session_categories()
    from bibtex import generate_bibtex

    citation_ids = request.form.getlist("citation_ids")
    citations = [get_citation_by_id(int(citation_id)) for citation_id in citation_ids]
    bibtex = generate_bibtex(citations)
    return render_template("bibtex_page.html", bibtex=bibtex, citation_ids=citation_ids)

@app.route("/citations.bib", methods=["POST"])
def download_bibtex():
    delete_session_categories()
    bibtex = request.form.get("bibtex")
    data = BytesIO(bibtex.encode("utf-8"))
    data.seek(0)

    return send_file(
        data,
        mimetype="application/x-bibtex",
        as_attachment=True,
        download_name="citations.bib",
    )

@app.route("/add_category", methods=["POST"])
def add_category():
    categories = session.get("categories", [])
    known = {c.lower() for c in categories}
    for raw in request.form.get("new", "").split(";"):
        value = raw.strip()[:50]
        if value and value.lower() not in known:
            categories.append(value)
            known.add(value.lower())
    session["categories"] = categories

    return render_page()

@app.route("/delete_category", methods=["POST"])
def delete_category():
    session["categories"] = [
        c for c in session.get("categories", []) if c != request.form.get("remove")
    ]

    return render_page()

def render_page():
    page = request.form.get("page", "")
    values = {
        field: request.form.get(field, request.form.get(field, "")).strip()
        for field in [*ARTICLE_FIELDS, *BOOK_FIELDS, *CONFERENCE_ARTICLE_FIELDS, "id"]
    }

    match page:
        case "edit":
            return render_template(
                "citation_page.html",
                citation = get_citation_by_id(values["id"]),
                values=values,
                category=True,
                **category_context(),
            )
        case "new":
            return render_template(
                "new_citations.html",
                values=values,
                saved=False,
                type=values.get("type", "article"),
                **category_context(),
            )
        case _:
            return redirect(url_for("index"))