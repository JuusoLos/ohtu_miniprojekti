from flask import redirect, render_template, request, jsonify, send_file, session, url_for
from io import BytesIO

from db_helper import reset_db
from config import app, test_env
from repositories.category_repository import DuplicateCategory, add_citation_category, category_exists, create_new_category, delete_citation_category, get_categories, get_categories_by_citation_id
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


def get_selected_categories(citation_id=None):
    """Session categories plus the citation's saved ones, deduplicated."""
    selected = list(session.get("categories", []))
    known = {c.lower() for c in selected}

    if citation_id is not None:
        for category in get_categories_by_citation_id(citation_id):
            if category.name.lower() not in known:
                selected.append(category.name)
                known.add(category.name.lower())

    return selected


def add_citation_categories(citation_id):
    categories = session.pop("categories", [])

    for category in categories:
        if not category_exists(category):
            try:
                create_new_category(category)
            except DuplicateCategory:
                pass

        try:
            add_citation_category(citation_id, category)
        except DuplicateCategory:
            continue


@app.route("/")
def index():
    session.clear()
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
        return jsonify({"message": "db reset"})


@app.route("/citations/new", methods=["GET"])
def new_citation():
    return render_template(
        "new_citations.html",
        values={},
        saved=request.args.get("saved") == "1",
        type=request.args.get("type", "article"),
        categories=[c.name for c in get_categories()],
        selected_categories=get_selected_categories(),
    )


def add_citation(fields, validate_citation, create_citation, type):
    values = {
        field: request.form.get(field, "").strip()
        for field in fields
    }
    values["type"] = type

    try:
        citation = validate_citation(values)
        citation_id = create_citation(citation)
    except ValueError as error:
        return render_template(
            "new_citations.html",
            values=values,
            error=str(error),
            type=type,
            categories=[c.name for c in get_categories()],
            selected_categories=get_selected_categories(),
        ), 400
    except DuplicateCitationKeyError:
        return render_template(
            "new_citations.html",
            values=values,
            error="Viiteavain on jo käytössä.",
            type=type,
            categories=[c.name for c in get_categories()],
            selected_categories=get_selected_categories(),
        ), 409

    add_citation_categories(citation_id)
    session.clear()
    return redirect(f"/citations/new?saved=1&type={type}", code=303)


@app.route("/citations/delete", methods=["POST"])
def delete_citations():
    session.clear()
    from repositories.citation_repository import delete_citations

    citation_ids = list(dict.fromkeys(request.form.getlist("citation_ids")))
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

    return render_template(
        "citation_page.html",
        citation=citation,
        values=citation.to_dict(),
        category=request.args.get("category") == "1",
        categories=[c.name for c in get_categories()],
        selected_categories=get_selected_categories(id),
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
    except ValueError as error:
        return render_template(
            "citation_page.html",
            citation=current_citation,
            values=new_values,
            error=str(error),
            categories=[c.name for c in get_categories()],
            selected_categories=get_selected_categories(id),
        ), 400
    except DuplicateCitationKeyError:
        return render_template(
            "citation_page.html",
            citation=current_citation,
            values=new_values,
            error="Viiteavain on jo käytössä.",
            categories=[c.name for c in get_categories()],
            selected_categories=get_selected_categories(id),
        ), 409

    add_citation_categories(id)
    session.clear()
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
    session.clear()
    from bibtex import generate_bibtex

    citation_ids = list(dict.fromkeys(request.form.getlist("citation_ids")))
    citations = [get_citation_by_id(int(citation_id)) for citation_id in citation_ids]
    bibtex = generate_bibtex(citations)
    return render_template("bibtex_page.html", bibtex=bibtex, citation_ids=citation_ids)


@app.route("/citations.bib", methods=["POST"])
def download_bibtex():
    session.clear()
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
    if request.form.get("page") == "edit":
        citation_id = request.form.get("id", "")
        if citation_id.isdigit():
            delete_citation_category(int(citation_id), request.form.get("remove", ""))

    session["categories"] = [
        c for c in session.get("categories", []) if c != request.form.get("remove")
    ]

    return render_page()


def render_page():
    page = request.form.get("page", "")
    values = {
        field: request.form.get(field, "").strip()
        for field in [*ARTICLE_FIELDS, *BOOK_FIELDS, *CONFERENCE_ARTICLE_FIELDS, "id"]
    }
    citation_id = int(values["id"]) if values["id"].isdigit() else None

    match page:
        case "edit":
            return render_template(
                "citation_page.html",
                citation=get_citation_by_id(citation_id),
                values=values,
                category=True,
                categories=[c.name for c in get_categories()],
                selected_categories=get_selected_categories(citation_id),
            )
        case "new":
            return render_template(
                "new_citations.html",
                values=values,
                saved=False,
                type=values.get("type", "article"),
                categories=[c.name for c in get_categories()],
                selected_categories=get_selected_categories(),
            )
        case _:
            return redirect(url_for("index"))


@app.route("/categories", methods=["GET"])
def categories():
    from repositories.category_repository import get_categories
    categories = get_categories()
    return render_template("categories_page.html", categories=categories)


if __name__ == "__main__":
    app.run()
