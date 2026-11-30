from entities.article import Article
from entities.book import Book
from entities.conference_article import ConferenceArticle
from bibtex import generate_bibtex

citations = [
    Article(
        id=1,
        citation_key="article1",
        author="John Doe",
        title="An Interesting Article",
        journal="Journal of Interesting Articles",
        year=2020,
        type="article"
    ),
    Book(
        id=2,
        citation_key="book1",
        author="Jane Smith",
        title="A Fascinating Book",
        year=2018,
        pages="123-456",
        publisher="Fascinating Books Publishing",
        edition=1,
        type="book"
    ),
    ConferenceArticle(
        id=3,
        citation_key="conf1",
        author="Alice Johnson",
        title="A Conference Paper",
        year=2019,
        conference_name="International Conference on Interesting Topics",
        city="New York",
        type="conference_article"
    ),
    Book(
        id=4,
        citation_key="book2",
        author="Bob Brown",
        title="Book with Missing Fields",
        year=2019,
        pages=None,
        publisher=None,
        edition=None,
        type="book"
    )
]

expected_bibtex = """@article{article1,
  author = {John Doe},
  title = {An Interesting Article},
  journal = {Journal of Interesting Articles},
  year = {2020},
}

@book{book1,
  author = {Jane Smith},
  title = {A Fascinating Book},
  year = {2018},
  pages = {123-456},
  publisher = {Fascinating Books Publishing},
  edition = {1},
}

@conference_article{conf1,
  author = {Alice Johnson},
  title = {A Conference Paper},
  year = {2019},
  conference_name = {International Conference on Interesting Topics},
  city = {New York},
}

@book{book2,
  author = {Bob Brown},
  title = {Book with Missing Fields},
  year = {2019},
}"""

def test_generate_bibtex():
    result = generate_bibtex(citations)
    assert result == expected_bibtex
